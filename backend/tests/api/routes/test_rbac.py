import pytest
from fastapi.testclient import TestClient
from sqlmodel import Session

from app import crud
from app.core.config import settings
from app.models import UserCreate, UserRole
from tests.utils.utils import random_email, random_lower_string


@pytest.mark.parametrize("role", list(UserRole))
def test_role_access_and_live_revocation(
    client: TestClient, db: Session, role: UserRole
) -> None:
    password = random_lower_string()
    user = crud.create_user(
        session=db,
        user_create=UserCreate(email=random_email(), password=password, role=role),
    )
    token = client.post(
        f"{settings.API_V1_STR}/login/access-token",
        data={"username": user.email, "password": password},
    ).json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}
    base = settings.API_V1_STR
    expected = 403 if role == UserRole.MEMBER else 200
    assert client.get(f"{base}/users/", headers=headers).status_code == expected
    assert client.get(f"{base}/metrics/", headers=headers).status_code == expected
    response = client.patch(
        f"{base}/users/{user.id}",
        headers=headers,
        json={"role": "member", "is_active": True},
    )
    assert response.status_code == (200 if role == UserRole.ADMIN else 403)
    assert (
        client.patch(
            f"{base}/users/me",
            headers=headers,
            json={"role": "admin", "is_active": False},
        ).status_code
        == 200
    )
    db.refresh(user)
    assert user.role == (UserRole.MEMBER if role == UserRole.ADMIN else role)
    assert user.is_active
    if role == UserRole.ADMIN:
        assert client.get(f"{base}/users/", headers=headers).status_code == 403
    user.is_active = False
    db.add(user)
    db.commit()
    assert client.get(f"{base}/users/me", headers=headers).status_code == 403


def test_signup_cannot_elevate(client: TestClient) -> None:
    response = client.post(
        f"{settings.API_V1_STR}/users/signup",
        json={
            "email": random_email(),
            "password": random_lower_string(),
            "role": "admin",
            "is_active": False,
        },
    )
    assert response.status_code == 200
    assert response.json()["role"] == "member"
    assert response.json()["is_active"] is True
