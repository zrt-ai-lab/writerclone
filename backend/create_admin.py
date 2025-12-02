from app.core.database import SessionLocal, engine, Base
from app.models.user import User
# Import all related models to ensure SQLAlchemy registry is populated
from app.models.style import StyleProfile
from app.models.work import Work
from app.models.template import Template
from app.core.security import get_password_hash

# Ensure tables exist
Base.metadata.create_all(bind=engine)

def create_admin():
    db = SessionLocal()
    try:
        username = "admin"
        email = "admin@writerclone.com"
        password = "admin"
        
        user = db.query(User).filter(User.username == username).first()
        if user:
            print(f"User {username} already exists.")
            return

        user = User(
            username=username,
            email=email,
            hashed_password=get_password_hash(password)
        )
        db.add(user)
        db.commit()
        print(f"Admin user created successfully!\nUsername: {username}\nPassword: {password}")
    finally:
        db.close()

if __name__ == "__main__":
    create_admin()
