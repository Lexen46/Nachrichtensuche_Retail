"""Semantische Suche mit Embeddings"""
import json
import time
from pathlib import Path

import numpy as np

from nachrichtensuche.data import load_articles

MODEL_NAME = "microsoft/harrier-oss-v1-270m"
CHUNK_WORDS = 250
OVERLAP_WORDS = 50
VECTOR_DIR = Path(__file__).resolve().parent.parent / "vectors"
VECTOR_FILE = VECTOR_DIR / "vectors.npy"
INFO_FILE = VECTOR_DIR / "vectors.json"
QUERY_PROMPT = "web_search_query"


def split_into_chunks(text, size=CHUNK_WORDS, overlap=OVERLAP_WORDS):
    """teilt einen Text in Abschnitte, die sich um einige Wörter überlappen"""
    words = text.split()  # Zerlegt an jedem leerzeichen
    step = size - overlap
    chunks = []
    start = 0
    while True:
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
        start += step
    return chunks


def all_chunks(articles):
    """alle Abschnitte aller Artikel in einer Liste"""
    chunks = []
    for article in articles:
        chunks.extend(split_into_chunks(article.text))
    return chunks


def vector_info(articles):
    """Angaben, zu denen die gespeicherten Vektoren passen müssen"""
    return {
        "model": MODEL_NAME,
        "chunk_words": CHUNK_WORDS,
        "overlap_words": OVERLAP_WORDS,
        "articles": len(articles),
    }


def compute_vectors(articles, model):
    """rechnet alle Abschnitte in normierte Vektoren um"""
    chunks = all_chunks(articles)
    vectors = model.encode(chunks, normalize_embeddings=True,
                           batch_size=16, show_progress_bar=True)
    return vectors.astype(np.float16)


def save_vectors(vectors, info):
    """speichert die Vektoren und die Angaben dazu im Ordner vectors"""
    VECTOR_DIR.mkdir(exist_ok=True)
    np.save(VECTOR_FILE, vectors)
    INFO_FILE.write_text(json.dumps(info, indent=2), encoding="utf-8")


def load_vectors(articles):
    """lädt die gespeicherten Vektoren, sonst None"""
    if not VECTOR_FILE.exists() or not INFO_FILE.exists():
        return None
    info = json.loads(INFO_FILE.read_text(encoding="utf-8"))
    if info != vector_info(articles):
        return None
    return np.load(VECTOR_FILE).astype(np.float32)  # 32 damit der Prozessor besser Rechnen kann


class SemanticSearch:
    """semantische Suche, jeder Artikel zählt mit seinem besten Abschnitt (MaxP)"""

    def __init__(self, articles, vectors, model):
        self.model = model
        self.vectors = vectors
        starts = []
        position = 0
        for article in articles:
            starts.append(position)
            position += len(split_into_chunks(article.text))
        self.starts = np.array(starts)

    def search(self, query, k=10):
        """gibt die k besten Artikel als Liste von Artikelnummer und Ähnlichkeit zurück"""
        query_vector = self.model.encode(query, prompt_name=QUERY_PROMPT, normalize_embeddings=True)
        chunk_scores = self.vectors @ query_vector  # Matixmultiplikation
        article_scores = np.maximum.reduceat(chunk_scores, self.starts)
        best = np.argsort(-article_scores)[:k]
        results = []
        for doc in best:
            results.append((int(doc), float(article_scores[doc])))
        return results


if __name__ == "__main__":
    from sentence_transformers import SentenceTransformer
    articles = load_articles()
    model = SentenceTransformer(MODEL_NAME)
    start = time.perf_counter()
    vectors = compute_vectors(articles, model)
    save_vectors(vectors, vector_info(articles))
    minutes = (time.perf_counter() - start) / 60
    print(f"{vectors.shape[0]} Abschnitte in {minutes:.1f} min umgerechnet und gespeichert")
