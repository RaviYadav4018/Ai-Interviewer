import hashlib
import hmac
import os
import re
import secrets
import sqlite3
from pathlib import Path
from urllib.parse import urlparse

import requests
import streamlit as st
from dotenv import load_dotenv


# Load local account settings from .env when this module starts.
load_dotenv()

PASSWORD_ROUNDS = 310000


# Read an authentication setting from the environment or Streamlit secrets.
def read_setting(name, default=""):
    value = os.getenv(name)
    if value:
        return value.strip()
    try:
        return str(st.secrets.get(name, default)).strip()
    except Exception:
        return default


# Validate and normalize the email and password before account operations.
def validate_credentials(email, password):
    normalized_email = str(email).strip().lower()
    if len(normalized_email) > 254 or not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized_email):
        raise Exception("Enter a valid email address.")
    if not isinstance(password, str) or len(password) < 8:
        raise Exception("Your password must be at least 8 characters long.")
    if len(password) > 128:
        raise Exception("Your password must be 128 characters or fewer.")
    return normalized_email


# Select local SQLite or validate the Supabase project configuration.
def get_backend_settings():
    backend = read_setting("AUTH_BACKEND", "sqlite").lower()
    if backend == "sqlite":
        return {"backend": backend}
    if backend != "supabase":
        raise Exception("Account sign-in settings are invalid. Please check AUTH_BACKEND.")

    url = read_setting("SUPABASE_URL").rstrip("/")
    anon_key = read_setting("SUPABASE_ANON_KEY")
    try:
        parsed_url = urlparse(url)
    except ValueError:
        raise Exception("Online sign-in is not configured. Check SUPABASE_URL.")
    local_host = parsed_url.hostname in {"localhost", "127.0.0.1"}
    if not parsed_url.netloc or (parsed_url.scheme != "https" and not local_host) or not anon_key:
        raise Exception("Online sign-in is not configured. Add SUPABASE_URL and SUPABASE_ANON_KEY.")
    return {"backend": backend, "url": url, "anon_key": anon_key}


# Open the private local account database and ensure its table exists.
def open_local_database():
    configured_path = read_setting("AUTH_DB_PATH")
    database_path = Path(configured_path) if configured_path else Path(__file__).parent / "accounts.sqlite3"
    if not database_path.is_absolute():
        database_path = Path(__file__).parent / database_path
    try:
        database_path.parent.mkdir(parents=True, exist_ok=True)
        connection = sqlite3.connect(database_path, timeout=10)
    except (OSError, sqlite3.Error):
        raise Exception("Local account storage is unavailable. Please try again.")
    try:
        os.chmod(database_path, 0o600)
        connection.execute(
            "CREATE TABLE IF NOT EXISTS accounts ("
            "email TEXT PRIMARY KEY, salt BLOB NOT NULL, password_hash BLOB NOT NULL, "
            "created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP)"
        )
        connection.commit()
        return connection
    except (OSError, sqlite3.Error):
        connection.close()
        raise Exception("Local account storage is unavailable. Please try again.")


# Create a salted password hash suitable for storing in SQLite.
def hash_password(password, salt):
    return hashlib.pbkdf2_hmac(
        "sha256",
        password.encode("utf-8"),
        salt,
        PASSWORD_ROUNDS,
    )


# Register one account in the local SQLite database.
def register_local_account(email, password):
    salt = secrets.token_bytes(16)
    password_hash = hash_password(password, salt)
    connection = open_local_database()
    try:
        with connection:
            connection.execute(
                "INSERT INTO accounts (email, salt, password_hash) VALUES (?, ?, ?)",
                (email, salt, password_hash),
            )
    except sqlite3.IntegrityError:
        raise Exception("An account with this email already exists. Please sign in.")
    except sqlite3.Error:
        raise Exception("Local account storage is unavailable. Please try again.")
    finally:
        connection.close()
    return {"email": email, "authenticated": True}


# Verify a local account using a constant-time password comparison.
def login_local_account(email, password):
    connection = open_local_database()
    try:
        row = connection.execute(
            "SELECT salt, password_hash FROM accounts WHERE email = ?",
            (email,),
        ).fetchone()
    except sqlite3.Error:
        raise Exception("Local account storage is unavailable. Please try again.")
    finally:
        connection.close()
    if row is None:
        raise Exception("Email or password is incorrect.")
    salt, stored_hash = row
    if not hmac.compare_digest(hash_password(password, salt), stored_hash):
        raise Exception("Email or password is incorrect.")
    return {"email": email}


# Send a password request to Supabase Auth without exposing server error details.
def supabase_auth_request(settings, endpoint, payload):
    try:
        response = requests.post(
            f"{settings['url']}/auth/v1/{endpoint}",
            headers={
                "apikey": settings["anon_key"],
                "Content-Type": "application/json",
            },
            json=payload,
            timeout=20,
        )
    except requests.RequestException:
        raise Exception("Could not reach the account service. Please try again.")

    try:
        data = response.json()
    except ValueError:
        data = {}

    if response.ok:
        if not isinstance(data, dict):
            raise Exception("The account service returned an unexpected response. Please try again.")
        return data
    if endpoint == "token?grant_type=password":
        if response.status_code == 429:
            raise Exception("Too many sign-in attempts. Please wait a moment and try again.")
        raise Exception("Email or password is incorrect.")
    if response.status_code == 429:
        raise Exception("Too many account requests. Please wait a moment and try again.")

    detail = str(data.get("msg", data.get("message", ""))).lower()
    if "already" in detail or "registered" in detail or "exists" in detail:
        raise Exception("An account with this email already exists. Please sign in.")
    if "password" in detail:
        raise Exception("The password does not meet the account provider's requirements.")
    raise Exception("The account could not be created. Please check the details and try again.")


# Create an account with the selected local or hosted authentication provider.
def create_account(email, password):
    normalized_email = validate_credentials(email, password)
    settings = get_backend_settings()
    if settings["backend"] == "sqlite":
        return register_local_account(normalized_email, password)

    data = supabase_auth_request(
        settings,
        "signup",
        {"email": normalized_email, "password": password},
    )
    session = data.get("session") or (data if data.get("access_token") else None)
    user = data.get("user") or data
    if session:
        return {"email": user.get("email", normalized_email), "authenticated": True}
    return {
        "email": normalized_email,
        "authenticated": False,
        "message": "Your account was created. Check your email for a confirmation link, then sign in.",
    }


# Sign in using the selected local or hosted authentication provider.
def login_account(email, password):
    normalized_email = validate_credentials(email, password)
    settings = get_backend_settings()
    if settings["backend"] == "sqlite":
        return login_local_account(normalized_email, password)

    data = supabase_auth_request(
        settings,
        "token?grant_type=password",
        {"email": normalized_email, "password": password},
    )
    user = data.get("user") or {}
    if not data.get("access_token") or not user.get("email"):
        raise Exception("Email or password is incorrect.")
    return {"email": user["email"]}
