# Deployment boundaries

Use Docker Desktop on Windows or Docker Engine with the Compose plugin on a private Linux machine. A static web host alone cannot run the simulation worker. The application binds 127.0.0.1:8081. A first build needs network access to Docker Hub and Debian package mirrors. Allow several GB of free disk and use Linux containers.

The studio runs a single Uvicorn process. Server-side sessions expire in 55 minutes and do not survive a restart. SQLite snapshots and benchmark results live in a named Docker volume. Back up the volume before switching hosts. The runner is non-root, read-only, attached to an internal network, has a temporary workspace and process limits, and receives no model or Firebase credentials. It runs one verification at a time.

For a private remote demo, install the bundle on a server you control and use an authenticated SSH tunnel from the presentation laptop.

    ssh -N -L 8081:127.0.0.1:8081 user@your-host

Use http://127.0.0.1:8081 on the laptop while the tunnel is open. Do not open the runner port. For a private HTTPS gateway terminate TLS at a trusted proxy, keep the backend on loopback, set SECURE_COOKIE=1 and AUTH_MODE=firebase, restrict ALLOWED_UIDS, and impose request size, network and billing limits. The login service processes passwords in transit. Never enable request-body logging. Treat imports and generated RTL as untrusted until reviewed.

This release targets trusted education and hackathon use. Public arbitrary-code hosting would require stronger per-job isolation, queues, independent security review, revocation policies, monitoring, shared session storage and abuse controls. Do not forward this local demo to the public internet. Real deployments and paid integrations require separate configuration.
