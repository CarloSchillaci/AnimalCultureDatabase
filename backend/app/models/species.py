from .base import db

class Species(db.Model):
    __tablename__ = 'species'

    species_id = db.Column(db.String, primary_key=True)
    common_name = db.Column(db.String)
    GBIF = db.Column(db.Integer)
    canonicalName = db.Column(db.String)
    Genus = db.Column(db.String)
    Family = db.Column(db.String)
    Ordr = db.Column(db.String)
    Class = db.Column(db.String)
    Phylum = db.Column(db.String)
    primary_social_unit = db.Column(db.String)
    unit_evidence = db.Column(db.String)
    unit_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    IUCN = db.Column(db.String)

    def serialize(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
