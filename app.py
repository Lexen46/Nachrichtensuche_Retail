"""Oberfläche der Nachrichtensuche"""
import numpy as np
import streamlit as st


from nachrichtensuche.bm25 import BM25
from nachrichtensuche.data import load_articles
from nachrichtensuche.display import first_sentence
from nachrichtensuche.preprocessing import analyze
from nachrichtensuche.semantic import (MODEL_NAME, SemanticSearch, compute_vectors, load_vectors,
                                       save_vectors, vector_info)


@st.cache_resource
def get_articles():
    """lädt die Artikel"""
    return load_articles()


@st.cache_resource
def load_bm25():
    """baut den BM25-Index"""
    docs = []
    for article in get_articles():
        docs.append(analyze(article.text))
    return BM25(docs)


@st.cache_resource(show_spinner="Semantische Suche wird geladen. Fehlen die Vektoren, werden sie berechnet, "
                                "das dauert auf der CPU rund 45 Minuten.")
def load_semantic():
    """lädt Modell und Vektoren für die semantische Suche, berechnet die Vektoren, falls sie fehlen"""
    from sentence_transformers import SentenceTransformer
    articles = get_articles()
    model = SentenceTransformer(MODEL_NAME)
    vectors = load_vectors(articles)
    if vectors is None:
        vectors = compute_vectors(articles, model)
        save_vectors(vectors, vector_info(articles))
        vectors = vectors.astype(np.float32)
    return SemanticSearch(articles, vectors, model)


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


def show_bm25(articles, query, k):
    """BM25-Suche mit Trefferzahl und Hinweisen"""
    index = load_bm25()
    terms = analyze(query)
    if not terms:
        st.info("Die Suche enthält nur Füllwörter wie „wer“, „ist“ oder „der“. Bitte ein inhaltliches Wort ergänzen.")
        return
    all_results = index.search(terms, k=len(articles))
    if not all_results:
        st.info("Kein Artikel enthält eines der Suchwörter.")
        return
    st.caption(f"{len(all_results)} Artikel enthalten mindestens ein Suchwort.")
    show_results(articles, all_results[:k], "Punkte")


def show_semantic(articles, query, k):
    """semantische Suche, liefert immer die k ähnlichsten Artikel"""
    semantic = load_semantic()
    show_results(articles, semantic.search(query, k=k), "Ähnlichkeit")


articles = get_articles()

st.title("Nachrichtensuche")
with st.sidebar:
    method = st.radio("Verfahren", ["BM25", "Semantisch", "Beide nebeneinander"])
    # Wenn man mehr oder weniger als 10 Artikel haben möchte
    k = st.slider("Anzahl Treffer", min_value=1, max_value=50, value=10)
query = st.text_input("Suchbegriff")

# beim Start vorwärmen: Seite und Suchfeld sind schon da, das Laden ist sichtbar
load_bm25()
load_semantic()

if not query:
    st.stop()

if method == "BM25":
    show_bm25(articles, query, k)
elif method == "Semantisch":
    show_semantic(articles, query, k)
else:
    left, right = st.columns(2)
    with left:
        st.header("BM25")
        show_bm25(articles, query, k)
    with right:
        st.header("Semantisch")
        show_semantic(articles, query, k)
