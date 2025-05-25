from flask_sqlalchemy import SQLAlchemy

# Global DB object to be shared across models
db = SQLAlchemy()

class BaseModel(db.Model):
    __abstract__ = True  # Do not create a table for this base class

    def to_dict(self):
        """Utility method to convert model instance to dictionary."""
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
