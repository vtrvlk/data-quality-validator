import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.engine import Engine

DEFAULT_URL = "postgresql+psycopg2://postgres:postgres@localhost:5432/quality"


def get_engine() -> Engine:
    load_dotenv()
    return create_engine(os.getenv("DATABASE_URL", DEFAULT_URL))
