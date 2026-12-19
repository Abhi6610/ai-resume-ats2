import unittest

from backend.services.jd_matcher import analyze_skills_gap, calculate_text_similarity
from backend.utils.matching import lexical_similarity


class LightweightMatchingTests(unittest.TestCase):
    def test_lexical_similarity_is_bounded_and_rewards_shared_terms(self):
        similarity = lexical_similarity(
            "Built Python APIs with FastAPI",
            "Python and FastAPI backend development",
        )

        self.assertGreater(similarity, 0)
        self.assertLessEqual(similarity, 1)

    def test_lexical_similarity_handles_empty_or_unrelated_text(self):
        self.assertEqual(lexical_similarity("", "Python developer"), 0)
        self.assertEqual(lexical_similarity("Python developer", "Graphic designer"), 0)

    def test_jd_similarity_uses_lightweight_lexical_matching(self):
        self.assertAlmostEqual(
            calculate_text_similarity("Python FastAPI", "Python FastAPI"),
            1,
        )

    def test_skills_gap_uses_extracted_job_keywords(self):
        self.assertEqual(
            analyze_skills_gap(["Python", "FastAPI"], ["Python", "FastAPI", "React"]),
            ["React"],
        )


if __name__ == "__main__":
    unittest.main()
