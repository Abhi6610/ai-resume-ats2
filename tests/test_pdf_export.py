import unittest

from backend.services.pdf_export import generate_combined_pdf


class PDFExportTests(unittest.TestCase):
    def test_generates_pdf_without_native_libraries(self):
        pdf = generate_combined_pdf({
            "summary": "<html><body><h1>Summary</h1><p>ATS score: 80</p></body></html>",
            "skill_report": "<html><body><p>Python</p></body></html>",
        })

        self.assertTrue(pdf.startswith(b"%PDF-"))
        self.assertGreater(len(pdf), 100)

    def test_css_is_not_included_in_pdf_text(self):
        from backend.services.pdf_export import _html_to_text

        text = _html_to_text(
            "<html><head><style>body { color: red; }</style></head>"
            "<body><h1>ATS Resume Report</h1><p>Score: 80</p></body></html>"
        )

        self.assertIn("ATS Resume Report", text)
        self.assertIn("Score: 80", text)
        self.assertNotIn("body {", text)
        self.assertNotIn("color: red", text)


if __name__ == "__main__":
    unittest.main()
