from sqlalchemy.orm import Session

from orqestly_platform.db.session import get_session


def get_db_session() -> Session:
    return next(get_session())
