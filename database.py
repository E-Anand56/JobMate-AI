import hashlib
import hmac
import re
import secrets
import sqlite3
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional


class AccountAlreadyExistsError(Exception):
    pass


def _normalize_email(email: str) -> str:
    if not isinstance(email, str):
        raise ValueError("Enter a valid email address.")

    normalized = email.strip().casefold()
    if (
        len(normalized) > 254
        or re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", normalized) is None
    ):
        raise ValueError("Enter a valid email address.")
    return normalized


def _hash_password(password: str) -> str:
    salt = secrets.token_bytes(16)
    password_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=salt,
        n=16384,
        r=8,
        p=1,
        dklen=64,
        maxmem=64 * 1024 * 1024,
    )
    return f"scrypt$16384$8$1${salt.hex()}${password_hash.hex()}"


def _verify_password(password: str, stored_hash: str) -> bool:
    algorithm, n, r, p, salt_hex, hash_hex = stored_hash.split("$")
    if algorithm != "scrypt":
        raise ValueError("The stored password hash uses an unsupported format.")

    expected_hash = bytes.fromhex(hash_hex)
    actual_hash = hashlib.scrypt(
        password.encode("utf-8"),
        salt=bytes.fromhex(salt_hex),
        n=int(n),
        r=int(r),
        p=int(p),
        dklen=len(expected_hash),
        maxmem=64 * 1024 * 1024,
    )
    return hmac.compare_digest(actual_hash, expected_hash)


class Database:
    def __init__(self, db_path: str = "job_assistant.db"):
        self.db_path = str(db_path)
        Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL,
                    email TEXT NOT NULL COLLATE NOCASE UNIQUE,
                    password_hash TEXT NOT NULL,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS applications (
                    application_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    company_name TEXT NOT NULL,
                    job_role TEXT NOT NULL,
                    applied_date TEXT,
                    job_portal TEXT,
                    job_url TEXT,
                    application_status TEXT DEFAULT 'Interested',
                    notes TEXT,
                    match_percentage INTEGER,
                    matched_skills TEXT,
                    missing_skills TEXT,
                    matched_experience TEXT,
                    missing_experience TEXT,
                    education_match TEXT,
                    location_work_mode_match TEXT,
                    match_summary TEXT,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    user_id INTEGER REFERENCES users(user_id)
                )
                """
            )
            application_columns = {
                row["name"]
                for row in connection.execute("PRAGMA table_info(applications)")
            }
            if "user_id" not in application_columns:
                connection.execute(
                    "ALTER TABLE applications ADD COLUMN user_id INTEGER REFERENCES users(user_id)"
                )
            connection.execute(
                "CREATE INDEX IF NOT EXISTS idx_applications_user_id "
                "ON applications(user_id)"
            )

    def create_user(self, name: str, email: str, password: str) -> int:
        clean_name = name.strip() if isinstance(name, str) else ""
        if not clean_name:
            raise ValueError("Enter your name.")
        if len(clean_name) > 100:
            raise ValueError("Name must be 100 characters or fewer.")
        if not isinstance(password, str) or len(password) < 8:
            raise ValueError("Password must be at least 8 characters.")
        if len(password) > 1024:
            raise ValueError("Password must be 1024 characters or fewer.")

        normalized_email = _normalize_email(email)
        password_hash = _hash_password(password)
        with self._connect() as connection:
            is_first_user = connection.execute(
                "SELECT 1 FROM users LIMIT 1"
            ).fetchone() is None
            cursor = connection.execute(
                """
                INSERT INTO users (name, email, password_hash)
                VALUES (?, ?, ?)
                ON CONFLICT(email) DO NOTHING
                """,
                (clean_name, normalized_email, password_hash),
            )
            if cursor.rowcount == 0:
                raise AccountAlreadyExistsError(
                    "An account with this email already exists."
                )

            user_id = int(cursor.lastrowid)
            if is_first_user:
                connection.execute(
                    "UPDATE applications SET user_id=? WHERE user_id IS NULL",
                    (user_id,),
                )
            return user_id

    def authenticate_user(
        self, email: str, password: str
    ) -> Optional[Dict[str, Any]]:
        try:
            normalized_email = _normalize_email(email)
        except ValueError:
            return None
        if not isinstance(password, str) or not password or len(password) > 1024:
            return None

        with self._connect() as connection:
            row = connection.execute(
                """
                SELECT user_id, name, email, password_hash
                FROM users
                WHERE email=?
                """,
                (normalized_email,),
            ).fetchone()

        if row is None or not _verify_password(password, row["password_hash"]):
            return None
        return {
            "user_id": row["user_id"],
            "name": row["name"],
            "email": row["email"],
        }

    def reset_user_password(self, email: str, password: str) -> bool:
        if not isinstance(password, str) or len(password) < 8:
            raise ValueError("Password must be at least 8 characters.")
        if len(password) > 1024:
            raise ValueError("Password must be 1024 characters or fewer.")

        normalized_email = _normalize_email(email)
        password_hash = _hash_password(password)
        with self._connect() as connection:
            cursor = connection.execute(
                "UPDATE users SET password_hash=? WHERE email=?",
                (password_hash, normalized_email),
            )
            return cursor.rowcount > 0

    def create_application(self, data: Dict[str, Any]) -> int:
        fields = [
            "company_name", "job_role", "applied_date", "job_portal", "job_url",
            "application_status", "notes", "match_percentage", "matched_skills",
            "missing_skills", "matched_experience", "missing_experience",
            "education_match", "location_work_mode_match", "match_summary", "user_id",
        ]
        values = [data.get(field) for field in fields]
        placeholders = ",".join("?" for _ in fields)
        with self._connect() as connection:
            cursor = connection.execute(
                f"INSERT INTO applications ({','.join(fields)}) VALUES ({placeholders})",
                values,
            )
            return int(cursor.lastrowid)

    def list_applications(self, user_id: int) -> List[Dict[str, Any]]:
        with self._connect() as connection:
            rows = connection.execute(
                "SELECT * FROM applications WHERE user_id=? ORDER BY updated_at DESC",
                (user_id,),
            ).fetchall()
            return [dict(row) for row in rows]

    def update_application(
        self, application_id: int, user_id: int, data: Dict[str, Any]
    ) -> None:
        fields = [
            "company_name", "job_role", "applied_date", "job_portal", "job_url",
            "application_status", "notes", "match_percentage", "matched_skills",
            "missing_skills", "matched_experience", "missing_experience",
            "education_match", "location_work_mode_match", "match_summary",
        ]
        assignments = ",".join(f"{field}=?" for field in fields)
        values = [data.get(field) for field in fields] + [application_id, user_id]
        with self._connect() as connection:
            connection.execute(
                f"UPDATE applications SET {assignments}, updated_at=CURRENT_TIMESTAMP "
                "WHERE application_id=? AND user_id=?",
                values,
            )

    def delete_application(self, application_id: int, user_id: int) -> None:
        with self._connect() as connection:
            connection.execute(
                "DELETE FROM applications WHERE application_id=? AND user_id=?",
                (application_id, user_id),
            )
