import unittest, os, sqlite3, tempfile
from unittest.mock import patch
from types import SimpleNamespace
from fastapi import Response, HTTPException
from backend.app import auth
from backend.app.database.projects import projects
from backend.app.models.project import Project


class AccessTests(unittest.TestCase):
    def setUp(self):
        env = patch.dict(
            os.environ,
            AUTH_MODE="firebase",
            FIREBASE_WEB_API_KEY="test-key",
            FIREBASE_PROJECT_ID="demo-test",
            ALLOWED_UIDS="",
        )
        env.start()
        self.addCleanup(env.stop)
        self.req = SimpleNamespace(cookies={}, client=SimpleNamespace(host="unit"))
        self.item = auth.Credentials(email="test@example.org", password="test only")

    @patch("backend.app.auth.exchange")
    def test_google_access(self, exchange):
        account = dict(localId="tester", email="test@example.org", emailVerified=True,
                       providerUserInfo=[dict(providerId="google.com")])
        exchange.return_value = {"users": [account]}
        item = auth.Credentials(idToken="sample")
        with patch.dict(os.environ, ALLOWED_UIDS="other"):
            with self.assertRaises(HTTPException) as blocked:
                auth.login("google", item, self.req, Response())
            self.assertEqual(blocked.exception.status_code, 403)
        with patch.dict(os.environ, ALLOWED_UIDS="tester"):
            response = Response()
            auth.login("google", item, self.req, response)
            self.assertIn("HttpOnly", response.headers["set-cookie"])
            exchange.assert_called_with("lookup", {"idToken": "sample"})
        account["emailVerified"] = False
        with self.assertRaises(HTTPException):
            auth.login("google", item, self.req, Response())

    def test_no_demo_bypass(self):
        with self.assertRaises(HTTPException):
            auth.login("demo", self.item, self.req, Response())
        with patch.dict(os.environ, FIREBASE_WEB_API_KEY=""):
            self.assertEqual(auth.mode(), "unconfigured")

    @patch(
        "backend.app.auth.exchange",
        return_value={"localId": "tester", "idToken": "test"},
    )
    def test_logout_and_allowlist(self, exchange):
        with patch.dict(os.environ, ALLOWED_UIDS="another"):
            with self.assertRaises(HTTPException):
                auth.login("login", self.item, self.req, Response())
        res = Response()
        user = auth.login("login", self.item, self.req, res)["user"]
        self.assertIn("HttpOnly", res.headers["set-cookie"])
        self.req.cookies["cf_session"] = (
            res.headers["set-cookie"].split(";")[0].split("=")[1]
        )
        self.assertEqual(auth.session(self.req)["user"], user)
        auth.login("logout", self.item, self.req, res)
        self.assertIsNone(auth.session(self.req))

    def test_legacy_isolation(self):
        with tempfile.TemporaryDirectory() as tmp, patch.dict(
            os.environ, DB=tmp + "/test.sqlite"
        ):
            with sqlite3.connect(os.environ["DB"]) as db:
                db.executescript(
                    "create table designs(id integer primary key,title,name,code,notes,created default current_timestamp);insert into designs(title) values('old');"
                )
            self.assertEqual(projects("alice"), [])
            projects("bob", Project(name="Full adder", title="B", code="sample"))
            self.assertEqual(projects("alice"), [])
            self.assertEqual(projects("bob")[0]["title"], "B")
            self.assertEqual(len(projects("local")), 1)
