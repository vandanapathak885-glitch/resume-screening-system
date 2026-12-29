import hashlib
import os
import sqlite3


def db():
    con = sqlite3.connect("users.db")
    con.execute("CREATE TABLE IF NOT EXISTS users"
                "(email TEXT PRIMARY KEY, name TEXT, role TEXT, salt BLOB, hash BLOB)")
    return con


def hash_password(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode(), salt, 600_000)


def register(name, email, password, role):
    email = email.strip().lower()
    if not name or "@" not in email or len(password) < 6:
        return False, "Enter a name, a valid email and a 6+ character password."
    salt = os.urandom(16)
    try:
        with db() as con:
            con.execute("INSERT INTO users VALUES (?,?,?,?,?)",
                        (email, name, role, salt, hash_password(password, salt)))
    except sqlite3.IntegrityError:
        return False, "That email is already registered."
    return True, "Account created. Now log in."


def login(email, password):
    with db() as con:
        row = con.execute("SELECT name, role, salt, hash FROM users WHERE email=?",
                          (email.strip().lower(),)).fetchone()
    if row and hash_password(password, row[2]) == row[3]:
        return {"name": row[0], "role": row[1]}
    return None