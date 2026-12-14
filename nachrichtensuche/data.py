"""Datensatz 10kGNAD einlesen"""
import csv


def read_articles(path):
    """Liest die CSV und gibt eine liste zurück. Je Zeile mit ressort und text"""
    with open(path, encoding="utf-8", newline="") as file:
        reader = csv.reader(file, delimiter=";")
        return list(reader)
