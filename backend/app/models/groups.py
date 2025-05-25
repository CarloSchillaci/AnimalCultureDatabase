from .base import db

class Group(db.Model):
    __tablename__ = 'groups'

    group_id = db.Column(db.Integer, primary_key=True)
    species_id = db.Column(db.String, db.ForeignKey('species.species_id'))
    group_name = db.Column(db.String)
    group_level = db.Column(db.Integer)
    group_above = db.Column(db.String)
    size = db.Column(db.Integer)
    size_evidence = db.Column(db.String)
    size_date = db.Column(db.Integer)
    size_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    location_evidence = db.Column(db.String)
    location_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    lat = db.Column(db.Float)
    long = db.Column(db.Float)

    def serialize(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
