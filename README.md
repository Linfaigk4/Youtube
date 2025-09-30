# Projet : Analyse avec IA - YouTube Video Analyzer

# Examinateur : ------------------- Dr JIOMEKONG --------------------------

## Auteur

- **Nom :**       Essengue Biloa
- **Prénom :**    Victorien Michel
- **Matricule :** 23u2628
- **Niveau :**    INF-L2

## Description

Ce projet consiste à réaliser un **analyseur de vidéos YouTube à partir de mots-clés**, utilisant l’API YouTube pour récupérer les vidéos et leurs métadonnées, ainsi que les commentaires, puis à analyser la pertinence et la popularité de ces vidéos via un **analyseur heuristique local** ou via **Gemini Pro 2.5 (Google AI Studio)**.

Le programme attribue un score global à chaque vidéo basé sur :

- Le nombre de vues
- Les commentaires analysés
- La pertinence par rapport au mot-clé recherché

Les résultats sont ensuite triés pour afficher les vidéos les plus pertinentes.

## Fonctionnalités

- Recherche de vidéos YouTube par mot-clé
- Récupération des statistiques : vues, likes, commentaires
- Analyse des commentaires pour mesurer la pertinence et la popularité
- Score global combinant statistiques et analyse de contenu
- Tri et affichage des résultats

### Version CLI (Command Line Interface)

- Entrée du mot-clé et choix d’utiliser ou non Gemini
- Affichage des résultats directement dans le terminal

### Version GUI (Graphical User Interface) – Amélioration

- Interface conviviale avec **PyQt5**
- Saisie du mot-clé dans un champ dédié
- Option pour activer Gemini via une case à cocher
- Affichage des résultats dans une zone de texte scrollable
- Meilleure expérience utilisateur et interaction simplifiée

## Installation

1. Cloner le projet :

```bash
git clone <URL_DU_PROJET>
cd <nom_du_dossier>
```

2. Créer un environnement virtuel (optionnel mais recommandé) :

```bash
python -m venv venv
source venv/bin/activate  # Linux / Mac
venv\Scripts\activate     # Windows
```

3. Installer les dépendances :

```bash
pip install -r requirements.txt
```

4. Créer un fichier `.env` à la racine du projet avec vos clés API :

```env
YOUTUBE_API_KEY=<VOTRE_CLE_API_YOUTUBE>
GEMINI_API_KEY=<VOTRE_CLE_API_GEMINI>
```

## Utilisation

### CLI

```bash
python youtube_analyzer.py
```

- Entrer le mot-clé
- Choisir si l’on veut utiliser Gemini (o/N)

### GUI

```bash
python youtube_gui.py
```

- Saisir le mot-clé
- Cocher la case "Utiliser Gemini" si nécessaire
- Cliquer sur **Lancer l'analyse** pour obtenir les résultats

## Technologies utilisées

- Python 3.x
- PyQt5 (pour l’interface graphique)
- Google API Client (`google-api-python-client`)
- Requests (pour les appels HTTP à Gemini)
- dotenv (gestion des variables d’environnement)

## Remarques

- La version GUI est une **amélioration de l’outil CLI** initial pour rendre le projet plus interactif et accessible.
- Assurez-vous d’avoir des clés API valides pour YouTube et Gemini afin que le programme fonctionne correctement.

## ----------------------------------------------- GUGLE_LE_GEEK / Z5 -----------------------------------------------
# youtube-analyzer
# youtube-analyzer
# youtube-analyzer
