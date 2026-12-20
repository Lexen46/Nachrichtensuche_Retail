# Lizenzen von Daten, Modell und Bibliotheken

## Datensatz 10kGNAD

Die Artikel stammen aus dem Datensatz [10kGNAD](https://github.com/tblock/10kGNAD) (Ten Thousand German News Articles Dataset) von Timo Block, aufgebaut auf dem [One Million Posts Corpus](https://ofai.github.io/million-post-corpus/) des Österreichischen Forschungsinstituts für Artificial Intelligence (OFAI). Die Texte stammen von DER STANDARD.

Wie von den Autoren des Datensatzes erbeten, hier die Quelle des Korpus: Dietmar Schabus, Marcin Skowron, Martin Trapp. One Million Posts: A Data Set of German Online Discussions. In: Proceedings of the 40th International ACM SIGIR Conference on Research and Development in Information Retrieval (SIGIR 2017), S. 1241 bis 1244. DOI: [10.1145/3077136.3080711](https://doi.org/10.1145/3077136.3080711)

Lizenz: [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/deed.de), also Namensnennung, nicht kommerziell und Weitergabe unter gleichen Bedingungen.

Der Datensatz selbst liegt nicht im Repository, die App lädt ihn beim ersten Start herunter. Aus ihm abgeleitet und deshalb unter derselben Lizenz stehen:

- `vectors/vectors.npy`: die Vektoren aller Abschnitte der Artikel
- `evaluation/pool.csv` und `evaluation/pool_claude.csv`: enthalten die ersten 500 Zeichen der bewerteten Artikel
- `evaluation/runs.json`: Artikelnummern und Werte der Treffer

## Modell harrier-oss-v1-270m

[microsoft/harrier-oss-v1-270m](https://huggingface.co/microsoft/harrier-oss-v1-270m), MIT-Lizenz. Das Modell liegt nicht im Repository, es wird beim ersten Start von Hugging Face heruntergeladen. Die Vektoren in `vectors/` wurden damit berechnet.

## Stoppwortliste

`nachrichtensuche/stopwords_de.txt` enthält die deutsche Stoppwortliste des Snowball-Projekts (https://snowballstem.org/algorithms/german/stop.txt), ergänzt um zehn eigene Fragewörter. Die Snowball-Liste steht unter folgender Lizenz:

```
Copyright (c) 2001, Dr Martin Porter,
Copyright (c) 2002, Richard Boulton.
All rights reserved.

Redistribution and use in source and binary forms, with or without
modification, are permitted provided that the following conditions are met:

1. Redistributions of source code must retain the above copyright notice,
   this list of conditions and the following disclaimer.

2. Redistributions in binary form must reproduce the above copyright notice,
   this list of conditions and the following disclaimer in the documentation
   and/or other materials provided with the distribution.

3. Neither the name of the copyright holder nor the names of its contributors
   may be used to endorse or promote products derived from this software
   without specific prior written permission.

THIS SOFTWARE IS PROVIDED BY THE COPYRIGHT HOLDERS AND CONTRIBUTORS "AS IS"
AND ANY EXPRESS OR IMPLIED WARRANTIES, INCLUDING, BUT NOT LIMITED TO, THE
IMPLIED WARRANTIES OF MERCHANTABILITY AND FITNESS FOR A PARTICULAR PURPOSE
ARE DISCLAIMED. IN NO EVENT SHALL THE COPYRIGHT HOLDER OR CONTRIBUTORS BE
LIABLE FOR ANY DIRECT, INDIRECT, INCIDENTAL, SPECIAL, EXEMPLARY, OR
CONSEQUENTIAL DAMAGES (INCLUDING, BUT NOT LIMITED TO, PROCUREMENT OF
SUBSTITUTE GOODS OR SERVICES; LOSS OF USE, DATA, OR PROFITS; OR BUSINESS
INTERRUPTION) HOWEVER CAUSED AND ON ANY THEORY OF LIABILITY, WHETHER IN
CONTRACT, STRICT LIABILITY, OR TORT (INCLUDING NEGLIGENCE OR OTHERWISE)
ARISING IN ANY WAY OUT OF THE USE OF THIS SOFTWARE, EVEN IF ADVISED OF THE
POSSIBILITY OF SUCH DAMAGE.
```

## Python-Bibliotheken

Diese Pakete liegen nicht im Repository, sie werden über `requirements.txt` und `requirements-dev.txt` installiert und stehen unter ihren eigenen Lizenzen:

| Paket | Zweck | Lizenz |
|---|---|---|
| streamlit | Oberfläche | Apache 2.0 |
| sentence-transformers | Embedding-Modell laden und anwenden | Apache 2.0 |
| numpy | Rechnen mit Vektoren | BSD 3-Clause |
| snowballstemmer | Wortstämme | BSD 3-Clause |
| pytest | Tests (nur Entwicklung) | MIT |
| bm25s | Vergleich in den Tests (nur Entwicklung) | MIT |

sentence-transformers installiert außerdem unter anderem PyTorch (BSD-Lizenz) und transformers (Apache 2.0).
