import io
import unittest
import zipfile

from docx import Document

from backend.services.resume_parser import FileValidationError, parse_resume_file, validate_file


def make_docx_bytes():
    buffer = io.BytesIO()
    document = Document()
    document.add_paragraph("Resume parser test content")
    document.save(buffer)
    return buffer.getvalue()


class ResumeParserValidationTests(unittest.TestCase):
    def test_detects_pdf_without_native_file_magic(self):
        is_valid, error, file_type = validate_file(b"%PDF-1.7\n", "resume.pdf")

        self.assertTrue(is_valid, error)
        self.assertEqual(file_type, "pdf")

    def test_detects_docx_by_container_contents(self):
        is_valid, error, file_type = validate_file(make_docx_bytes(), "resume.docx")

        self.assertTrue(is_valid, error)
        self.assertEqual(file_type, "docx")

    def test_extracts_docx_without_native_file_magic(self):
        text, metadata = parse_resume_file(make_docx_bytes(), "resume.docx")

        self.assertIn("Resume parser test content", text)
        self.assertEqual(metadata["file_type"], "docx")

    def test_rejects_non_word_zip_files(self):
        buffer = io.BytesIO()
        with zipfile.ZipFile(buffer, "w") as archive:
            archive.writestr("notes.txt", "not a resume")

        is_valid, error, file_type = validate_file(buffer.getvalue(), "resume.docx")

        self.assertFalse(is_valid)
        self.assertIsNone(file_type)
        self.assertIn("Unsupported", error)

    def test_empty_file_returns_validation_error(self):
        is_valid, error, file_type = validate_file(b"", "resume.pdf")

        self.assertFalse(is_valid)
        self.assertIsNone(file_type)
        self.assertIn("empty", error)
        with self.assertRaises(FileValidationError):
            parse_resume_file(b"", "resume.pdf")


if __name__ == "__main__":
    unittest.main()
