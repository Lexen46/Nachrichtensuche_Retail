"""Treffer für die Anzeige aufbereiten"""
import re

MAX_LENGTH = 120


def first_sentence(text, max_length=MAX_LENGTH):
    """gibt den ersten Satz als Überschrift zurück, zu lange Sätze werden gekürzt"""
    match = re.match(r"(.+?[.!?])\s", text)
    if match and len(match.group(1)) <= max_length:
        return match.group(1)
    return text[:max_length] + "…"


def print_results(articles, results):
    """gibt die Treffer mit Platz, Ressort, Punkten und Satz aus"""
    place = 1
    for doc, score in results:
        article = articles[doc]
        print(f"{place:2}. [{article.label}] {score:.2f}  {first_sentence(article.text)}")
        place += 1
