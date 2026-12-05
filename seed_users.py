"""
Seed data script for the users table.
Inserts sample users into the database.

Usage:
    python3 seed_users.py
"""
from datetime import date
from app.database import SessionLocal, engine
from app.models.user import User
from sqlalchemy import inspect


def seed_users():
    """Insert sample users if the table is empty."""
    inspector = inspect(engine)
    if "users" not in inspector.get_table_names():
        print("Table 'users' does not exist. Run init_db.py first.")
        return

    db = SessionLocal()
    try:
        count = db.query(User).count()
        if count > 0:
            print(f"Table already has {count} users. Skipping seed data.")
            return

        sample_users = [
            User(
                login="ivanov_ivan",
                password="$2b$12$4RhCbWgeG7QpqjaKTPXIdeFl2Evsij4wuSkFsbs.c8EPwFSJ3N6vO",
                email="ivan@example.com",
                phone="+79001234567",
                last_name="Иванов",
                first_name="Иван",
                middle_name="Иванович",
                birth_date=date(1990, 5, 15),
                avatar_url="https://example.com/avatars/ivanov.jpg",
                address="г. Москва, ул. Примерная, д. 1",
                is_active=True,
                role="user",
            ),
            User(
                login="petrova_anna",
                password="$2b$12$mqKZGhrDy.EM6wSSrNrCA.pjMCZFV4EimC9LUiXBj/4Lk/Sm5cLw6",
                email="anna@example.com",
                phone="+79009876543",
                last_name="Петрова",
                first_name="Анна",
                middle_name="Сергеевна",
                birth_date=date(1985, 12, 3),
                avatar_url=None,
                address="г. Санкт-Петербург, пр. Примерный, д. 42",
                is_active=True,
                role="user",
            ),
            User(
                login="sidorov_dmitry",
                password="$2b$12$XcV0f/hmc0ukboOM3yALq.AAqYPqLmB1UhHRpgsO2HD3NybMVQsMO",
                email="dmitry@example.com",
                phone=None,
                last_name="Сидоров",
                first_name="Дмитрий",
                middle_name=None,
                birth_date=None,
                avatar_url=None,
                address=None,
                is_active=False,
                role="admin",
            ),
        ]

        db.add_all(sample_users)
        db.commit()
        print(f"Seeded {len(sample_users)} users.")
    except Exception as e:
        db.rollback()
        print(f"Error seeding data: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    seed_users()
