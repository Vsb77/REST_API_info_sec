from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.user import Role, User

DEMO_USERS = [
    {"login": "employee", "password": "employee123", "role": Role.EMPLOYEE},
    {"login": "analyst",  "password": "analyst123",  "role": Role.ANALYST},
]

def seed() -> None:
    db = SessionLocal()
    try:
        for data in DEMO_USERS:
            existing = db.query(User).filter(User.login == data["login"]).first()
            if existing:
                print(f"[skip] user '{data['login']}' already exists"); continue
            user = User(login=data["login"], role=data["role"], password_hash=hash_password(data["password"]))
            db.add(user)
            print(f"[ok]   created user '{data['login']}' with role {data['role'].value}")
        db.commit()
    finally:
        db.close()

if __name__ == "__main__":
    seed()
