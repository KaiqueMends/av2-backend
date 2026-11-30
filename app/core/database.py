from sqlalchemy import create_engine
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from app.core.config import DatabaseSettings


class Base(DeclarativeBase):
    pass


def criar_banco(settings: DatabaseSettings):
    engine = create_engine(settings.database_url, pool_pre_ping=True, hide_parameters=True)
    return engine, sessionmaker(engine, expire_on_commit=False)
