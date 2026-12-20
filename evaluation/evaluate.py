"""Berechnet die Kennzahlen der Bewertung aus pool.csv und runs.json.

Aufruf im Projektordner: python -m evaluation.evaluate
"""
import csv
import itertools
import json
import math
from pathlib import Path

EVAL_DIR = Path(__file__).resolve().parent


def load_grades():
    """liest die Noten als Wörterbuch (Anfrage, Artikel) zu Note"""
    grades = {}
    with open(EVAL_DIR / "pool.csv", encoding="utf-8-sig", newline="") as file:
        for row in csv.DictReader(file, delimiter=";"):
            query_id = int(row["query_id"])
            doc = int(row["doc"])
            grades[(query_id, doc)] = int(row["grade"])
    return grades


def dcg(gains):
    """Noten zusammenzählen, Platz 1 voll, weiter hinten immer schwächer"""
    total = 0
    rank = 1
    for gain in gains:
        total += gain / math.log2(rank + 1)
        rank += 1
    return total


def scores(docs, grades, query_id):
    """nDCG@10 und P@10 einer Trefferliste, None wenn es keinen relevanten Artikel gibt"""
    # Noten der eigenen Treffer, in Trefferreihenfolge
    gains = []
    for doc in docs[:10]:
        gains.append(grades[(query_id, doc)])

    # beste mögliche Liste: alle bekannten Noten dieser Anfrage, absteigend
    all_gains = []
    for (q, _), grade in grades.items():
        if q == query_id:
            all_gains.append(grade)
    ideal = dcg(sorted(all_gains, reverse=True)[:10])
    if ideal == 0:
        return None

    relevant = 0
    for gain in gains:
        if gain >= 1:
            relevant += 1
    return dcg(gains) / ideal, relevant / 10


def permutation_test(differences):
    """Anteil aller Vorzeichen-Vertauschungen, die einen mindestens so großen Unterschied ergeben"""
    observed = abs(sum(differences))
    hits = 0
    total = 0
    # jede Kombination aus + und - für die Unterschiede, bei 16 Anfragen 2^16 = 65.536
    for signs in itertools.product([1, -1], repeat=len(differences)):
        random_total = 0
        for i in range(len(differences)):
            sign = signs[i]
            difference = differences[i]
            random_total += sign * difference
        if abs(random_total) >= observed - 1e-12:  # kleine Toleranz für Rundungsfehler
            hits += 1
        total += 1
    return hits / total


def main():
    queries = json.loads((EVAL_DIR / "queries.json").read_text(encoding="utf-8"))
    runs = json.loads((EVAL_DIR / "runs.json").read_text(encoding="utf-8"))
    grades = load_grades()

    print(f"{'Anfrage':34} {'nDCG BM25':>9} {'sem.':>5}")
    bm25_ndcg = []
    semantic_ndcg = []
    bm25_p10 = []
    semantic_p10 = []
    for q in queries:
        run = runs[str(q["id"])]  # JSON speichert die Schlüssel als Text
        bm25_docs = []
        for doc, _ in run["bm25"]:
            bm25_docs.append(doc)
        semantic_docs = []
        for doc, _ in run["semantic"]:
            semantic_docs.append(doc)

        bm25 = scores(bm25_docs, grades, q["id"])
        semantic = scores(semantic_docs, grades, q["id"])
        # None nur, wenn keines der beiden Verfahren einen relevanten Artikel gefunden hat
        if bm25 is None:
            print(f"{q['query'][:34]:34}  kein relevanter Artikel, zählt nicht mit")
            continue
        print(f"{q['query'][:34]:34} {bm25[0]:9.2f} {semantic[0]:5.2f}")
        bm25_ndcg.append(bm25[0])
        semantic_ndcg.append(semantic[0])
        bm25_p10.append(bm25[1])
        semantic_p10.append(semantic[1])

    n = len(bm25_ndcg)
    print(f"\nMittel über {n} Anfragen     BM25  semantisch")
    print(f"  {'nDCG@10':23} {sum(bm25_ndcg) / n:6.2f} {sum(semantic_ndcg) / n:6.2f}")
    print(f"  {'P@10':23} {sum(bm25_p10) / n:6.2f} {sum(semantic_p10) / n:6.2f}")

    differences = []
    semantic_wins = 0
    bm25_wins = 0
    for i in range(n):
        difference = semantic_ndcg[i] - bm25_ndcg[i]
        differences.append(difference)
        if difference > 0:
            semantic_wins += 1
        elif difference < 0:
            bm25_wins += 1
    ties = n - semantic_wins - bm25_wins

    print(f"\nBesser bei: semantisch {semantic_wins}, BM25 {bm25_wins}, gleich {ties}")
    print(f"Permutationstest p = {permutation_test(differences):.3f}")


if __name__ == "__main__":
    main()
