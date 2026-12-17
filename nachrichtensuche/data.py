"""Datensatz 10kGNAD einlesen"""
import csv
from dataclasses import dataclass
import urllib.request
from pathlib import Path

DATA_URL = "https://raw.githubusercontent.com/tblock/10kGNAD/master/articles.csv"
DATA_FILE = Path(__file__).resolve().parent.parent / "data" / "articles.csv"
EXPECTED_ARTICLES = 10273


@dataclass
class Article:
    id: int
    label: str  # Ressort
    text: str  # titel und text


def read_articles(path):
    """Liest die CSV und gibt eine liste aus Artikeln zurück"""
    articles = []
    with open(path, encoding="utf-8", newline="") as file:
        # texte mit Semikolon stehen in einfachen Anführungszeichen und werden mit quotechar erkannt
        reader = csv.reader(file, delimiter=";", quotechar="'")
        i = 0
        for row in reader:
            if len(row) != 2:
                raise ValueError(f"Zeile {i + 1} hat {len(row)} statt 2 Spalten")
            articles.append(Article(id=i, label=row[0], text=row[1]))
            i += 1
    return articles


def load_articles(path=DATA_FILE):
    """Lädt die Datei herunter, liest die Artikel ein und prüft"""
    path = Path(path)
    if not path.exists():
        download(path)
    articles = read_articles(path)
    check(articles)
    return articles


def download(path):
    """Lädt die CSV herunter."""
    path.parent.mkdir(parents=True, exist_ok=True)
    partial = path.with_suffix(".part")
    urllib.request.urlretrieve(DATA_URL, partial)
    try:
        check(read_articles(partial))
    except ValueError:
        partial.unlink()
        raise
    partial.replace(path)


def check(articles):
    """Prüft, ob es genau 10273 Artikel sind"""
    if len(articles) != EXPECTED_ARTICLES:
        raise ValueError(f"{len(articles)} statt {EXPECTED_ARTICLES} Artikel gelesen")
