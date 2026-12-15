"""Oberfläche der Nachrichtensuche"""
import streamlit as st

from nachrichtensuche.bm25 import BM25
from nachrichtensuche.data import load_articles
from nachrichtensuche.display import first_sentence
from nachrichtensuche.preprocessing import analyze

#nach ersten laufen, nur noch das gespeicherte Ergebnis, welches immer gleich ist
@st.cache_resource
def load_index():
    """lädt die Artikel und baut den Index, nur beim ersten Aufruf"""
    articles = load_articles()
    index = BM25([analyze(a.text) for a in articles])
    return articles, index


articles, index = load_index()

st.title("Nachrichtensuche")
query = st.text_input("Suchbegriff")

if query:
    results = index.search(analyze(query))
    if not results:
        st.info("Kein Artikel enthält eines der Suchwörter.")
    place = 1
    for doc, score in results:
        article = articles[doc]
        st.subheader(f"{place}. {first_sentence(article.text)}")
        st.caption(f"{article.label} · {score:.2f} Punkte")
        place += 1