from unittest import TestCase
from unittest.mock import patch
from app import app

class Rules(TestCase):
    def test_invalid(self):
        for value in (" ", "x"*61, None, 3):
            self.assertEqual(app.test_client().post("/tickets", json={"topic":value}).status_code,400)

    @patch("app.requests.request")
    def test_trim(self, send):
        send.return_value.status_code = 201
        send.return_value.json.return_value = {"id":1}
        app.test_client().post("/tickets", json={"topic":" Lab "})
        self.assertEqual(send.call_args.kwargs["json"], {"topic":"Lab"})
