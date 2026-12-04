from pathlib import Path
import shutil
import sqlite3
import sys

OLD_DB = Path(r"L:\Py Projects\StudyHub\db.sqlite3")
NEW_DB = Path(r"C:\Users\27099\Desktop\StudyHub\db.sqlite3")
OLD_MEDIA = Path(r"L:\Py Projects\StudyHub\media")
NEW_MEDIA = Path(r"C:\Users\27099\Desktop\StudyHub\media")

TABLE_ORDER = [
    "auth_user", "community_topic", "community_profile", "community_post",
    "community_comment", "community_friendship", "community_directmessage",
    "community_room", "community_room_members", "community_roommessage",
    "community_vote", "community_botmessage",
]

def q(name):
    return '"' + name.replace('"', '""') + '"'

def table_exists(conn, table):
    return conn.execute(
        "SELECT 1 FROM sqlite_master WHERE type='table' AND name=?", (table,)
    ).fetchone() is not None

def columns(conn, table):
    return [r[1] for r in conn.execute(f"PRAGMA table_info({q(table)})")]

def primary_key(conn, table):
    keys = [r[1] for r in conn.execute(f"PRAGMA table_info({q(table)})") if r[5]]
    return keys[0] if len(keys) == 1 else None

def foreign_keys(conn, table):
    return {r[3]: r[2] for r in conn.execute(f"PRAGMA foreign_key_list({q(table)})")}

def next_id(conn, table, pk):
    return conn.execute(
        f"SELECT COALESCE(MAX({q(pk)}),0)+1 FROM {q(table)}"
    ).fetchone()[0]

def import_table(old, new, table, id_maps):
    old_cols = columns(old, table)
    new_cols = columns(new, table)
    shared = [c for c in old_cols if c in new_cols]
    pk = primary_key(old, table)
    fks = foreign_keys(old, table)
    cur = old.execute(f"SELECT * FROM {q(table)}")
    names = [d[0] for d in cur.description]
    rows = cur.fetchall()
    inserted = 0

    # Reuse new default topics with the same name and map old topic IDs to them.
    if table == "community_topic" and pk and "name" in names:
        for row in rows:
            rec = dict(zip(names, row))
            match = new.execute(
                "SELECT id FROM community_topic WHERE lower(name)=lower(?) LIMIT 1",
                (rec["name"],)
            ).fetchone()
            if match:
                id_maps.setdefault(table, {})[rec[pk]] = match[0]

    for row in rows:
        rec = dict(zip(names, row))

        # Rewrite foreign keys using mappings already created for parent tables.
        for local_col, parent_table in fks.items():
            if local_col in rec and rec[local_col] is not None:
                rec[local_col] = id_maps.get(parent_table, {}).get(
                    rec[local_col], rec[local_col]
                )

        # Topic already matched by name; don't insert it twice.
        if pk and rec[pk] in id_maps.get(table, {}):
            continue

        if pk:
            old_id = rec[pk]
            collision = new.execute(
                f"SELECT 1 FROM {q(table)} WHERE {q(pk)}=?", (old_id,)
            ).fetchone()
            if collision:
                new_id = next_id(new, table, pk)
                while new.execute(
                    f"SELECT 1 FROM {q(table)} WHERE {q(pk)}=?", (new_id,)
                ).fetchone():
                    new_id += 1
                rec[pk] = new_id
                id_maps.setdefault(table, {})[old_id] = new_id
            else:
                id_maps.setdefault(table, {})[old_id] = old_id

        if table == "auth_user":
            username = rec.get("username")
            if username and new.execute(
                "SELECT 1 FROM auth_user WHERE username=?", (username,)
            ).fetchone():
                raise RuntimeError(
                    f"Username {username!r} already exists in the new database. "
                    "Import cancelled to avoid merging accounts."
                )

        sql = (
            f"INSERT INTO {q(table)} ({', '.join(q(c) for c in shared)}) "
            f"VALUES ({', '.join('?' for _ in shared)})"
        )
        try:
            new.execute(sql, [rec.get(c) for c in shared])
        except sqlite3.IntegrityError as exc:
            raise RuntimeError(f"Insert failed in {table}: {exc}") from exc
        inserted += 1
    return inserted

def copy_media():
    if not OLD_MEDIA.exists():
        print(f"Old media folder not found: {OLD_MEDIA}")
        return 0
    NEW_MEDIA.mkdir(parents=True, exist_ok=True)
    copied = 0
    for src in OLD_MEDIA.rglob("*"):
        if src.is_file():
            dst = NEW_MEDIA / src.relative_to(OLD_MEDIA)
            dst.parent.mkdir(parents=True, exist_ok=True)
            if not dst.exists():
                shutil.copy2(src, dst)
                copied += 1
    return copied

def main():
    if not OLD_DB.is_file():
        raise FileNotFoundError(f"Old database not found: {OLD_DB}")
    if not NEW_DB.is_file():
        raise FileNotFoundError(f"New database not found: {NEW_DB}")

    backup = NEW_DB.with_name("db_before_old_data_import.sqlite3")
    if not backup.exists():
        shutil.copy2(NEW_DB, backup)
        print(f"Created backup: {backup}")
    else:
        print(f"Backup already exists; leaving it untouched: {backup}")

    old = sqlite3.connect(f"file:{OLD_DB.as_posix()}?mode=ro", uri=True)
    new = sqlite3.connect(NEW_DB)
    try:
        new.execute("PRAGMA foreign_keys=ON")
        old_tables = {r[0] for r in old.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
        new_tables = {r[0] for r in new.execute(
            "SELECT name FROM sqlite_master WHERE type='table'"
        )}
        missing = [t for t in TABLE_ORDER if t in old_tables and t not in new_tables]
        if missing:
            raise RuntimeError("New database is missing tables: " + ", ".join(missing))

        print("Old data confirmed:")
        for t in ("auth_user", "community_profile", "community_post"):
            if t in old_tables:
                print(f"  {t}: {old.execute(f'SELECT COUNT(*) FROM {q(t)}').fetchone()[0]}")

        id_maps, counts = {}, {}
        new.execute("BEGIN IMMEDIATE")
        for table in TABLE_ORDER:
            if table in old_tables:
                counts[table] = import_table(old, new, table, id_maps)
        new.commit()
        print("\nDatabase import committed:")
        for table, count in counts.items():
            print(f"  {table}: {count} imported")
    except Exception:
        new.rollback()
        raise
    finally:
        old.close()
        new.close()

    print(f"\nMedia files copied: {copy_media()}")
    print("Finished. Verify the restored data before using the site.")

if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        print(f"\nIMPORT STOPPED: {exc}")
        print("Database changes from this run were rolled back.")
        sys.exit(1)
