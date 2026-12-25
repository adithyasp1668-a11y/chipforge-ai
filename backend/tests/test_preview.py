import os
import unittest
from unittest.mock import patch
from fastapi.testclient import TestClient
from backend.app.main import app
from backend.app import auth


@patch.dict(os.environ, AUTH_MODE="firebase", FIREBASE_WEB_API_KEY="test",
            FIREBASE_PROJECT_ID="demo", ALLOWED_UIDS="owner", PUBLIC_PREVIEW="1")
class PreviewTest(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app, headers={"X-ChipForge": "local"})
        self.addCleanup(self.client.close)
        with auth.lock:
            auth.limits.clear()

    def login(self, uid):
        account = dict(localId=uid, email="person@example.org", emailVerified=True,
                       providerUserInfo=[dict(providerId="google.com")])
        with patch.object(auth, "exchange", return_value={"users": [account]}):
            return self.client.post("/auth/google", json={"idToken": "sample"}).json()["user"]

    @patch("backend.app.routes.api.verify")
    def test_preview_tools(self, verify):
        self.assertTrue(self.login("guest")["preview"])
        for route in ("agnes", "assistant", "extract"):
            self.assertEqual(self.client.post("/api/" + route, json={}).status_code, 403)
        name = "4-bit counter"
        circuit = self.client.get("/api/catalog").json()["circuits"][name]
        def run(code):
            return self.client.post("/api/verify", json=dict(name=name, code=code))
        self.assertEqual(run("custom").status_code, 403)
        verify.assert_not_called()
        verify.return_value = {"rows": []}
        for key in ("code", "faulty"):
            self.assertEqual(run(circuit[key]).status_code, 200)
        self.assertFalse(self.login("owner")["preview"])
        self.assertEqual(run("custom").status_code, 200)

    @patch.dict(os.environ, ALLOWED_UIDS="")
    def test_empty_list(self):
        self.assertTrue(self.login("guest")["preview"])
        self.assertEqual(self.client.post("/auth/register", json={}).status_code, 403)
        for _ in range(6):
            self.assertEqual(self.client.post("/api/verify", json={}).status_code, 422)
        self.assertEqual(self.client.post("/api/verify", json={}).status_code, 429)
