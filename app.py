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

def show_results(articles, results, unit):
    """zeigt die Treffer mit Platz, Überschrift, Ressort, Wert und aufklappbarem Artikel"""
    place = 1
    for doc, score in results:
        article = articles[doc]
        st.subheader(f"{place}. {first_sentence(article.text)}")
        st.caption(f"{article.label} · {score:.2f} {unit}")
        with st.expander("Ganzen Artikel anzeigen"):
            st.text(article.text)
        place += 1


articles, index = load_index()

st.title("Nachrichtensuche")
#Wenn man mehr oder weniger als 10 Artikel haben möchte
with st.sidebar:
    k = st.slider("Anzahl Treffer", min_value=1, max_value=50, value=10)
query = st.text_input("Suchbegriff")

if not query:
    st.stop()

terms = analyze(query)
if not terms:
    st.info("Die Suche enthält nur Füllwörter wie „wer“, „ist“ oder „der“. Bitte ein inhaltliches Wort ergänzen.")
    st.stop()

all_results = index.search(terms, k=len(articles))
if not all_results:
    st.info("Kein Artikel enthält eines der Suchwörter.")
    st.stop()

st.caption(f"{len(all_results)} Artikel enthalten mindestens ein Suchwort.")

show_results(articles, all_results[:k], "Punkte")