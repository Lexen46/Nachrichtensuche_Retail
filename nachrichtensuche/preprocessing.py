"""Texte für die Suche vorbereiten"""
import re


def analyze(text):
    """schreibt alles klein und zerlegt in wörter"""
    return re.findall(r"\w+", text.lower())