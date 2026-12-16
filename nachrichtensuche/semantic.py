"""Semantische Suche mit Embeddings"""

CHUNK_WORDS = 250
OVERLAP_WORDS = 50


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