from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# SQLite database file ka path (ye OrderFlow folder ke andar orderflow.db bana dega)
DATABASE_URL = "sqlite:///./orderflow.db"

# Engine create karna (check_same_thread=False FastAPI + SQLite ke liye zaroori hota hai)
engine = create_engine(
    DATABASE_URL, connect_args={"check_same_thread": False}
)

# Har API request ke liye alag database session banane ke liye
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Saare database tables (models) is Base class se inherit karenge
Base = declarative_base()


# Dependency function: har request par DB open karega aur kaam hone par close kar dega
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()