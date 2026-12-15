# Nachrichtensuche

Suche die zu einer Texteingabe die 10 relevantesten Nachrichtenartikel aus einem vorgegebenen Datensatz liefert. 

## Starten

Voraussetzung: Python (getestet mit 3.14).

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

Unter macOS und Linux heißt die zweite Zeile `source .venv/bin/activate`.

Der Browser öffnet sich unter `http://localhost:8501`. Beim ersten Start lädt die App den Datensatz (rund 27 MB) nach `data/` herunter und bereitet alle Artikel vor, das dauert einige Sekunden. Danach erscheinen die Treffer sofort.