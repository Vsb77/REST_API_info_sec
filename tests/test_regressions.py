"""Регрессионные тесты на ошибки, найденные при ревью."""
from app.models.user import Role, User


def test_register_cannot_choose_analyst_role(client, db_session):
    r = client.post("/auth/register", json={"login": "hacker", "password": "secret1", "role": "ANALYST"})
    assert r.status_code == 201
    assert r.json()["role"] == "EMPLOYEE"
    assert db_session.query(User).filter(User.login == "hacker").one().role == Role.EMPLOYEE


def test_login_accepts_form_data_like_swagger(client):
    client.post("/auth/register", json={"login": "alice", "password": "secret1"})
    r = client.post("/auth/login", data={"username": "alice", "password": "secret1"})
    assert r.status_code == 200
    assert r.json()["token_type"] == "bearer"


def test_login_wrong_password_unified_error(client):
    client.post("/auth/register", json={"login": "alice", "password": "secret1"})
    r = client.post("/auth/login", data={"username": "alice", "password": "wrong-pass"})
    assert r.status_code == 401
    assert r.json() == {"code": "UNAUTHORIZED", "message": "Неверный логин или пароль"}


def test_unauthenticated_uses_unified_error_format(client):
    r = client.get("/incidents")
    assert r.status_code == 401
    assert set(r.json()) == {"code", "message"}


def test_forbidden_uses_unified_error_format(client, employee_token):
    r = client.patch("/incidents/1", json={"status": "IN_PROGRESS"},
                     headers={"Authorization": f"Bearer {employee_token}"})
    assert r.status_code == 403
    assert set(r.json()) == {"code", "message"}


def test_validation_error_is_400_without_echoing_input(client, employee_token):
    r = client.post("/incidents", json={"title": "x", "description": "SECRET-VALUE"},
                    headers={"Authorization": f"Bearer {employee_token}"})
    assert r.status_code == 400
    body = r.json()
    assert body["code"] == "VALIDATION_ERROR"
    assert isinstance(body["details"], list) and "field" in body["details"][0]
    assert "SECRET-VALUE" not in r.text


def test_sort_by_priority_uses_logical_order(client, employee_token):
    h = {"Authorization": f"Bearer {employee_token}"}
    for p in ["LOW", "CRITICAL", "MEDIUM", "HIGH"]:
        client.post("/incidents", json={"title": f"Инцидент {p}", "description": f"Описание {p}",
                                        "priority": p}, headers=h)
    desc = [i["priority"] for i in client.get("/incidents?sort_by=priority&sort_order=desc", headers=h).json()["items"]]
    asc = [i["priority"] for i in client.get("/incidents?sort_by=priority&sort_order=asc", headers=h).json()["items"]]
    assert desc == ["CRITICAL", "HIGH", "MEDIUM", "LOW"]
    assert asc == ["LOW", "MEDIUM", "HIGH", "CRITICAL"]
