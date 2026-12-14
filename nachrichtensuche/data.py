"""Datensatz 10kGNAD einlesen"""
import csv
from dataclasses import dataclass

@dataclass
class Article:
    id: int
    label: str  # Ressort
    text: str   # titel und text

def read_articles(path):
    """Liest die CSV und gibt eine liste aus Artikeln zurück"""
    articles = []
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter=";")
        i = 0
        for row in reader:
            articles.append(Article(id=i, label=row[0], text=row[1]))
            i += 1
    return articles
