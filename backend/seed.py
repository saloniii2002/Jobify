"""
Seed initial data into the database.
Run: python seed.py  (from inside the backend/ directory with venv active)
"""
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.core.config import settings
import app.models  # noqa: F401 — registers all ORM models


def seed():
    # Create all tables if they don't exist
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    try:
        # ── Seed Job Sources ────────────────────────────────────────
        sources = [
            {
                "name": "Adzuna",
                "api_base_url": "https://api.adzuna.com/v1/api/jobs",
                "is_active": True,
                "requires_key": True,
            },
            {
                "name": "Remotive",
                "api_base_url": "https://remotive.com/api/remote-jobs",
                "is_active": True,
                "requires_key": False,
            },
            {
                "name": "JSearch",
                "api_base_url": "https://jsearch.p.rapidapi.com/search",
                "is_active": False,  # disabled until key provided
                "requires_key": True,
            },
            {
                "name": "Demo",
                "api_base_url": None,
                "is_active": True,
                "requires_key": False,
            },
        ]

        from app.models.job import JobSource

        for source_data in sources:
            exists = db.query(JobSource).filter(JobSource.name == source_data["name"]).first()
            if not exists:
                db.add(JobSource(**source_data))
                print(f"  ✅ Added job source: {source_data['name']}")
            else:
                print(f"  ⏭️  Job source already exists: {source_data['name']}")

        # ── Seed Admin User ─────────────────────────────────────────
        from app.models.user import User

        admin_exists = db.query(User).filter(User.email == settings.ADMIN_EMAIL).first()
        if not admin_exists:
            admin = User(
                email=settings.ADMIN_EMAIL,
                hashed_password=get_password_hash(settings.ADMIN_DEFAULT_PASSWORD),
                full_name="System Admin",
                role="admin",
            )
            db.add(admin)
            print(f"  ✅ Created admin user: {settings.ADMIN_EMAIL}")
        else:
            print(f"  ⏭️  Admin user already exists: {settings.ADMIN_EMAIL}")

        db.commit()
        print("\n✅ Seed completed successfully!")

    except Exception as e:
        db.rollback()
        print(f"\n❌ Seed failed: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    print("🌱 Seeding database...")
    seed()
