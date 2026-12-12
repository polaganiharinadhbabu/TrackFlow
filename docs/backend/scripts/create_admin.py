
from getpass import getpass

from app.database.postgres import SessionLocal
from app.models.user import User
from app.core.security import hash_password


def create_admin():

    db = SessionLocal()

    try:

        name = input("Admin name: ").strip()
        email = input("Admin email: ").strip().lower()
        password = getpass("Admin password: ")

        if not name or len(name) > 100:
            print("Enter a valid name")
            return

        if not email or len(email) > 255:
            print("Enter a valid email")
            return

        if len(password) < 12 or len(password) > 128:
            print("Password must contain 12 to 128 characters")
            return

        existing = db.query(User).filter(
            User.email == email
        ).first()

        if existing:
            print("Email already registered")
            return

        admin = User(
            name=name,
            email=email,
            password_hash=hash_password(password),
            role="admin",
            is_active=True
        )

        db.add(admin)
        db.commit()

        print("Admin created successfully!")

    except Exception as error:

        db.rollback()

        print("Admin creation failed:", type(error).__name__)

    finally:

        db.close()


if __name__ == "__main__":
    create_admin()
