from acdb.backend.app import db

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

    def __repr__(self):
        return f'<Group {self.group_name}>'

    def to_dict(self):
        return {
            'group_id': self.group_id,
            'species_id': self.species_id,
            'group_name': self.group_name,
            'group_level': self.group_level,
            'group_above': self.group_above,
            'size': self.size,
            'size_evidence': self.size_evidence,
            'size_date': self.size_date,
            'size_source': self.size_source,
            'location_evidence': self.location_evidence,
            'location_source': self.location_source,
            'lat': self.lat,
            'long': self.long
        } 