"""Datensatz 10kGNAD einlesen"""
import csv
from dataclasses import dataclass


EXPECTED_ARTICLES = 10273

@dataclass
class Article:
    id: int
    label: str  # Ressort
    text: str   # titel und text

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

def load_articles(path):
    """prüft, ob es genau 10273 Artikel sind"""
    articles = read_articles(path)
    if len(articles) != EXPECTED_ARTICLES:
        raise ValueError(f"{len(articles)} statt {EXPECTED_ARTICLES} Artikel gelesen")
    return articles