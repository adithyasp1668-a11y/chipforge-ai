# Firebase email and password setup

![Login screen](Login.png)

1. Sign into the [Firebase console](https://console.firebase.google.com/). Select an existing project or create one. Register a Web app in Project settings → General → Your apps. Hosting is unnecessary.
2. Under Build → Authentication → Get started → Sign-in method, enable **Email/Password**. Leave passwordless email links off unless separately needed.
3. From the same Web app's configuration copy projectId and apiKey. The project ID is the short string, not the display name or project number. No service-account private key, Firestore rules or admin credentials are required.
4. In the folder containing docker-compose.yml, run the commands below once. If .env already exists, edit it directly.

```powershell
Copy-Item .env.example .env
notepad .env
```

Set the following with your actual values. Never use these placeholders literally.

```dotenv
AUTH_MODE=firebase
FIREBASE_PROJECT_ID=your-project-id
FIREBASE_WEB_API_KEY=your-web-api-key
ALLOWED_UIDS=
SECURE_COOKIE=0
```

5. Save the file. Run `docker compose up -d --build --wait` and open http://127.0.0.1:8081. Create an account with an eight-character or longer password that meets the Firebase policy. Confirm its UID in the Authentication users list. Save a project, sign out, then sign back in to confirm persistence. Use Forgot password to request a reset link. Delivery depends on the real Firebase project. Check authorized domains for the reset handler.
6. For a private demo with a paid AI key, create intended users in the Firebase console and set ALLOWED_UIDS to their exact comma-separated UIDs. Restart with docker compose up -d --wait. This disables registration in the app and rejects unlisted sign-ins. Leaving this empty allows self-registration and access to the configured AI budget. Configure quotas in the provider dashboards.

## How it works

FastAPI submits credentials over TLS to the [Firebase Authentication REST API](https://firebase.google.com/docs/reference/rest/auth) using accounts:signUp, accounts:signInWithPassword and accounts:sendOobCode. The API key selects the Firebase project. The matching project ID namespaces local records. The server relies on Firebase's direct HTTPS sign-in response, never a UID supplied by the browser. It discards provider tokens after creating a random server-side session. No email or password is written to the project database. The session cookie is HttpOnly, SameSite Strict and expires after 55 minutes. Sign out ends the session immediately. Password changes and Firebase-side revocation do not immediately revoke existing local sessions. Restart the studio to invalidate all of them.

Use SECURE_COOKIE=1 for HTTPS. Keep the default 0 for loopback HTTP. If sign-in fails, confirm that Email/Password is enabled, the API key permits Identity Toolkit requests from this backend and both settings are from one project. A browser-referrer-only key cannot authenticate a server-side REST exchange. Never disable TLS checks.

This app is single-process. The local demo has a shared identity. Firebase users have separate project lists. Legacy saved projects remain with the local identity. Benchmarks are shared deployment-wide. Session history is stored in the tab and should not be treated as secure storage on shared computers. Close the tab when done.
