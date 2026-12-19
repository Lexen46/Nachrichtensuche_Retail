"""Texte für die Suche vorbereiten"""
import re
from pathlib import Path

import snowballstemmer

STOPWORD_FILE = Path(__file__).with_name("stopwords_de.txt")
STEMMER = snowballstemmer.stemmer("german")
STEM_CACHE = {}


def load_stopwords(path=STOPWORD_FILE):
    """liest die Stoppwortliste"""
    words = set()
    for line in path.read_text(encoding="utf-8").splitlines():
        # Kommentare, Leerzeichen entfernen
        word = line.split("#")[0].strip()
        if word:
            words.add(word)
    return words


STOPWORDS = load_stopwords()


def stem(word):
    """kürzt ein Wort auf seinen Stamm und speichert es im Cache"""
    if word not in STEM_CACHE:
        STEM_CACHE[word] = STEMMER.stemWord(word)
    return STEM_CACHE[word]


def normalize_numbers(text):
    """verhindert trennung der zahlen"""
    text = re.sub(r"(?<=\d)\.(?=\d{3}\b)", "", text)
    text = re.sub(r"(?<=\d),(?=\d)", "_", text)
    text = text.replace("%", " Prozent ")
    return text


def analyze(text):
    """schreibt alles klein, zerlegt in Wörter und entfernt Stoppwörter und kürzt auf den Wortstamm"""
    result = []
    for word in re.findall(r"\w+", normalize_numbers(text).lower()):
        if word not in STOPWORDS:
            result.append(stem(word))
    return result
