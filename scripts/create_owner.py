"""Interactive bootstrap utility to create the initial assistant owner in PostgreSQL."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from sqlalchemy.exc import SQLAlchemyError

# Ensure project root is importable when invoked as `python scripts/create_owner.py`
ROOT_DIR = Path(__file__).resolve().parents[1]
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from backend.app.database.session import get_session_factory
from backend.app.services.user_service import bootstrap_owner, get_existing_owner


def main(argv: list[str] | None = None) -> int:
    """Create the initial owner user safely if one does not already exist."""
    parser = argparse.ArgumentParser(
        description="Bootstrap the initial Self Assistant Agent owner in PostgreSQL."
    )
    parser.add_argument(
        "--display-name",
        dest="display_name",
        help="Display name for the assistant owner.",
    )
    parser.add_argument(
        "--email",
        dest="email",
        default=None,
        help="Optional email address for the assistant owner.",
    )
    args = parser.parse_args(argv)

    session_factory = get_session_factory()
    try:
        with session_factory() as db:
            existing = get_existing_owner(db)
            if existing is not None:
                print(
                    "An assistant owner already exists in PostgreSQL. "
                    "No duplicate user was created."
                )
                print(f"Existing Owner ID: {existing.id}")
                print(f"Display Name:      {existing.display_name}")
                return 0

            display_name = args.display_name
            if display_name is None:
                display_name = input("Enter owner display name: ").strip()
            else:
                display_name = display_name.strip()

            if not display_name:
                print("Error: Display name is required.", file=sys.stderr)
                return 1

            email = args.email
            if args.display_name is None and email is None:
                raw_email = input("Enter optional email (press Enter to skip): ").strip()
                email = raw_email if raw_email else None

            owner, created = bootstrap_owner(db, display_name=display_name, email=email)
            if not created:
                print(
                    "An assistant owner already exists in PostgreSQL. "
                    "No duplicate user was created."
                )
                print(f"Existing Owner ID: {owner.id}")
                return 0

            print("Assistant owner created successfully.")
            print(f"Owner UUID:   {owner.id}")
            print(f"Display Name: {owner.display_name}")
            if owner.email:
                print(f"Email:        {owner.email}")
            return 0
    except SQLAlchemyError:
        print(
            "Database error: Could not connect to or update PostgreSQL. "
            "Verify the PostgreSQL service and your local .env settings.",
            file=sys.stderr,
        )
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
