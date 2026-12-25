"""Find the FAQs that best match a question, using BM25 scoring.

BM25 gives rare words ("refund") more weight than common ones ("account"), so it
ranks better than counting words, and it needs no extra service or model.
"""

import math
import re
from collections import Counter
from dataclasses import dataclass

STOPWORDS = frozenset(
    "a an and are as at be but by can could do does for from have how i if in is it me my of on or our "
    "please so that the their there this to us was we what when where which who why will with would you your".split()
)
K1 = 1.5
B = 0.75
QUESTION_WEIGHT = 2  # words in the question matter more than words in the answer


@dataclass(frozen=True)
class Match:
    question: str
    answer: str
    score: float
    coverage: float  # share of the user's words found in this FAQ's question or answer


def _stem(word: str) -> str:
    for suffix in ("ing", "ies", "ed", "es", "s"):
        if word.endswith(suffix) and len(word) - len(suffix) >= 3:
            return word[: -len(suffix)] + ("y" if suffix == "ies" else "")
    return word


def tokenize(text: str) -> list[str]:
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [_stem(w) for w in words if w not in STOPWORDS]


def search(faqs, query: str, top_k: int = 4) -> list[Match]:
    terms = set(tokenize(query))
    faqs = list(faqs)
    if not terms or not faqs:
        return []

    docs = [Counter(tokenize(f.question) * QUESTION_WEIGHT + tokenize(f.answer)) for f in faqs]
    lengths = [sum(d.values()) for d in docs]
    average = sum(lengths) / len(lengths) or 1
    df = Counter(t for d in docs for t in terms & d.keys())

    matches = []
    for faq, doc, length in zip(faqs, docs, lengths):
        found = terms & doc.keys()
        if not found:
            continue
        score = sum(
            math.log(1 + (len(docs) - df[t] + 0.5) / (df[t] + 0.5))
            * doc[t] * (K1 + 1) / (doc[t] + K1 * (1 - B + B * length / average))
            for t in found
        )
        matches.append(Match(faq.question, faq.answer, score, len(found) / len(terms)))
    return sorted(matches, key=lambda m: m.score, reverse=True)[:top_k]
