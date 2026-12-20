from unittest import TestCase
from unittest.mock import patch
from app import app

class Storage(TestCase):
    @patch("app.connect")
    def test_read(self, connect):
        connect.return_value.__enter__.return_value.execute.return_value = [(2,"Lab")]
        self.assertEqual(app.test_client().get("/tickets").json,[{"id":2,"topic":"Lab"}])

    @patch("app.connect")
    def test_write(self, connect):
        execute = connect.return_value.__enter__.return_value.execute
        execute.return_value.fetchone.return_value = (3,)
        self.assertEqual(app.test_client().post("/tickets",json={"topic":"Book"}).json,{"id":3})
        self.assertEqual(execute.call_args.args[1], ("Book",))
