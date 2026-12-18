import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.security import create_access_token, hash_password
from app.db.base import Base
from app.db.session import get_db
from app.main import app
from app.models.user import Role, User

SQLALCHEMY_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try: yield db
    finally: db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture(scope="function")
def setup_database():
    Base.metadata.create_all(bind=engine); yield
    Base.metadata.drop_all(bind=engine)

@pytest.fixture(scope="function")
def client(setup_database):
    with TestClient(app) as c: yield c

@pytest.fixture(scope="function")
def db_session(setup_database):
    db = TestingSessionLocal()
    try: yield db
    finally: db.close()

@pytest.fixture(scope="function")
def employee_user(db_session):
    user = User(login="test_employee", role=Role.EMPLOYEE, password_hash=hash_password("employee123"))
    db_session.add(user); db_session.commit(); db_session.refresh(user); return user

@pytest.fixture(scope="function")
def analyst_user(db_session):
    user = User(login="test_analyst", role=Role.ANALYST, password_hash=hash_password("analyst123"))
    db_session.add(user); db_session.commit(); db_session.refresh(user); return user

@pytest.fixture(scope="function")
def employee_token(employee_user):
    return create_access_token(subject=employee_user.id, role=employee_user.role.value)

@pytest.fixture(scope="function")
def analyst_token(analyst_user):
    return create_access_token(subject=analyst_user.id, role=analyst_user.role.value)
