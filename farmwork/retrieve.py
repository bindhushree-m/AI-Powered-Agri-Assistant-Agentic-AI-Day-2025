"""Finds the crop problem that best matches what a farmer says.

Character n-grams are used instead of whole words, because Kannada joins
suffixes to words and speech recognition often misspells them.
"""
import json
import math
import re
from collections import Counter
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data" / "knowledge.json"

CROPS = {
    "rice": ["rice", "paddy", "ಭತ್ತ", "ಅಕ್ಕಿ"],
    "tomato": ["tomato", "ಟೊಮೆಟೊ", "ಟೊಮ್ಯಾಟೊ", "ಟೊಮೇಟೊ"],
    "banana": ["banana", "plantain", "ಬಾಳೆ"],
}
# Crops farmers may well ask about that have no entries of their own yet.
OTHER_CROPS = ["ragi", "maize", "cotton", "coffee", "coconut", "sugarcane", "potato",
               "chilli", "mango", "ರಾಗಿ", "ಜೋಳ", "ಹತ್ತಿ", "ಕಾಫಿ", "ತೆಂಗು", "ಕಬ್ಬು",
               "ಆಲೂಗಡ್ಡೆ", "ಮೆಣಸಿನ", "ಮಾವು"]


def is_kannada(text):
    return bool(re.search(r"[\u0C80-\u0CFF]", text))


def names_crop(text, word):
    # English needs whole words ("price" contains "rice"). Kannada adds suffixes.
    return bool(re.search(rf"\b{word}(e?s)?\b", text)) if word.isascii() else word in text


def find_crop(text):
    """The crop named in the text, "other" for one we do not cover, or None."""
    low = text.lower()
    for crop, words in CROPS.items():
        if any(names_crop(low, w) for w in words):
            return crop
    return "other" if any(names_crop(low, w) for w in OTHER_CROPS) else None


def grams(text):
    text = " " + re.sub(r"[^\w\u0C80-\u0CFF]+", " ", text.lower()).strip() + " "
    return Counter(text[i:i + n] for n in (3, 4, 5) for i in range(len(text) - n + 1))


class Index:
    def __init__(self, path=DATA):
        self.entries = json.loads(Path(path).read_text(encoding="utf-8"))
        self.docs = [(e, lang, grams(e["name"][lang] + " " + e["symptoms"][lang]))
                     for e in self.entries for lang in ("en", "kn")]
        seen = Counter(g for _, _, d in self.docs for g in d)
        self.idf = {g: math.log((1 + len(self.docs)) / (1 + c)) + 1 for g, c in seen.items()}
        self.docs = [(e, lang, self._vector(d)) for e, lang, d in self.docs]

    def _vector(self, counts):
        v = {g: (1 + math.log(c)) * self.idf[g] for g, c in counts.items() if g in self.idf}
        size = math.sqrt(sum(x * x for x in v.values())) or 1
        return {g: x / size for g, x in v.items()}

    def search(self, text, k=3):
        """Up to k (score, entry) pairs, best first."""
        crop, lang = find_crop(text), "kn" if is_kannada(text) else "en"
        q = self._vector(grams(text))
        hits = []
        for entry, doc_lang, vec in self.docs:
            if doc_lang != lang:
                continue
            if entry["crop"] != "any" and crop and entry["crop"] != crop:
                continue
            hits.append((sum(w * vec.get(g, 0) for g, w in q.items()), entry))
        return sorted(hits, key=lambda h: -h[0])[:k]
