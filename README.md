# Nachrichtensuche

Eine Suche, die zu einer Texteingabe die 10 relevantesten Artikel aus 10.273 Nachrichtenartikeln der österreichischen Zeitung DER STANDARD liefert (Datensatz [10kGNAD](https://github.com/tblock/10kGNAD)). Sie arbeitet mit zwei grundlegend verschiedenen Ansätzen:

- **BM25**, ein klassisches Verfahren, das gleiche Wörter zählt und gewichtet. Selbst implementiert, mit eigener Vorverarbeitung für Deutsch.
- **Semantische Suche** mit dem Embedding-Modell [harrier-oss-v1-270m](https://huggingface.co/microsoft/harrier-oss-v1-270m). Sie vergleicht die Bedeutung von Anfrage und Artikel, nicht die Wörter. Läuft lokal auf der CPU, ohne kostenpflichtige Dienste.

In der Oberfläche lassen sich beide einzeln oder nebeneinander ausprobieren.

## Starten

Voraussetzung: Python (getestet mit 3.14).

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

Unter macOS und Linux heißt die zweite Zeile `source .venv/bin/activate`.

Der Browser öffnet sich unter `http://localhost:8501`. Beim ersten Start

- lädt die App den Datensatz (rund 27 MB) nach `data/` herunter,
- lädt das Modell harrier-oss-v1-270m herunter (einige Hundert MB),
- bereitet beide Suchen vor. Das dauert etwa eine halbe Minute, dazu kommt die Zeit für die Downloads. Der Fortschritt ist zu sehen.

Danach erscheinen die Treffer sofort. Die Vektoren aller Artikel liegen fertig im Ordner `vectors/`. Neu erzeugen lassen sie sich mit `python -m nachrichtensuche.semantic`, das dauert auf der CPU rund 45 Minuten.

## Benutzung

Suchbegriff eingeben und Enter drücken. In der Seitenleiste lässt sich das Verfahren wählen (BM25, Semantisch oder beide nebeneinander) und die Zahl der Treffer ändern, voreingestellt sind 10.

## Tests

    pip install -r requirements-dev.txt
    python -m pytest

Die Tests prüfen die Vorverarbeitung, die BM25-Formel an einem von Hand nachgerechneten Beispiel und im Abgleich mit der Bibliothek bm25s auf allen Artikeln sowie die Aufteilung in Abschnitte.

## Bewertung

    python -m evaluation.evaluate

Berechnet die Kennzahlen aus den bewerteten Treffern von 17 Testanfragen. Ergebnis:

| | BM25 | semantisch |
|---|---|---|
| nDCG@10 | 0,54 | 0,80 |
| P@10 | 0,58 | 0,77 |

Die semantische Suche ist bei 12 von 16 Anfragen besser. Vorgehen, Ergebnisse je Anfrage und Grenzen stehen in [NOTES.md](NOTES.md).

## Aufbau

    app.py                    Oberfläche (Streamlit)
    nachrichtensuche/
        data.py               Datensatz laden
        preprocessing.py      Vorverarbeitung für BM25
        bm25.py               BM25 mit invertiertem Index
        semantic.py           semantische Suche: Abschnitte, Vektoren, Suche
        display.py            Überschrift aus dem ersten Satz
        stopwords_de.txt      Stoppwortliste
    vectors/                  vorberechnete Vektoren aller Abschnitte
    evaluation/               Testanfragen, Bewertungsbogen, Urteile, Kennzahlen
    tests/                    Tests

## Weitere Unterlagen

- [NOTES.md](NOTES.md): Ansätze, Entscheidungen, Bewertung, Grenzen und nächste Schritte
- [THIRD_PARTY_LICENSES.md](THIRD_PARTY_LICENSES.md): Lizenzen von Datensatz, Modell und Bibliotheken
