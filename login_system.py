"""Login attempt control.

Rules:
  * Passwords are stored only as salted PBKDF2-HMAC-SHA256 hashes.
  * 3 wrong passwords lock the account for 5 minutes.
  * A successful login resets the wrong-attempt counter.
  * Unknown username and wrong password give the exact same message.
  * Every attempt is appended to login_attempts.log (never passwords).
"""
import hashlib
import hmac
import os
import time
from datetime import datetime
from getpass import getpass

ITERATIONS = 600_000
MAX_ATTEMPTS = 3
LOCK_SECONDS = 5 * 60
SAME_MESSAGE = "Wrong username or password."
LOG_FILE = "login_attempts.log"      # tests can point this somewhere else
UNKNOWN_LABEL = "unknown-user"       # never log what was typed for unknown names

now = time.time   # tests can replace this with a fake clock

# Used so an unknown username costs the same time as a real one.
_DUMMY_SALT = os.urandom(16)


def hash_password(password, salt=None):
    """Return (salt, hash). A new random salt is made when none is given."""
    salt = salt or os.urandom(16)
    return salt, hashlib.pbkdf2_hmac("sha256", password.encode(), salt, ITERATIONS)


def password_matches(password, salt, stored_hash):
    return hmac.compare_digest(hash_password(password, salt)[1], stored_hash)


users = {}     # username -> {"salt": bytes, "hash": bytes, "failed": 0, "locked_until": 0.0}


def add_user(username, password):
    salt, digest = hash_password(password)
    users[username] = {"salt": salt, "hash": digest, "failed": 0, "locked_until": 0.0}


def log_attempt(username, success):
    """Append: ISO time, username, SUCCESS/FAILURE. Unknown names are not recorded."""
    name = username if username in users else UNKNOWN_LABEL
    result = "SUCCESS" if success else "FAILURE"
    stamp = datetime.now().isoformat(timespec="seconds")
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(f"{stamp} username={name} result={result}\n")


def _minutes_text(seconds):
    seconds = int(seconds + 0.999)          # round up so we never say "0 seconds"
    return f"{seconds // 60} min {seconds % 60} s"


def login(username, password):
    """Return a message for the user."""
    user = users.get(username)

    # 1. Unknown username: do a dummy hash (same timing), same message.
    if user is None:
        hash_password(password, _DUMMY_SALT)
        log_attempt(username, False)
        return SAME_MESSAGE

    # 2. Locked? Refuse even if the password is correct.
    remaining = user["locked_until"] - now()
    if remaining > 0:
        log_attempt(username, False)
        return f"Account locked. Try again in {_minutes_text(remaining)}."

    # Lock has ended: start with a clean counter.
    if user["locked_until"] != 0.0:
        user["locked_until"] = 0.0
        user["failed"] = 0

    # 3. Wrong password.
    if not password_matches(password, user["salt"], user["hash"]):
        user["failed"] += 1
        log_attempt(username, False)
        if user["failed"] >= MAX_ATTEMPTS:
            user["locked_until"] = now() + LOCK_SECONDS
            return (f"Too many wrong attempts. Account locked for "
                    f"{LOCK_SECONDS // 60} minutes.")
        return SAME_MESSAGE

    # 4. Correct password.
    user["failed"] = 0
    log_attempt(username, True)
    return f"Welcome, {username}!"


if __name__ == "__main__":
    add_user("demo", "Practice-Only-Pass-1")   # a made-up practice password
    print("Practice user: demo (see test_plan.md). Started",
          datetime.now().isoformat(timespec="seconds"))
    while True:
        name = input("Username (blank to quit): ").strip()
        if not name:
            break
        print(login(name, getpass("Password: ")))
