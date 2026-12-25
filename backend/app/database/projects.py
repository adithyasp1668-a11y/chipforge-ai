import os, sqlite3


def projects(owner, item=None):
    if "DATABASE_URL" in os.environ:
        return cloud_projects(os.environ["DATABASE_URL"], owner, item)
    with sqlite3.connect(os.getenv("DB", "projects.sqlite"), timeout=8) as db:
        db.row_factory = sqlite3.Row
        db.execute("BEGIN IMMEDIATE")
        db.execute(
            "CREATE TABLE IF NOT EXISTS designs(id INTEGER PRIMARY KEY,title,name,code,notes,created DEFAULT CURRENT_TIMESTAMP,owner TEXT NOT NULL DEFAULT 'local')"
        )
        if "owner" not in {r["name"] for r in db.execute("PRAGMA table_info(designs)")}:
            db.execute(
                "ALTER TABLE designs ADD COLUMN owner TEXT NOT NULL DEFAULT 'local'"
            )
        if item:
            db.execute(
                "INSERT INTO designs(title,name,code,notes,owner) VALUES(:title,:name,:code,:notes,:owner)",
                dict(**item.model_dump(), owner=owner),
            )
        return [
            dict(x)
            for x in db.execute(
                "SELECT id,title,name,code,notes,created FROM designs WHERE owner=? ORDER BY id DESC LIMIT 100",
                (owner,),
            )
        ]


def cloud_projects(url, owner, item):
    import psycopg
    from psycopg.rows import dict_row
    from fastapi import HTTPException

    if not url.startswith(("postgres://", "postgresql://")):
        raise HTTPException(503, "Check DATABASE_URL on the backend.")
    try:
        with psycopg.connect(url, row_factory=dict_row, connect_timeout=12,
                             prepare_threshold=None, sslmode="verify-full",
                             sslrootcert="/etc/ssl/certs/ca-certificates.crt") as db:
            db.execute("SET LOCAL statement_timeout = '10s'")
            db.execute("""CREATE TABLE IF NOT EXISTS chipforge_designs (
                id BIGSERIAL PRIMARY KEY, owner TEXT NOT NULL, title TEXT NOT NULL,
                name TEXT NOT NULL, code TEXT NOT NULL, notes TEXT NOT NULL,
                created TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP)""")
            db.execute("""CREATE INDEX IF NOT EXISTS chipforge_owner_version
                          ON chipforge_designs(owner, id DESC)""")
            if item:
                db.execute("""INSERT INTO chipforge_designs(owner,title,name,code,notes)
                              VALUES (%s,%s,%s,%s,%s)""",
                           (owner, item.title, item.name, item.code, item.notes))
            return db.execute("""SELECT id,title,name,code,notes,
                                to_char(created AT TIME ZONE 'UTC',
                                        'YYYY-MM-DD HH24:MI:SS') AS created
                                FROM chipforge_designs WHERE owner=%s
                                ORDER BY id DESC LIMIT 100""", (owner,)).fetchall()
    except (psycopg.Error, ValueError):
        raise HTTPException(503, "Project database unavailable. Check Projects before retrying a save.") from None
