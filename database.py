import os
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker, DeclarativeBase
from dotenv import load_dotenv

load_dotenv()

# Detectar se devemos usar MySQL (Hostinger) ou Postgres (Legacy)
if os.getenv("DB_HOST"):
    # Conexão MySQL para Hostinger
    DB_USER = os.getenv("DB_USER")
    DB_PASS = os.getenv("DB_PASS")
    DB_HOST = os.getenv("DB_HOST")
    DB_NAME = os.getenv("DB_NAME")
    DATABASE_URL = f"mysql+pymysql://{DB_USER}:{DB_PASS}@{DB_HOST}:3306/{DB_NAME}"
else:
    DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://admin:admin@localhost:5432/db_questoes")

engine = create_engine(DATABASE_URL, echo=False, future=True)

SessionLocal = scoped_session(
    sessionmaker(autocommit=False, autoflush=False, bind=engine)
)


class Base(DeclarativeBase):
    pass


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    from models import Topico, Questao, Alternativa, Referencia  # noqa: F401
    Base.metadata.create_all(bind=engine)
