import unittest
from unittest.mock import patch
from app import app

class Web(unittest.TestCase):
    @patch("app.requests.get")
    def test_escape(self, get):
        get.return_value.json.return_value = [{"id": 5, "topic": "<test>"}]
        self.assertIn(b"&lt;test&gt;", app.test_client().get("/").data)

    @patch("app.requests.post")
    def test_redirect(self, post):
        post.return_value.status_code = 201
        self.assertEqual(app.test_client().post("/", data={"topic":"Lab"}).status_code, 303)
