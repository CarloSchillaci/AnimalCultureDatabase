from acdb.backend.app import db
from typing import TypeVar, Type, Optional, Any

T = TypeVar('T', bound=db.Model)

def get_or_404(model: Type[T], id: Any) -> Optional[T]:
    """Get a model instance by ID or return None."""
    with db.session.begin():
        return db.session.get(model, id) 