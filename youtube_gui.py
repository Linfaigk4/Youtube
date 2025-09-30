"""
    Projet : Analyse avec IA - YouTube Video Analyzer

    Examinateur : ------------------- Dr JIOMEKONG --------------------------

    Auteur

    - **Nom :**       Essengue Biloa
    - **Prénom :**    Victorien Michel
    - **Matricule :** 23u2628
    - **Niveau :**    INF-L2
"""

from PyQt5.QtWidgets import (
    QApplication, QWidget, QVBoxLayout, QLineEdit, QPushButton,
    QTextEdit, QLabel, QCheckBox
)
from youtube_analyzer import run   # on importe run
import sys
import io
import contextlib


class YouTubeAnalyzerGUI(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("YouTube Analyzer")
        self.setGeometry(100, 100, 800, 600)

        layout = QVBoxLayout()

        # Champ de saisie
        self.query_input = QLineEdit()
        self.query_input.setPlaceholderText("Entrez un mot clé YouTube…")
        layout.addWidget(QLabel("Recherche YouTube :"))
        layout.addWidget(self.query_input)

        # Case à cocher pour Gemini
        self.use_gemini = QCheckBox("Utiliser Gemini pour l'analyse IA")
        layout.addWidget(self.use_gemini)

        # Bouton de recherche
        self.search_button = QPushButton("Lancer l'analyse")
        self.search_button.clicked.connect(self.run_analysis)
        layout.addWidget(self.search_button)

        # Zone d'affichage des résultats
        self.output_area = QTextEdit()
        self.output_area.setReadOnly(True)
        layout.addWidget(QLabel("Résultats :"))
        layout.addWidget(self.output_area)

        self.setLayout(layout)

    def run_analysis(self):
        query = self.query_input.text()
        use_gemini = self.use_gemini.isChecked()

        if not query.strip():
            self.output_area.setText("❌ Veuillez entrer un mot clé.")
            return

        # Capture de la sortie du script
        buffer = io.StringIO()
        with contextlib.redirect_stdout(buffer):
            run(query, topn=5, use_gemini=use_gemini)

        self.output_area.setText(buffer.getvalue())


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = YouTubeAnalyzerGUI()
    window.show()
    sys.exit(app.exec_())
