"""Oberfläche der Nachrichtensuche"""
import streamlit as st

from nachrichtensuche.bm25 import BM25
from nachrichtensuche.data import load_articles
from nachrichtensuche.display import first_sentence
from nachrichtensuche.preprocessing import analyze
from nachrichtensuche.semantic import MODEL_NAME, SemanticSearch, load_vectors
from sentence_transformers import SentenceTransformer


@st.cache_resource
def get_articles():
    """lädt die Artikel"""
    return load_articles()


# nach ersten laufen, nur noch das gespeicherte Ergebnis, welches immer gleich ist
@st.cache_resource
def load_bm25():
    """baut den BM25-Index"""
    docs = []
    for article in get_articles():
        docs.append(analyze(article.text))
    return BM25(docs)


@st.cache_resource
def load_semantic():
    """lädt Modell und Vektoren für die semantische Suche, nur beim ersten Aufruf"""
    articles = get_articles()
    vectors = load_vectors(articles)
    if vectors is None:
        return None
    return SemanticSearch(articles, vectors, SentenceTransformer(MODEL_NAME))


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
    if semantic is None:
        load_semantic.clear()  # nicht merken, beim nächsten Mal neu versuchen
        st.error("Die Vektoren fehlen oder passen nicht zu den Einstellungen. "
                 "Bitte einmal `python -m nachrichtensuche.semantic` ausführen.")
        return
    show_results(articles, semantic.search(query, k=k), "Ähnlichkeit")


articles = get_articles()

st.title("Nachrichtensuche")
# Wenn man mehr oder weniger als 10 Artikel haben möchte
with st.sidebar:
    method = st.radio("Verfahren", ["BM25", "Semantisch", "Beide nebeneinander"])
    k = st.slider("Anzahl Treffer", min_value=1, max_value=50, value=10)
query = st.text_input("Suchbegriff")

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
