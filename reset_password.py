import getpass
import os
import sys

from dotenv import load_dotenv

from database import Database


def main() -> int:
    load_dotenv()
    database = Database(os.getenv("DATABASE_URL", "job_assistant.db"))

    email = input("Account email: ").strip()
    password = getpass.getpass("New password (at least 8 characters): ")
    confirmation = getpass.getpass("Confirm new password: ")
    if password != confirmation:
        print("Passwords do not match.", file=sys.stderr)
        return 1

    try:
        updated = database.reset_user_password(email, password)
    except ValueError as exc:
        print(str(exc), file=sys.stderr)
        return 1

    if not updated:
        print("No account found for that email.", file=sys.stderr)
        return 1

    print("Password updated.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
