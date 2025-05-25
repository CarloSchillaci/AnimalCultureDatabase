from .base import db

class Source(db.Model):
    __tablename__ = 'sources'

    source_id = db.Column(db.String, primary_key=True)
    title = db.Column(db.String)
    year = db.Column(db.Integer)
    authors = db.Column(db.String)
    doi = db.Column(db.String)
    methods = db.Column(db.String)

    def serialize(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
