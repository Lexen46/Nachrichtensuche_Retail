"""BM25 in der Lucene-Variante"""
import math
from collections import Counter

K1 = 1.2
B = 0.75


class BM25:
    """suchindex nach BM25/ einmal bauen, dann beliebig oft suchen."""

    def __init__(self, docs):
        """zählt alles für die Suche;
        docs: je Artikel die Liste seiner Wörter"""
        self.tfs = []
        self.lengths = []
        # zählt pro Wort die Anzahl und die Anzahl der Wörter
        for doc in docs:
            self.tfs.append(Counter(doc))
            self.lengths.append(len(doc))
        self.avgl = sum(self.lengths) / len(docs)
        df = Counter()
        # zählt wie viele Artikel ein Wort haben
        for tf in self.tfs:
            df.update(tf.keys())
        n = len(docs)
        self.idf = {}
        # für jedes Wort die Seltenheit
        for word, count in df.items():
            self.idf[word] = math.log(1 + (n - count + 0.5) / (count + 0.5))

    def score(self, query, doc):
        """punkte eines Artikels für eine Anfrage"""
        tf = self.tfs[doc]
        # Längenkorrektur
        norm = K1 * (1 - B + B * self.lengths[doc] / self.avgl)
        total = 0.0
        # set für Entfernung doppelter wörter
        for word in set(query):
            if word in tf:
                total += self.idf[word] * tf[word] * (K1 + 1) / (tf[word] + norm)
        return total

    def search(self, query, k=10):
        """die k Artikel mit den meisten Punkten."""
        results = []
        for doc in range(len(self.tfs)):
            score = self.score(query, doc)
            if score > 0:
                results.append((doc, score))

        # nach Punkten sortieren, meiste Punkte zuerst
        results.sort(key=lambda pair: pair[1], reverse=True)
        # nur die ersten k Einträge
        return results[:k]
