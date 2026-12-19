from typing import Any, Dict, Optional

import streamlit as st


def display_jd_comparison(jd_comparison: Optional[Dict[str, Any]]) -> None:
    if not jd_comparison:
        return  # caller decides whether to render the section at all

    st.markdown("### 🎯 Job Description Match")

    match_pct = float(jd_comparison.get("match_percentage", 0))
    text_similarity = float(jd_comparison.get("semantic_similarity", 0))
    matched = jd_comparison.get("matched_keywords", []) or []
    missing = jd_comparison.get("missing_keywords", []) or []
    gap = jd_comparison.get("skills_gap", []) or []

    top_l, top_r = st.columns(2)
    with top_l:
        st.metric("Match Percentage", f"{match_pct:.0f}%")
        st.progress(min(max(match_pct / 100.0, 0.0), 1.0))
        st.metric("Text Similarity", f"{text_similarity * 100:.0f}%")
        st.progress(min(max(text_similarity, 0.0), 1.0))
        st.caption("Based on shared terms, not semantic embeddings.")
    with top_r:
        st.markdown("**✅ Matched keywords**")
        st.markdown(", ".join(matched[:15]) if matched else "_None matched yet_")

    st.markdown("---")
    bot_l, bot_r = st.columns(2)
    with bot_l:
        st.markdown("**❌ Missing keywords**")
        if missing:
            for kw in missing[:10]:
                st.markdown(f"- {kw}")
        else:
            st.markdown("_All key terms are present!_")
    with bot_r:
        st.markdown("**📊 Skills gap**")
        if gap:
            for skill in gap[:10]:
                st.markdown(f"- {skill}")
        else:
            st.markdown("_No significant skills gap detected_")
