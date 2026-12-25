"""Firebase Identity Toolkit REST exchange followed by a short local session."""

import hashlib, json, os, secrets, time, urllib.request, urllib.error, urllib.parse
from collections import defaultdict, deque
from threading import Lock
from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

auth = APIRouter(prefix="/auth")
sessions = {}
limits = defaultdict(deque)
lock = Lock()
ttl = 3300


def mode():
    selected = os.getenv("AUTH_MODE", "firebase").strip().lower()
    if selected == "demo" and not os.getenv("FIREBASE_WEB_API_KEY"):
        return "demo"
    if (
        selected in ("firebase", "demo")
        and os.getenv("FIREBASE_WEB_API_KEY")
        and os.getenv("FIREBASE_PROJECT_ID")
    ):
        return "firebase"
    return "unconfigured"


def throttle(subject, count, window=60):
    now = time.monotonic()
    with lock:
        hits = limits[subject]
        while hits and hits[0] < now - window:
            hits.popleft()
        if len(hits) >= count:
            raise HTTPException(429, "Too many requests. Please wait a minute.")
        hits.append(now)


def session(req):
    token = req.cookies.get("cf_session", "")
    with lock:
        entry = sessions.get(token)
        if entry and entry["until"] > time.monotonic() and entry["mode"] == mode():
            return entry
        sessions.pop(token, None)
    return None


def exchange(action, payload):
    key = urllib.parse.quote(os.environ["FIREBASE_WEB_API_KEY"], safe="")
    endpoint = (
        "https://identitytoolkit.googleapis.com/v1/accounts:" + action + "?key=" + key
    )
    req = urllib.request.Request(
        endpoint, json.dumps(payload).encode(), {"Content-Type": "application/json"}
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as response:
            return json.load(response)
    except urllib.error.HTTPError as exc:
        try:
            reason = json.load(exc)["error"]["message"].split(" :")[0]
        except Exception:
            reason = ""
        if reason == "EMAIL_NOT_FOUND" and action == "sendOobCode":
            return {}
        messages = {
            "OPERATION_NOT_ALLOWED": "Enable Email/Password in Firebase Authentication.",
            "API_KEY_INVALID": "Check the Firebase Web API key.",
            "CONFIGURATION_NOT_FOUND": "Initialize Firebase Authentication for this project.",
            "WEAK_PASSWORD": "Choose a stronger password.",
            "TOO_MANY_ATTEMPTS_TRY_LATER": "Please retry later.",
        }
        raise HTTPException(
            400,
            messages.get(
                reason,
                "Firebase could not complete this request. Check the account and sign-in details.",
            ),
        ) from None
    except (OSError, ValueError):
        raise HTTPException(
            503, "Firebase is unavailable. Check the connection and try again."
        ) from None


class Credentials(BaseModel):
    idToken: str = Field(default="", max_length=8192)
    email: str = Field(default="", max_length=254)
    password: str = Field(default="", max_length=512)


def public_preview():
    return os.getenv("PUBLIC_PREVIEW") == "1" and mode() == "firebase"


@auth.get("/session")
def state(req: Request):
    entry = session(req)
    return dict(
        mode=mode(),
        google=dict(apiKey=os.environ["FIREBASE_WEB_API_KEY"],
                    projectId=os.environ["FIREBASE_PROJECT_ID"],
                    authDomain=os.environ["FIREBASE_PROJECT_ID"] + ".firebaseapp.com")
        if mode() == "firebase" else None,
        user=entry["user"] if entry else None,
        preview=public_preview(),
        signup=not public_preview() and not bool(os.getenv("ALLOWED_UIDS", "").strip()),
    )


@auth.post("/{action}")
def login(action: str, item: Credentials, req: Request, res: Response):
    old = req.cookies.get("cf_session", "")
    if action == "logout":
        with lock:
            sessions.pop(old, None)
        res.delete_cookie("cf_session")
        return {"ok": True}
    throttle(("auth", req.client.host), 20)
    current = mode()
    if current == "demo" and action == "demo":
        user = {"id": "local", "email": "Local demo"}
    elif current == "firebase" and action in ("login", "register", "reset", "google"):
        allowed = set(
            x.strip() for x in os.getenv("ALLOWED_UIDS", "").split(",") if x.strip()
        )
        if (allowed or public_preview()) and action == "register":
            raise HTTPException(403, "Registration disabled.")
        email = item.email.strip()
        if action == "google":
            if not item.idToken:
                raise HTTPException(401, "Missing Firebase token.")
            accounts = exchange("lookup", {"idToken": item.idToken}).get("users", [])
            account = accounts[0] if accounts else {}
            providers = account.get("providerUserInfo", [])
            if (account.get("disabled") or not account.get("emailVerified")
                    or not any(p.get("providerId") == "google.com" for p in providers)):
                raise HTTPException(401, "Sign in with a verified Google account.")
            data = dict(account, idToken=item.idToken)
        else:
            if "@" not in email:
                raise HTTPException(400, "Enter a valid email.")
            if action == "reset":
                exchange("sendOobCode", dict(requestType="PASSWORD_RESET", email=email))
                return {"ok": True}
            if not item.password or (action == "register" and len(item.password) < 8):
                raise HTTPException(
                    400, "Choose at least eight characters for a new password."
                )
            data = exchange(
                "signUp" if action == "register" else "signInWithPassword",
                dict(email=email, password=item.password, returnSecureToken=True),
            )
        uid = data.get("localId")
        if not uid or not data.get("idToken"):
            raise HTTPException(401, "Firebase sign-in failed.")
        limited = public_preview() and uid not in allowed
        if uid not in allowed and (allowed or public_preview()) and not (
            limited and action == "google"
        ):
            raise HTTPException(403, "Ask the project owner for access.")
        identity = os.environ["FIREBASE_PROJECT_ID"] + "/" + uid
        user = {
            "id": hashlib.sha256(identity.encode()).hexdigest(),
            "preview": limited,
            "email": data.get("email", email),
        }
    else:
        raise HTTPException(403, "Authentication mode unavailable.")
    token = secrets.token_urlsafe(32)
    with lock:
        for k in [
            k for k, v in sessions.items() if v["until"] <= time.monotonic() or k == old
        ]:
            sessions.pop(k, None)
        sessions[token] = dict(user=user, until=time.monotonic() + ttl, mode=current)
    res.set_cookie(
        "cf_session",
        token,
        httponly=True,
        secure=os.getenv("SECURE_COOKIE") == "1",
        samesite="strict",
        max_age=ttl,
    )
    return dict(user=user)
