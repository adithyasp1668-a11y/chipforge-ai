import os, sqlite3


def projects(owner, item=None):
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
