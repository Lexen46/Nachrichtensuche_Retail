# Notizen zu Ansätzen und Bewertung

Diese Notizen fassen die wichtigsten Entscheidungen, die Bewertung und die Grenzen der Lösung zusammen. Alle Zeiten wurden auf einem Windows-PC gemessen, wenn nicht anders angegeben.

## Kurz gesagt

- Zwei grundlegend verschiedene Ansätze: **BM25** vergleicht Wörter, die **semantische Suche** vergleicht Bedeutungen über ein Embedding-Modell.
- Bei 17 Testanfragen, von zwei Bewertern blind bewertet, ist die semantische Suche deutlich besser: **nDCG@10 0,80 gegen 0,54**, besser bei 12 von 16 bewertbaren Anfragen.
- BM25 scheitert, sobald das gesuchte Wort nicht genau so im Text steht (Tippfehler, Englisch, Abkürzung, andere Schreibweise). Bei eindeutigen Fachwörtern und Namen liegt BM25 dagegen vorn oder gleichauf.
- Der naheliegende nächste Schritt ist deshalb eine Kombination beider Ansätze.

## Daten

10kGNAD: 10.273 Artikel aus DER STANDARD, je einem von neun Ressorts zugeordnet, Titel und Text in einem Feld. Die Artikel stammen aus dem Umfeld des One Million Posts Corpus, also vor allem aus Mitte 2015 bis Mitte 2016. Die App lädt den Datensatz beim ersten Start von GitHub und legt ihn in `data/` ab.

## Entscheidungen auf einen Blick

| Nr. | Entscheidung                                                                | Wichtigster Grund | Verworfen, unter anderem |
|---|-----------------------------------------------------------------------------|---|---|
| E1 | Python und Streamlit                                                        | Python ist der Standard für Suche und maschinelles Lernen, Streamlit liefert eine Weboberfläche in wenigen Zeilen | Gradio, Flask oder FastAPI mit eigener Webseite, Kommandozeile |
| E2 | Alle 10.273 Artikel durchsuchbar                                            | Der Datensatz ist für Klassifikation in Trainings- und Testteil getrennt, für die Suche zählt der ganze Bestand | nur einen Teil verwenden |
| E3 | Daten beim ersten Start herunterladen                                       | Originalquelle, nur Standardbibliothek, und die Daten werden nicht selbst weitergegeben | Datei ins Repository legen, über Hugging Face laden |
| E4 | Okapi BM25 in der Lucene-Variante                                           | Standard der klassischen Suche, robuster als TF-IDF dank Sättigung und Längenkorrektur | TF-IDF (als Summe oder mit Kosinus), BM25L und BM25+, BM25F, Query Likelihood |
| E5 | BM25 selbst implementieren, mit invertiertem Index                          | Formel nachvollziehbar, Vorverarbeitung frei wählbar, abgesichert durch Tests und den Abgleich mit bm25s | bm25s oder rank_bm25 direkt, Elasticsearch, SQLite FTS5 |
| E6 | Vorverarbeitung: alles klein, Zahlenregel, Stoppwörter, Snowball-Stemmer | BM25 vergleicht Zeichen für Zeichen, also sollen gleiche Wörter gleich aussehen: „Rapid“ wie „rapid“, „1.000“ wie „1000“, „Flüchtlinge“ wie „Flüchtling“. Stoppwörter tragen keine Bedeutung und machen 41 % aller Wörter aus | Lemmatisierung mit Simplemma oder spaCy (braucht korrekte Großschreibung, Nutzer tippen oft klein), Stemmer CISTEM |
| E7 | Zusammengesetzte Wörter: entworfen, nicht eingebaut                         | Zuerst sollte ein getesteter und bewerteter Kern stehen | Zeichen-n-Gramme |
| E8 | Zweiter Ansatz: semantische Suche mit einem Embedding-Modell                | grundlegend anders als BM25, lokal und kostenlos, Stand der Technik für Bedeutungssuche | Sprachmodell als Neusortierer, LSA, statische Embeddings, SPLADE, ColBERT, kostenpflichtige APIs |
| E9 | Modell harrier-oss-v1-270m | bester Wert beim Suchen unter den kleinen Modellen mit freier Lizenz, läuft auf der CPU, und in zwei Runden Probesuchen sichtbar besser als granite | granite-embedding-97m (schneller, aber schwächer), größere Modelle wie BGE-M3 oder Qwen3-Embedding (für die CPU zu groß), Jina (Lizenz nur nicht kommerziell), multilingual-e5-small (nur 512 Token), ein eigenes Modell trainieren |
| E10 | Lange Artikel in Abschnitte teilen, bester Abschnitt zählt (MaxP)           | Themen weiter hinten bleiben auffindbar, in der Literatur am wirksamsten | nur den Anfang nehmen, ein Vektor für den ganzen Artikel |
| E11 | Vektoren mit numpy durchsuchen, ohne Vektordatenbank                        | bei 21.338 Abschnitten 2 bis 3 ms, Vektoren einmal berechnet und mitgeliefert | FAISS, HNSW, Vektordatenbank |
| E12 | Bewertung mit eigenen Testanfragen, Pooling und zwei Bewertern              | Es gibt keine fertigen Relevanzurteile für diesen Datensatz | automatisch erzeugte Anfragen, fremde Testsammlung, nur Probesuchen |
| E13 | Kennzahlen nDCG@10, P@10 und Permutationstest                               | nDCG nutzt die Notenstufen und die Reihenfolge | MAP, MRR, Recall |
| E14 | Eine Seite mit Suchfeld, Auswahl des Verfahrens und Vergleich nebeneinander | Beide Ansätze lassen sich direkt vergleichen | zwischen den Verfahren umschalten statt nebeneinander, Ergebnistabelle |
| E15 | Virtuelle Umgebung mit getesteten Mindestversionen | auf einem fremden Rechner mit vier Befehlen startbar, nur mit dem, was Python schon mitbringt | uv mit Lock-Datei, feste Versionen, Docker |

## Ansatz 1: BM25

**Formel:** Okapi BM25 in der Lucene-Variante mit k1 = 1,2 und b = 0,75. Die Punkte eines Artikels sind die Summe über die Suchwörter aus Seltenheit des Worts (IDF), Häufigkeit im Artikel (mit Sättigung) und Längenkorrektur.

**Vorverarbeitung** (`preprocessing.py`), für Artikel und Anfrage gleich:
1. Zahlenregel: Tausenderpunkte entfernen (`10.000` → `10000`), Dezimalkomma zu `_` (`3,5` → `3_5`), `%` zu „prozent“
2. Kleinschreibung und Zerlegen in Wörter
3. Stoppwörter entfernen: die Snowball-Liste für Deutsch (231 Wörter) plus 10 Fragewörter wie „warum“ oder „wie“
4. Wortstämme mit dem Snowball-Stemmer für Deutsch („Flüchtlinge“ → „fluchtling“), mit Zwischenspeicher für schon gesehene Wörter (77 s → 12 s für alle Artikel)

**Implementierung** (`bm25.py`): selbst geschrieben statt einer fertigen Bibliothek, damit die Formel im Code nachvollziehbar ist und die Vorverarbeitung frei wählbar bleibt. Ein invertierter Index (Wort → Artikel, die es enthalten) sorgt dafür, dass nur Artikel mit mindestens einem Suchwort berechnet werden. 

**Absicherung:** ein von Hand nachgerechnetes Beispiel und ein Abgleich mit der Bibliothek bm25s auf allen Artikeln. Die Top 10 sind identisch, die Punkte genau 2,2-mal so hoch, weil bm25s den konstanten Faktor k1 + 1 weglässt.

**Bewusst nicht gemacht:**
- Keine Datenbank oder Suchmaschine: Die Artikel ändern sich nicht, es gibt keine Filter und keine gleichzeitigen Schreibzugriffe. Im Produktivbetrieb wäre Elasticsearch oder OpenSearch mit einem Analyzer für Deutsch die richtige Wahl.
- Der Index wird nicht gespeichert, sondern beim Start neu gebaut (rund 9 s, fast alles Vorverarbeitung). Neu bauen passt immer zum aktuellen Code der Vorverarbeitung. Eine gespeicherte Datei bräuchte eine Prüfung, etwa über eine Prüfsumme der Vorverarbeitung.
- Keine Zerlegung zusammengesetzter Wörter („Bundespräsidentenwahl“ → „bundes“ + „präsident“ + „wahl“), siehe Grenzen.

## Ansatz 2: semantische Suche

**Prinzip:** Ein Embedding-Modell macht aus jedem Text einen Vektor aus 640 Zahlen, ähnliche Bedeutung ergibt ähnliche Vektoren. Gesucht wird über die Kosinus-Ähnlichkeit zwischen Anfrage und Artikeln.

**Modell:** [harrier-oss-v1-270m](https://huggingface.co/microsoft/harrier-oss-v1-270m) von Microsoft, MIT-Lizenz, mehrsprachig, Texte bis 32.768 Token. Anfragen bekommen die vom Modell vorgesehene Anweisung für Websuchen vorangestellt, Artikel nicht.

**Auswahl:** Lokal und kostenlos musste es sein, also keine kostenpflichtigen APIs. In die engere Wahl kamen harrier-oss-v1-270m und das kleinere granite-embedding-97m-multilingual-r2 von IBM. Bei zwei Runden Probesuchen lieferte harrier die besseren Treffer (zweite Runde, zehn Anfragen, blind bewertet: 25,5 gegen 20,5 von 30 Punkten). granite ist schneller (7 ms gegen 25 ms pro Anfrage, 10 gegen 24 Minuten für den ersten Abschnitt aller Artikel). Bei unserer Datenmenge fällt das nicht ins Gewicht, deshalb harrier.

**Lange Artikel:** Jeder Artikel wird in Abschnitte von 250 Wörtern geteilt, die sich um 50 Wörter überlappen (21.338 Abschnitte, höchstens 24 pro Artikel). Ein Artikel zählt mit seinem besten Abschnitt (MaxP). So bleiben auch Themen weiter hinten in langen Artikeln auffindbar. Befund aus der Bewertung: Bei 72 von 170 Treffern (42 %) lag der beste Abschnitt nicht am Anfang des Artikels.

**Vektoren:** einmal berechnet (44,5 Minuten auf der CPU) und im Repository in `vectors/` abgelegt, in halber Genauigkeit (float16, 27 MB). Das Modell liefert ohnehin nur etwa diese Genauigkeit. `vectors.json` hält Modell, Abschnittslänge und Artikelzahl fest. Passt etwas nicht, berechnet die App die Vektoren neu.

**Suche:** eine Matrix-Vektor-Multiplikation mit numpy über alle Abschnitte (2 bis 3 ms), dann pro Artikel der beste Wert. Dazu kommen rund 25 ms, um die Anfrage in einen Vektor umzurechnen. Bei Millionen Artikeln bräuchte man einen Index für nächste Nachbarn wie HNSW oder FAISS.

**Start:** Allein der Import von sentence-transformers samt PyTorch dauert 16,6 Sekunden. Die schweren Bibliotheken werden deshalb nicht am Anfang von app.py importiert, sondern erst, wenn die Seite schon angezeigt wird. Direkt danach werden beide Verfahren vorbereitet. Die Seite ist sofort da, das Laden ist sichtbar.

## Bewertung

**Vorgehen:**
1. **17 Testanfragen** in 14 Arten (`evaluation/queries.json`), damit Stärken und Schwächen beider Ansätze sichtbar werden: Name, Thema, mehrdeutiges Wort, Umschreibung, Frage, Ereignis, Tippfehler, Englisch, Abkürzung, zusammengesetztes Wort, Kombination zweier Begriffe, Schreibweise, Verneinung und eine Anfrage ohne passenden Artikel. Name, Thema und Englisch haben je zwei Anfragen, die übrigen eine.
2. Zu jeder Anfrage steht **vorher** fest, was als relevant zählt, damit die Grenze beim Bewerten nicht nach den Treffern gezogen wird.
3. **Pooling:** Die Top 10 beider Verfahren kommen gemischt und ohne Angabe des Verfahrens in einen Bewertungsbogen, jeder Artikel nur einmal (`make_pool.py`, 267 Artikel). Welches Verfahren was auf welchem Platz gefunden hat, steht getrennt in `runs.json`.
4. **Noten:** 2 = Hauptthema, 1 = Thema mit eigenem Gewicht, aber nicht Hauptsache, 0 = nicht relevant. Reichten die ersten 500 Zeichen nicht, wurde der ganze Artikel gelesen.
5. **Zwei Bewerter**, unabhängig voneinander: ich und als zweiter Bewerter das Sprachmodell Claude (`pool_claude.csv`). Das gewichtete Kappa liegt bei 0,76 (deutliche Übereinstimmung). Maßgeblich sind meine Noten in `pool.csv`.

**Kennzahlen** (`evaluate.py`):
- **nDCG@10** als Hauptkennzahl: Noten der Top 10, vordere Plätze stärker gewichtet, geteilt durch das bestmögliche Ergebnis
- **P@10:** Anteil der Treffer mit Note 1 oder 2
- **Permutationstest:** Wie oft entstünde ein so großer Unterschied, wenn bei jeder Anfrage der Zufall entschiede, welches Verfahren vorn liegt? Alle 65.536 Möglichkeiten werden durchprobiert.

**Ergebnis:**

| Anfrage | Art | nDCG BM25 | nDCG semantisch |
|---|---|---|---|
| Elon Musk | Name | 0,86 | 0,95 |
| Netflix | Name | 0,92 | 0,91 |
| Mindestsicherung | Thema | 0,93 | 0,87 |
| Dinosaurier | Thema | 0,48 | 0,80 |
| Golf | mehrdeutig | 0,65 | 0,66 |
| Autokonzern schummelt bei Dieselmotoren | Umschreibung | 0,82 | 0,86 |
| Warum sind Drogen schlecht? | Frage | 0,38 | 0,84 |
| Anschläge in Paris im November 2015 | Ereignis | 0,62 | 0,59 |
| Dopping im Sport | Tippfehler | 0,00 | 0,97 |
| Hungary border fence refugees | Englisch | 0,04 | 0,95 |
| virtual reality headset | Englisch | 0,84 | 0,93 |
| KI | Abkürzung | 0,00 | 0,43 |
| Wahl Bundespräsident | Kompositum | 0,74 | 0,69 |
| Flüchtlinge Schule | Kombination | 0,79 | 0,99 |
| GTA6 | Schreibweise | 0,00 | 0,78 |
| Apple ohne iPhone | Verneinung | 0,50 | 0,65 |
| Zorro | ohne Treffer | nicht bewertbar | nicht bewertbar |
| **Mittel über 16 Anfragen** | | **0,54** | **0,80** |

![nDCG@10 je Anfrage, BM25 gegen semantisch](evaluation/nDCG_je_Anfrage.png)

P@10: 0,58 gegen 0,77. Besser bei: semantisch 12, BM25 4, gleich 0. Permutationstest p = 0,003.

**Beobachtungen:**
- **BM25 scheitert ganz** bei „Dopping“, „Hungary border fence“, „KI“ und „GTA6“. Das gesuchte Wort steht dort nicht genau so im Text: „GTA6“ wird zu einem einzigen Wort, das in keinem Artikel vorkommt, „KI“ steht in nur 5 Artikeln, „künstliche Intelligenz“ in 32.
- **BM25 liegt vorn** bei „Mindestsicherung“, „Anschläge in Paris“, „Wahl Bundespräsident“ und knapp bei „Netflix“: eindeutige Fachwörter und Namen, die in den relevanten Artikeln wörtlich vorkommen.
- **Zusammengesetzte Wörter:** Ich hatte erwartet, dass BM25 bei „Wahl Bundespräsident“ verliert, weil 105 Artikel nur „Bundespräsidentenwahl“ schreiben. BM25 lag trotzdem vorn, weil genug Artikel auch die getrennten Wörter enthalten. Ein Beispiel reicht nicht für eine Aussage.
- **Anfrage ohne Treffer:** Zu „Zorro“ gibt es keinen Artikel. BM25 meldet das, die semantische Suche zeigt trotzdem zehn Artikel über Schauspieler, Filme und Unterhaltung. Sie erkennt also, wovon Zorro handelt, sagt aber nicht, dass es zur Frage selbst nichts gibt.
- **Gleiche Wortstämme, andere Bedeutung:** Bei „Robbe“ kommt das Wort selbst nie vor, der Wortstamm passt aber zu „Robben“, meist dem Fußballer Arjen Robben. BM25 findet deshalb Sportartikel.
- **Wort da, Thema nicht:** Bei „Dinosaurier“ steht bei BM25 auf Platz 1 ein Artikel über „putzige Dinosaurier aus Wolle“, auf Platz 3 eine Werbekampagne mit Dinosauriern und auf Platz 10 Microsoft als „IT-Dinosaurier“. BM25 zählt, wie oft das Wort vorkommt, nicht wie es gemeint ist. Die semantische Suche bringt mehr Artikel über Fossilien und Forschung (nDCG 0,80 gegen 0,48).

## Grenzen

- **Wenige Anfragen:** 17 Anfragen, die meisten Arten mit nur einer. Die Ergebnisse je Art sind Beispiele, keine belastbaren Aussagen. Andere Anfragen, etwa lauter exakte Fachbegriffe, könnten anders ausgehen.
- **Pooling:** Bewertet wurden nur Artikel, die eines der beiden Verfahren gefunden hat. Relevante Artikel, die keines findet, kennen wir nicht. Für den Vergleich ist das fair, beide werden am selben Maßstab gemessen.
- **Anfragen und Bewerter:** Einen Teil der Anfragen habe ich selbst entworfen. Die übrigen hat Claude vorgeschlagen, ich habe sie ausgewählt und angepasst. Die Relevanzsätze hat Claude formuliert, ich habe sie geprüft. Claude war zugleich zweiter Bewerter. Automatische Urteile von Sprachmodellen stimmen in Studien gut mit menschlichen überein, sind aber oft weniger streng. Deshalb zählen meine Noten.
- **Keine Mindestähnlichkeit:** Die semantische Suche zeigt immer zehn Treffer, auch wenn nichts passt (siehe „Zorro“).
- **Keine Wortzerlegung für BM25:** In der Literatur ist sie für deutsche Suche eine der wirksamsten Verbesserungen. Sie wurde entworfen, aber nicht eingebaut, weil zuerst ein getesteter und bewerteter Kern stehen sollte.
- **Überschriften:** Die Überschrift ist der erste Satz. Bei Ordnungszahlen wie „Am 28. November“ endet sie zu früh (247 Artikel). Das betrifft nur die Anzeige. Eine Regel mit regulärem Ausdruck hätte die meisten Fälle verbessert, aber andere falsch behandelt. Sauber ginge es mit einem Satzzerleger wie spaCy.
- **Nur CPU:** Alles läuft ohne Grafikkarte. Größere Modelle wären möglich, aber deutlich langsamer.

## Nächste Schritte

1. **Beide Verfahren kombinieren**, zum Beispiel mit Reciprocal Rank Fusion. BM25 ist stark bei exakten Begriffen, die semantische Suche bei allem anderen.
2. **Wortzerlegung** für BM25, zuschaltbar, und mit und ohne vergleichen.
3. **Mindestähnlichkeit** für die semantische Suche oder ein Hinweis wie „Keine genauen Treffer, ähnliche Themen:“. Die Schwelle ließe sich aus den Noten ablesen, die Werte stehen in `runs.json`.
4. **Bewertung erweitern:** mehr Anfragen pro Art.
5. **Abschnitte an Satzgrenzen** statt nach Wortzahl, und ein Vergleich mit einem Vektor für den ganzen Artikel.
6. **Weitere Tests:** die semantische Suche mit einem kleinen Ersatzmodell, das Neuberechnen der Vektoren und die Oberfläche mit Streamlits AppTest.
7. **Schnellerer Start:** die Wortlisten der Vorverarbeitung speichern, mit Prüfsumme über den Code der Vorverarbeitung.
