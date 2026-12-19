import logging
from html.parser import HTMLParser
from io import BytesIO

from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer

logger = logging.getLogger("ats_resume_scorer")


class _HTMLTextExtractor(HTMLParser):
    def __init__(self):
        super().__init__()
        self.parts = []
        self._ignored_depth = 0

    def handle_starttag(self, tag, attrs):
        if tag in {"style", "script", "head"}:
            self._ignored_depth += 1

    def handle_endtag(self, tag):
        if tag in {"style", "script", "head"} and self._ignored_depth > 0:
            self._ignored_depth -= 1

    def handle_data(self, data):
        if self._ignored_depth:
            return
        text = data.strip()
        if text:
            self.parts.append(text)


def _html_to_text(html: str) -> str:
    parser = _HTMLTextExtractor()
    parser.feed(html)
    return "\n".join(parser.parts)


def generate_combined_pdf(html_docs: dict[str, str]) -> bytes:
    buffer = BytesIO()
    document = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36,
        title="ATS Resume Report",
    )
    styles = getSampleStyleSheet()
    story = [Paragraph("ATS Resume Report", styles["Title"]), Spacer(1, 12)]

    titles = {
        "summary": "Summary",
        "skill_report": "Skill Report",
        "jd_report": "Quick Actions",
        "recommendations": "JD Comparison and Recommendations",
    }

    for name, html in html_docs.items():
        story.append(Paragraph(titles.get(name, name.replace("_", " ").title()), styles["Heading2"]))
        story.append(Spacer(1, 6))
        for paragraph in _html_to_text(html).splitlines():
            if paragraph.strip():
                safe_text = (
                    paragraph.replace("&", "&amp;")
                    .replace("<", "&lt;")
                    .replace(">", "&gt;")
                )
                story.append(Paragraph(safe_text, styles["BodyText"]))
                story.append(Spacer(1, 4))

    document.build(story)
    return buffer.getvalue()
