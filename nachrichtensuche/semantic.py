"""Semantische Suche mit Embeddings"""
import json
import time

import numpy as np
from sentence_transformers import SentenceTransformer

from nachrichtensuche.data import DATA_FILE, load_articles

MODEL_NAME = "microsoft/harrier-oss-v1-270m"
CHUNK_WORDS = 250
OVERLAP_WORDS = 50
VECTOR_FILE = DATA_FILE.parent / "vectors.npy"
INFO_FILE = DATA_FILE.parent / "vectors.json"


def split_into_chunks(text, size=CHUNK_WORDS, overlap=OVERLAP_WORDS):
    """teilt einen Text in Abschnitte, die sich um einige Wörter überlappen"""
    words = text.split() #Zerlegt an jedem leerzeichen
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
    """speichert die Vektoren und die Angaben dazu im Datenordner"""
    np.save(VECTOR_FILE, vectors)
    INFO_FILE.write_text(json.dumps(info, indent=2), encoding="utf-8")


if __name__ == "__main__":
    articles = load_articles()
    model = SentenceTransformer(MODEL_NAME)
    start = time.perf_counter()
    vectors = compute_vectors(articles, model)
    save_vectors(vectors, vector_info(articles))
    minutes = (time.perf_counter() - start) / 60
    print(f"{vectors.shape[0]} Abschnitte in {minutes:.1f} min umgerechnet und gespeichert")