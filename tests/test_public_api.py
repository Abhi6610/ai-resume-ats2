import unittest

from fastapi.testclient import TestClient

from backend.main import app


class PublicApiTests(unittest.TestCase):
    def test_analysis_endpoint_does_not_require_authentication(self):
        with TestClient(app) as client:
            response = client.post("/api/v1/analyze-resume")

        self.assertEqual(response.status_code, 422)

    def test_analysis_history_routes_are_removed(self):
        paths = app.openapi()["paths"]

        self.assertNotIn("/api/v1/history", paths)
        self.assertNotIn("/api/v1/history/{analysis_id}", paths)


if __name__ == "__main__":
    unittest.main()
