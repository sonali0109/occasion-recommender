"""Hybrid occasion recommender: TF-IDF similarity + curated keyword rules (+ optional embeddings)."""
from __future__ import annotations
import os
import re

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

from .occasions import OCCASIONS, normalise, resolve

W_TFIDF, W_RULE, W_EMB = 0.45, 0.55, 0.30
MIN_SCORE = 0.12  # below this a product is "not relevant" -> empty state


class Recommender:
    def __init__(self, products: list[dict]):
        self.products = products
        self.docs = [f"{p['title']} {p['title']} {p['category']} {p['description']}" for p in products]
        # word + char n-grams: tolerant to plurals and typos (necklace / nacklace)
        self.tfidf = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True)
        self.matrix = self.tfidf.fit_transform(self.docs)
        self.emb = self._load_embeddings()

    def _load_embeddings(self):
        """Optional semantic layer; enabled with USE_EMBEDDINGS=1 and sentence-transformers installed."""
        if os.getenv("USE_EMBEDDINGS") != "1":
            return None
        try:
            from sentence_transformers import SentenceTransformer
            self.model = SentenceTransformer("all-MiniLM-L6-v2")
            return self.model.encode(self.docs, normalize_embeddings=True)
        except Exception as e:  # model download blocked / package missing
            print("Embeddings disabled:", e)
            return None

    def _rule_score(self, p: dict, terms: list[str]) -> float:
        """Share of occasion terms found in the product text; title hits count double."""
        title, rest = p["title"].lower(), f"{p['category']} {p['description']}".lower()
        score = 0.0
        for t in terms:
            if re.search(rf"\b{re.escape(t)}", title):
                score += 2
            elif re.search(rf"\b{re.escape(t)}", rest):
                score += 1
        return min(score / 4.0, 1.0)  # saturate so many hits don't dominate

    def recommend(self, occasion: str, limit: int = 12) -> dict:
        matched, terms = resolve(occasion)
        raw = normalise(occasion)
        # Unknown occasion: fall back to the user's own words
        query_terms = terms or [w for w in raw.split() if len(w) > 2]
        if not query_terms:
            return {"occasion": occasion, "matched_occasion": None, "results": []}

        qvec = self.tfidf.transform([" ".join(query_terms)])
        sim = cosine_similarity(qvec, self.matrix).ravel()
        sim = sim / (sim.max() or 1.0)
        rule = np.array([self._rule_score(p, query_terms) for p in self.products])
        score = W_TFIDF * sim + W_RULE * rule
        # A product named after a specific occasion ("Diwali Hampers") should rank high for that
        # occasion and low for another one ("Christmas Hampers" for Diwali).
        if matched:
            for i, p in enumerate(self.products):
                named = [o for o in OCCASIONS if re.search(rf"\b{re.escape(o.split()[0])}", p["title"].lower())]
                if matched in named:
                    score[i] += 0.25
                elif named:
                    score[i] *= 0.4
        if self.emb is not None:
            e = self.emb @ self.model.encode([f"gift for {occasion}"], normalize_embeddings=True)[0]
            score = score + W_EMB * np.clip(e, 0, 1)

        order = np.argsort(-score)
        results, seen = [], set()
        for i in order:
            # drop weak matches, and near-duplicate listings (same title + vendor)
            key = (self.products[i]["title"].lower(), self.products[i]["vendor"])
            if score[i] < MIN_SCORE or key in seen or rule[i] == 0 and self.emb is None:
                continue
            seen.add(key)
            p = dict(self.products[i])
            p["score"] = round(float(score[i]), 3)
            p["description"] = (p["description"][:160] + "…") if len(p["description"]) > 160 else p["description"]
            results.append(p)
            if len(results) >= limit:
                break
        return {"occasion": occasion, "matched_occasion": matched, "results": results}
