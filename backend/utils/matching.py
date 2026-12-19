from collections import Counter
import math
import re
from typing import Dict, List

from rapidfuzz import fuzz

_TOKEN_PATTERN = re.compile(r"[a-z0-9][a-z0-9+#./-]*", re.IGNORECASE)
_STOP_WORDS = frozenset({
    "a", "an", "and", "are", "as", "at", "be", "by", "for", "from",
    "has", "in", "is", "it", "of", "on", "or", "that", "the", "to",
    "was", "with",
})

SKILL_ALIASES: Dict[str, str] = {
    'reactjs':       'react',
    'react.js':      'react',
    'angularjs':     'angular',
    'vuejs':         'vue',
    'vue.js':        'vue',
    'nextjs':        'next.js',
    'nodejs':        'node.js',
    'node':          'node.js',
    'expressjs':     'express',
    'express.js':    'express',
    'springboot':    'spring boot',
    'golang':        'go',
    'ml':            'machine learning',
    'ai':            'artificial intelligence',
    'nlp':           'natural language processing',
    'cv':            'computer vision',
    'k8s':           'kubernetes',
    'sklearn':       'scikit-learn',
    'postgres':      'postgresql',
    'dotnet':        '.net',
    'tailwindcss':   'tailwind',
    'amazon web services': 'aws',
    'google cloud':  'gcp',
    'pyspark':       'spark',
    'huggingface':   'hugging face',
}


def lexical_similarity(left: str, right: str) -> float:
    """Return a lightweight bag-of-words cosine similarity in the range [0, 1]."""
    left_terms = Counter(
        token for token in _TOKEN_PATTERN.findall(left.lower())
        if token not in _STOP_WORDS
    )
    right_terms = Counter(
        token for token in _TOKEN_PATTERN.findall(right.lower())
        if token not in _STOP_WORDS
    )
    if not left_terms or not right_terms:
        return 0.0

    dot_product = sum(count * right_terms.get(term, 0) for term, count in left_terms.items())
    left_norm = math.sqrt(sum(count * count for count in left_terms.values()))
    right_norm = math.sqrt(sum(count * count for count in right_terms.values()))
    return min(1.0, dot_product / (left_norm * right_norm))


def normalize_skill(skill: str) -> str:
    cleaned = skill.strip().lower()
    return SKILL_ALIASES.get(cleaned, cleaned)


def fuzzy_match_keywords(
    resume_keywords: List[str],
    jd_keywords: List[str],
    threshold: int = 80,
) -> Dict[str, List[str]]:
    resume_normalized = {normalize_skill(kw): kw for kw in resume_keywords}
    jd_normalized     = {normalize_skill(kw): kw for kw in jd_keywords}

    matched_jd_originals = []
    missing_jd_originals = []

    for jd_canon, jd_original in jd_normalized.items():
        # 1. Exact canonical match
        if jd_canon in resume_normalized:
            matched_jd_originals.append(jd_original)
            continue

        # 2. Fuzzy match against all resume canonical names
        best_score = 0
        for resume_canon in resume_normalized:
            score = fuzz.token_sort_ratio(jd_canon, resume_canon)
            best_score = max(best_score, score)

        if best_score >= threshold:
            matched_jd_originals.append(jd_original)
        else:
            missing_jd_originals.append(jd_original)

    return {
        'matched': sorted(matched_jd_originals),
        'missing': missing_jd_originals,
    }
