import { initializeApp, getApps } from "@firebase/app";
import { initializeAuth, inMemoryPersistence, browserPopupRedirectResolver,
  GoogleAuthProvider, signInWithPopup, signOut } from "@firebase/auth";

import { useState, useEffect } from "react";
import { ArrowRight, LockKeyhole, Eye, EyeOff } from "lucide-react";
import { setOwner } from "../store/history";
import "./login.css";

async function auth(action: string, data?: object) {
  const res = await fetch(
    "/auth/" + action,
    data
      ? {
          method: "POST",
          headers: {
            "Content-Type": "application/json",
            "X-ChipForge": "local",
          },
          body: JSON.stringify(data),
        }
      : {},
  );
  const body = await res.json();
  if (!res.ok)
    throw Error(body.detail || body.error || "Could not authenticate.");
  return body;
}
export function Access({ studio: Studio }: any) {
  const [session, set] = useState<any>(null),
    [error, fail] = useState(""),
    [pending, wait] = useState(false),
    [action, select] = useState("login"),
    [show, toggle] = useState(false),
    [msg, say] = useState("");
  function switchTo(a: string) {
    select(a);
    fail("");
    say("");
    toggle(false);
  }
  useEffect(() => {
    function reload() {
      auth("session")
        .then((s) => {
          setOwner(s.user?.id);
          set(s);
        })
        .catch(() => fail("Cannot reach the server. Reload to retry."));
    }
    reload();
    window.addEventListener("chip-expired", reload);
    window.addEventListener("focus", reload);
    return () => {
      window.removeEventListener("chip-expired", reload);
      window.removeEventListener("focus", reload);
    };
  }, []);
  async function googleLogin() {
    wait(true);
    fail("");
    say("");
    try {
      const app = getApps().find(a => a.name === "chipforge") ??
        initializeApp(session.google, "chipforge");
      const client = initializeAuth(app, {
        persistence: inMemoryPersistence,
        popupRedirectResolver: browserPopupRedirectResolver,
      });
      const result = await signInWithPopup(client, new GoogleAuthProvider());
      try {
        await submit("google", { idToken: await result.user.getIdToken() });
      } finally {
        await signOut(client);
      }
    } catch (e) {
      fail(e.code === "auth/unauthorized-domain"
        ? "Add this domain to Firebase Authentication authorized domains."
        : "Google sign-in did not finish. Check pop-ups and try again. " + (e.code || ""));
    } finally {
      wait(false);
    }
  }
  async function submit(a: string, values: object = {}) {
    wait(true);
    fail("");
    say("");
    try {
      const out = await auth(a, values);
      if (a === "reset") {
        switchTo("login");
        say(
          "If the email is registered, check your inbox for a password reset link.",
        );
        return;
      }
      setOwner(out.user?.id);
      set({ ...session, user: out.user });
      switchTo("login");
    } catch (e) {
      fail(e.message);
      if (a === "logout")
        alert("Sign-out failed. Check the connection and try again.");
    } finally {
      wait(false);
    }
  }
  if (session?.user)
    return (
      <Studio
        key={session.user.id}
        user={session.user}
        logout={() => submit("logout")}
      />
    );
  const demo = session?.mode === "demo",
    reset = action === "reset",
    register = action === "register";
  return (
    <div className="entry">
      <div className="visual">
        <div className="row">
          <img src="/chip.svg" width="42" />
          <strong>
            ChipForge <em>AI</em>
          </strong>
        </div>
        <div className="intro">
          <small>01 ─── RTL DESIGN STUDIO</small>
          <h1>
            From logic
            <br />
            to <em>proof.</em>
          </h1>
          <p>
            Write Verilog, trace the first mismatch and check your design
            against a reference.
          </p>
        </div>
        <svg
          viewBox="0 0 600 180"
          aria-label="Illustrative digital timing diagram"
        >
          {["clk", "enable", "q"].map((name, i) => (
            <g key={name} transform={"translate(0 " + (i * 55 + 14) + ")"}>
              <text y="19" fill="#a9bacd" fontFamily="monospace" fontSize="15">
                {name}
              </text>
              <path
                stroke={["#96a8ff", "#ff8563", "#5ce5bf"][i]}
                strokeWidth="3"
                fill="none"
                d={
                  [
                    "M80 30h34V0h34V30h34V0h34V30h34V0h34V30h34V0h34V30h34V0h34V30h34V0h34V30h34V0h34V30h34",
                    "M80 30H154V0H363V30H473V0H600",
                    "M80 30H182V0H250V30H318V0H522V30H600",
                  ][i]
                }
              />
            </g>
          ))}
        </svg>
        <small>CODE RED 2026 &nbsp; / &nbsp; TRACK 03</small>
      </div>
      <div className="formside">
        <div className="access">
          <div className="keyicon">
            <LockKeyhole />
          </div>
          <h1>
            {!session
              ? "Connecting…"
              : demo
                ? "Open the local studio"
                : session.mode !== "firebase"
                  ? "Finish Firebase setup"
                  : reset
                    ? "Reset password"
                    : register
                      ? "Create an account"
                      : "Sign in to ChipForge"}
          </h1>
          {demo ? (
            <>
              <p>
                This installation uses a shared local workspace. Anyone with
                access to this computer can open it. Configure Firebase for
                individual accounts.
              </p>
              <button
                className="accent"
                disabled={pending}
                onClick={() => submit("demo")}
              >
                Open local demo <ArrowRight />
              </button>
            </>
          ) : session?.mode === "firebase" ? (
            <>
              <p>
                {reset
                  ? "Enter your account email to request a reset link."
                  : register
                    ? "Save designs in your own workspace."
                    : session.preview ? "Use Google to try sample circuits. AI and custom verification require approval." : "Sign in to open your workspace."}
              </p>
              <form
                key={action}
                onSubmit={(e) => {
                  e.preventDefault();
                  submit(
                    action,
                    Object.fromEntries(new FormData(e.currentTarget)),
                  );
                }}
              >
                <label htmlFor="email">Email address</label>
                <input
                  id="email"
                  name="email"
                  type="email"
                  autoComplete="email"
                  required
                  maxLength={254}
                  placeholder="you@example.com"
                />
                {!reset && (
                  <>
                    <label htmlFor="pw">Password</label>
                    <div className="pass">
                      <input
                        id="pw"
                        autoComplete={
                          register ? "new-password" : "current-password"
                        }
                        type={show ? "text" : "password"}
                        name="password"
                        minLength={register ? 8 : 1}
                        maxLength={512}
                        required
                        placeholder={
                          register ? "At least 8 characters" : "Your password"
                        }
                      />
                      <button
                        type="button"
                        aria-label="Toggle password visibility"
                        onClick={() => toggle(!show)}
                      >
                        {show ? <EyeOff /> : <Eye />}
                      </button>
                    </div>
                  </>
                )}
                {!reset && !register && (
                  <button
                    type="button"
                    className="linkBtn"
                    disabled={pending}
                    onClick={() => switchTo("reset")}
                  >
                    Forgot password?
                  </button>
                )}
                <button className="accent" disabled={pending}>
                  {pending
                    ? "Working…"
                    : reset
                      ? "Send reset link"
                      : register
                        ? "Create account"
                        : "Sign in"}{" "}
                  <ArrowRight />
                </button>
                {action === "login" && session.google && (
                  <button type="button" disabled={pending} onClick={googleLogin}
                    style={{background:"white",color:"#253454",border:"1px solid #cbd5e1",padding:12,borderRadius:10,fontWeight:600}}>
                    Continue with Google
                  </button>
                )}
              </form>
              {(reset || register || session.signup) && (
                <button
                  className="linkBtn"
                  disabled={pending}
                  onClick={() =>
                    switchTo(reset || register ? "login" : "register")
                  }
                >
                  {reset || register ? "Back to sign in" : "Create an account"}
                </button>
              )}
            </>
          ) : (
            session && (
              <p>
                Set FIREBASE_PROJECT_ID and FIREBASE_WEB_API_KEY on the server.
                See docs/FIREBASE.md.
              </p>
            )
          )}
          {error && (
            <p className="bad" role="alert">
              {error}
            </p>
          )}
          {msg && <p role="status">{msg}</p>}
        </div>
      </div>
    </div>
  );
}
