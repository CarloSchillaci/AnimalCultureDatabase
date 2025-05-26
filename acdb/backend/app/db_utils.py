from acdb.backend.app import db
from typing import TypeVar, Type, Optional, Any
from contextlib import contextmanager

T = TypeVar('T', bound=db.Model)

@contextmanager
def session_scope():
    """Provide a transactional scope around a series of operations."""
    try:
        yield db.session
        db.session.commit()
    except Exception:
        db.session.rollback()
        raise
    finally:
        db.session.remove()

def get_or_404(model: Type[T], id: Any) -> Optional[T]:
    """Get a model instance by ID or return None."""
    with session_scope() as session:
        return session.get(model, id) 