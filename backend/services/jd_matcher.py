from typing import List, Dict

from backend.utils.matching import fuzzy_match_keywords, lexical_similarity, normalize_skill
from rapidfuzz import fuzz


def calculate_text_similarity(resume_text: str, jd_text: str) -> float:
    return lexical_similarity(resume_text[:5000], jd_text[:5000])


def identify_matched_keywords(
    resume_keywords: List[str], jd_keywords: List[str]
) -> List[str]:
    result = fuzzy_match_keywords(resume_keywords, jd_keywords, threshold=80)
    return result['matched']


def identify_missing_keywords(
    resume_keywords: List[str], jd_keywords: List[str], top_n: int = 15
) -> List[str]:

    result = fuzzy_match_keywords(resume_keywords, jd_keywords, threshold=80)
    return result['missing'][:top_n]


def analyze_skills_gap(
    resume_skills: List[str], jd_keywords: List[str]
) -> List[str]:
    resume_normalized = {normalize_skill(s) for s in resume_skills}

    gap = []
    for jd_skill in set(jd_keywords):
        jd_norm = normalize_skill(jd_skill)

        # Check canonical match first
        if jd_norm in resume_normalized:
            continue

        # Then try fuzzy match against all resume skills
        best_score = max(
            (fuzz.token_sort_ratio(jd_norm, rs) for rs in resume_normalized),
            default=0,
        )
        if best_score < 75:
            gap.append(jd_skill)

    return sorted(gap)[:20]


def calculate_match_percentage(
    resume_keywords: List[str],
    jd_keywords: List[str],
    text_similarity: float,
) -> float:
    if not jd_keywords:
        return 0.0
    matched = identify_matched_keywords(resume_keywords, jd_keywords)
    keyword_overlap = len(matched) / len(jd_keywords)
    match_pct = (keyword_overlap * 0.6 + text_similarity * 0.4) * 100
    return max(0.0, min(100.0, match_pct))


def compare_resume_with_jd(
    resume_text: str,
    resume_keywords: List[str],
    resume_skills: List[str],
    jd_text: str,
    jd_keywords: List[str],
) -> Dict:
    text_similarity = calculate_text_similarity(resume_text, jd_text)
    matched_keywords    = identify_matched_keywords(resume_keywords, jd_keywords)
    missing_keywords    = identify_missing_keywords(resume_keywords, jd_keywords)
    skills_gap          = analyze_skills_gap(resume_skills, jd_keywords)
    match_percentage    = calculate_match_percentage(
        resume_keywords, jd_keywords, text_similarity
    )

    return {
        'match_percentage':    match_percentage,
        'semantic_similarity': text_similarity,
        'matched_keywords':    matched_keywords,
        'missing_keywords':    missing_keywords,
        'skills_gap':          skills_gap,
    }
