"""Erzeugt den Bewertungsbogen: die Top 10 von BM25 und der semantischen Suche je Anfrage.

Aufruf im Projektordner: python -m evaluation.make_pool
"""
import csv
import json
import random
from pathlib import Path

from sentence_transformers import SentenceTransformer

from nachrichtensuche.bm25 import BM25
from nachrichtensuche.data import load_articles
from nachrichtensuche.preprocessing import analyze
from nachrichtensuche.semantic import MODEL_NAME, SemanticSearch, load_vectors

K = 10
EVAL_DIR = Path(__file__).resolve().parent
QUERY_FILE = EVAL_DIR / "queries.json"
RUN_FILE = EVAL_DIR / "runs.json"
POOL_FILE = EVAL_DIR / "pool.csv"


def load_search():
    """lädt die Artikel und baut beide Suchen, genau wie die App"""
    articles = load_articles()
    docs = []
    for article in articles:
        docs.append(analyze(article.text))
    bm25 = BM25(docs)
    vectors = load_vectors(articles)
    semantic = SemanticSearch(articles, vectors, SentenceTransformer(MODEL_NAME))
    return articles, bm25, semantic


def main():
    # nie einen Bogen überschreiben, in dem vielleicht schon Urteile stehen
    if POOL_FILE.exists():
        raise SystemExit("pool.csv gibt es schon. Nur löschen, wenn er wirklich neu erzeugt werden soll.")

    queries = json.loads(QUERY_FILE.read_text(encoding="utf-8"))
    articles, bm25, semantic = load_search()

    runs = {}
    rows = []
    rng = random.Random(42)  # feste Zufallszahl: gleiche Reihenfolge bei jedem Lauf
    for q in queries:
        bm25_results = bm25.search(analyze(q["query"]), k=K)
        semantic_results = semantic.search(q["query"], k=K)
        runs[q["id"]] = {"bm25": bm25_results, "semantic": semantic_results}

        # jeder Artikel nur einmal, gemischt, damit man das Verfahren nicht erkennt
        docs = set()
        for doc, _ in bm25_results + semantic_results:
            docs.add(doc)
        docs = sorted(docs)
        rng.shuffle(docs)
        for doc in docs:
            article = articles[doc]
            rows.append([q["id"], q["query"], q["relevant"], doc, article.label, article.text[:500], ""])

    RUN_FILE.write_text(json.dumps(runs, indent=1), encoding="utf-8")
    # utf-8-sig und Semikolon, damit Excel Umlaute und Spalten richtig erkennt
    with open(POOL_FILE, "w", encoding="utf-8-sig", newline="") as file:
        writer = csv.writer(file, delimiter=";")
        writer.writerow(["query_id", "query", "relevant", "doc", "label", "text", "grade"])
        writer.writerows(rows)
    print(f"{len(rows)} Artikel für {len(queries)} Anfragen in pool.csv gespeichert")


if __name__ == "__main__":
    main()
