from acdb.backend.app import db

class Group(db.Model):
    __tablename__ = 'groups'

    group_id = db.Column(db.Integer, primary_key=True)
    species_id = db.Column(db.Integer, db.ForeignKey('species.id'))
    canonical_species_id = db.Column(db.String)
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
            'canonical_species_id': self.canonical_species_id,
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

class GroupInteraction(db.Model):
    __tablename__ = 'group_interactions'

    interaction_id = db.Column(db.Integer, primary_key=True)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.group_id'))
    interaction_type = db.Column(db.String)
    interaction_date = db.Column(db.Integer)
    interaction_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    interaction_evidence = db.Column(db.String)

    def __repr__(self):
        return f'<GroupInteraction {self.interaction_type}>'

    def to_dict(self):
        return {
            'interaction_id': self.interaction_id,
            'group_id': self.group_id,
            'interaction_type': self.interaction_type,
            'interaction_date': self.interaction_date,
            'interaction_source': self.interaction_source,
            'interaction_evidence': self.interaction_evidence
        }