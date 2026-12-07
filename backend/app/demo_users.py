"""Explicit, local-only demo account setup; existing accounts are left untouched."""

from getpass import getpass

from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.core.db import engine
from app.models import UserCreate, UserRole


def main() -> None:
    if settings.FASTAPI_ENV != "development":
        raise RuntimeError("Demo users require FASTAPI_ENV=development")
    password = getpass("Password for new demo accounts (at least 8 characters): ")
    with Session(engine) as session:
        for role in (UserRole.MANAGER, UserRole.MEMBER):
            email = f"{role.value}@example.com"
            if not crud.get_user_by_email(session=session, email=email):
                crud.create_user(
                    session=session,
                    user_create=UserCreate(email=email, password=password, role=role),
                )
            print(email)  # noqa: T201


if __name__ == "__main__":
    main()
