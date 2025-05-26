from acdb.backend.app import db

class Species(db.Model):
    __tablename__ = 'species'

    id = db.Column(db.Integer, primary_key=True, autoincrement=True)
    canonical_id = db.Column(db.String, unique=True)  # Store the old string ID here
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

    def __repr__(self):
        return f'<Species {self.common_name}>'

    def to_dict(self):
        return {
            'id': self.id,
            'canonical_id': self.canonical_id,
            'common_name': self.common_name,
            'GBIF': self.GBIF,
            'canonicalName': self.canonicalName,
            'Genus': self.Genus,
            'Family': self.Family,
            'Ordr': self.Ordr,
            'Class': self.Class,
            'Phylum': self.Phylum,
            'primary_social_unit': self.primary_social_unit,
            'unit_evidence': self.unit_evidence,
            'unit_source': self.unit_source,
            'IUCN': self.IUCN
        } 