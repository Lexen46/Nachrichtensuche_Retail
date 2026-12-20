"""Tests für Vorverarbeitung, BM25 und Abschnitte.

Aufruf im Projektordner: python -m pytest
"""
import bm25s
import pytest

from nachrichtensuche.bm25 import BM25
from nachrichtensuche.data import load_articles
from nachrichtensuche.preprocessing import analyze
from nachrichtensuche.semantic import split_into_chunks

DOCS = [
    ["rapid", "gewinnt", "derby"],
    ["rapid", "entlässt", "trainer", "trainer", "klagt"],
    ["regierung", "plant", "steuerreform"],
]


def test_analyze():
    # Stoppwörter fallen weg, Wortstämme, Umlaute vereinfacht
    assert analyze("Die Flüchtlinge kamen nach Österreich") == ["fluchtling", "kam", "osterreich"]
    # Zahlenregel: Tausenderpunkte weg, Dezimalkomma wird _, % wird "prozent"
    assert analyze("um 3,5 % auf 10.000.000 Euro") == ["3_5", "prozent", "10000000", "euro"]


def test_bm25_example():
    results = BM25(DOCS).search(["rapid", "trainer"])
    # A2 vor A1, A3 enthält kein Suchwort und fehlt
    assert [doc for doc, _ in results] == [1, 0]
    assert results[0][1] == pytest.approx(1.63, abs=0.01)
    assert results[1][1] == pytest.approx(0.51, abs=0.01)


def test_bm25_unknown_word():
    assert BM25(DOCS).search(["zorro"]) == []


def test_bm25_same_as_bm25s():
    docs = []
    for article in load_articles():
        docs.append(analyze(article.text))
    test_bm25 = BM25(docs)
    reference = bm25s.BM25(k1=1.2, b=0.75, method="lucene")
    reference.index(docs, show_progress=False)

    for query in ["Mindestsicherung", "Rapid Trainer", "Flüchtlinge Schule", "Wahl Bundespräsident"]:
        terms = analyze(query)
        our_results = test_bm25.search(terms, k=10)
        ref_docs, ref_scores = reference.retrieve([terms], k=10, show_progress=False)
        assert [doc for doc, _ in our_results] == list(ref_docs[0])
        # bm25s lässt den Faktor (k1 + 1) = 2,2 weg, er ist für alle Artikel gleich
        for (_, score), ref_score in zip(our_results, ref_scores[0]):
            assert score == pytest.approx(2.2 * ref_score, rel=1e-4)


def test_split_into_chunks():
    text = " ".join(str(i) for i in range(600))
    chunks = split_into_chunks(text)
    # 250 Wörter je Abschnitt, 50 überlappen, also beginnt alle 200 Wörter ein neuer
    assert [chunk.split()[0] for chunk in chunks] == ["0", "200", "400"]
    assert len(chunks[0].split()) == 250
    assert split_into_chunks("kurz") == ["kurz"]
