"""
    Projet : Analyse avec IA - YouTube Video Analyzer

    Examinateur : ------------------- Dr JIOMEKONG --------------------------

    Auteur

    - **Nom :**       Essengue Biloa
    - **Prénom :**    Victorien Michel
    - **Matricule :** 23u2628
    - **Niveau :**    INF-L2
"""

import os
import math
import time
import logging
from dataclasses import dataclass, field
from typing import List, Optional, Tuple

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

# Charger les clés depuis .env si disponible
try:
    from dotenv import load_dotenv
    load_dotenv()
except Exception:
    pass

import requests  # pour l'appel à Gemini

# ---------- Configuration ----------
YOUTUBE_API_KEY = os.getenv("YOUTUBE_API_KEY", "")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")  # Clé API Google AI Studio
GEMINI_MODEL = "gemini-pro-2.5"  # Modèle à utiliser


# ---------- Data Class ----------
@dataclass
class VideoResult:
    video_id: str
    title: str
    channel: str
    url: str
    published_at: Optional[str] = None
    view_count: int = 0
    like_count: int = 0
    comment_count: int = 0
    search_rank: Optional[int] = None
    analyser_score: float = 0.0
    final_score: float = 0.0
    analyser_explanation: str = ""
    comments_sample: List[str] = field(default_factory=list)


# ---------- YouTube Client ----------
class YouTubeClient:
    def __init__(self, api_key: str):
        if not api_key:
            raise ValueError("❌ YOUTUBE_API_KEY manquant. Vérifie ton fichier .env")
        self.youtube = build("youtube", "v3", developerKey=api_key)

    def search_videos(self, query: str, max_results: int = 5) -> List[VideoResult]:
        """Recherche des vidéos YouTube par mot clé"""
        results = []
        try:
            req = self.youtube.search().list(
                q=query,
                part="snippet",
                type="video",
                maxResults=min(max_results, 50),
                order="relevance"
            )
            res = req.execute()
            for idx, item in enumerate(res.get("items", []), start=1):
                vid = item["id"]["videoId"]
                results.append(VideoResult(
                    video_id=vid,
                    title=item["snippet"]["title"],
                    channel=item["snippet"]["channelTitle"],
                    url=f"https://www.youtube.com/watch?v={vid}",
                    published_at=item["snippet"].get("publishedAt"),
                    search_rank=idx
                ))
        except HttpError as e:
            logging.error("Erreur API YouTube (search) : %s", e)
        return results

    def get_video_details(self, video_ids: List[str]):
        """Récupère stats vidéos"""
        out = {}
        if not video_ids:
            return out
        try:
            req = self.youtube.videos().list(
                part="statistics,snippet",
                id=",".join(video_ids)
            )
            res = req.execute()
            for item in res.get("items", []):
                vid = item["id"]
                stats = item.get("statistics", {})
                out[vid] = {
                    "viewCount": int(stats.get("viewCount", 0)),
                    "likeCount": int(stats.get("likeCount", 0) or 0),
                    "commentCount": int(stats.get("commentCount", 0) or 0),
                    "publishedAt": item.get("snippet", {}).get("publishedAt"),
                }
        except HttpError as e:
            logging.error("Erreur API YouTube (details) : %s", e)
        return out

    def get_comments(self, video_id: str, max_comments: int = 100) -> List[str]:
        """Récupère les commentaires d’une vidéo"""
        comments = []
        try:
            page_token = None
            while True:
                req = self.youtube.commentThreads().list(
                    part="snippet",
                    videoId=video_id,
                    textFormat="plainText",
                    maxResults=100,
                    pageToken=page_token
                )
                res = req.execute()
                for item in res.get("items", []):
                    txt = item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
                    comments.append(txt)
                    if len(comments) >= max_comments:
                        break
                page_token = res.get("nextPageToken")
                if not page_token or len(comments) >= max_comments:
                    break
                time.sleep(0.1)
        except HttpError as e:
            logging.warning("Commentaires non récupérés (%s) : %s", video_id, e)
        return comments


# ---------- Analyzers ----------
class AnalyzerInterface:
    def analyze(self, comments: List[str], query: str) -> Tuple[float, str]:
        raise NotImplementedError


class LocalHeuristicAnalyzer(AnalyzerInterface):
    POS = {"super", "merci", "clair", "utile", "excellent", "top"}
    NEG = {"nul", "mauvais", "inutile", "décevant"}

    def analyze(self, comments: List[str], query: str):
        if not comments:
            return 0.0, "Pas de commentaires disponibles."
        total = len(comments)
        pos, neg, contains = 0, 0, 0
        q = query.lower()
        for c in comments:
            lc = c.lower()
            if q in lc:
                contains += 1
            if any(w in lc for w in self.POS):
                pos += 1
            if any(w in lc for w in self.NEG):
                neg += 1
        score = 0.6 * (contains / total) + 0.4 * ((pos - neg) / max(1, total) + 1) / 2
        score = max(0, min(1, score))
        return score, f"{total} commentaires analysés. Positifs: {pos}, négatifs: {neg}."


class GeminiAnalyzer(AnalyzerInterface):
    """Analyse avec Gemini Pro 2.5 (Google AI Studio)."""
    def __init__(self, api_key: str, model: str = GEMINI_MODEL):
        if not api_key:
            raise ValueError("❌ GEMINI_API_KEY manquant.")
        self.api_key = api_key
        self.model = model

    def analyze(self, comments: List[str], query: str):
        prompt = (
            f"Évalue si cette vidéo est pertinente pour la recherche '{query}'. "
            "Analyse les commentaires suivants et renvoie :\n"
            "1) SCORE entre 0.0 et 1.0\n2) Brève justification\n\n"
            + "\n".join(comments[:50])
        )

        endpoint = f"https://generativelanguage.googleapis.com/v1beta/models/{self.model}:generateText"
        headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
        payload = {"prompt": {"text": prompt}, "maxOutputTokens": 200}

        try:
            r = requests.post(endpoint, headers=headers, json=payload, timeout=15)
            r.raise_for_status()
            data = r.json()
            text = data.get("candidates", [{}])[0].get("output", "")
            score = 0.0
            import re
            m = re.search(r"([0]\.[0-9]+|1\.0)", text)
            if m:
                score = float(m.group(1))
            return score, text.strip()
        except Exception as e:
            return 0.0, f"Erreur Gemini: {e}"


# ---------- Orchestration ----------
def run(query, topn=5, use_gemini=False):
    """Lance la recherche et l'analyse"""
    print(f"🔎 Analyse de '{query}'")
    print(f"Top N = {topn}")
    print(f"Utilisation de Gemini = {use_gemini}")

    yt = YouTubeClient(YOUTUBE_API_KEY)
    videos = yt.search_videos(query, max_results=topn)
    details = yt.get_video_details([v.video_id for v in videos])

    for v in videos:
        d = details.get(v.video_id, {})
        v.view_count = d.get("viewCount", 0)
        v.comment_count = d.get("commentCount", 0)
        v.comments_sample = yt.get_comments(v.video_id, 80)

        analyzer = GeminiAnalyzer(GEMINI_API_KEY) if use_gemini and GEMINI_API_KEY else LocalHeuristicAnalyzer()
        score, exp = analyzer.analyze(v.comments_sample, query)
        v.analyser_score = score
        v.final_score = 0.6 * (math.log1p(v.view_count)) + 0.4 * score
        v.analyser_explanation = exp

    videos.sort(key=lambda x: x.final_score, reverse=True)

    for i, v in enumerate(videos, start=1):
        print(f"{i}. {v.title} ({v.channel})")
        print(f"   URL: {v.url}")
        print(f"   Views: {v.view_count}, Comments: {v.comment_count}")
        print(f"   Score: {v.final_score:.2f} — {v.analyser_explanation}\n")


if __name__ == "__main__":
    q = input("Mot clé à rechercher : ")
    use_g = input("Utiliser Gemini ? (o/N) : ").strip().lower().startswith("o")
    run(q, topn=5, use_gemini=use_g)
