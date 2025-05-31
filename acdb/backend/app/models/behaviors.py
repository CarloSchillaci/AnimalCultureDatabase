# Behavior model representing animal cultural behaviors
from acdb.backend.app import db

class Behavior(db.Model):
    __tablename__ = 'behaviors'

    # Core behavior fields
    behavior_id = db.Column(db.Integer, primary_key=True)
    behavior = db.Column(db.String)  # Short behavior name/title
    group_id = db.Column(db.Integer, db.ForeignKey('groups.group_id'))  # Link to group
    behavior_description = db.Column(db.Text)  # Detailed description
    behavior_source = db.Column(db.String, db.ForeignKey('sources.source_id'))  # Reference
    start_date = db.Column(db.Integer)  # Year behavior first observed
    end_date = db.Column(db.Integer)  # Year behavior last observed

    # Transmission type fields with evidence and sources
    vertical = db.Column(db.String)  # Parent-to-offspring transmission
    vertical_evidence = db.Column(db.String)
    vertical_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    
    horizontal = db.Column(db.String)  # Peer-to-peer transmission
    horizontal_evidence = db.Column(db.String)
    horizontal_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    
    oblique = db.Column(db.String)  # Non-parent adult to young transmission
    oblique_evidence = db.Column(db.String)
    oblique_source = db.Column(db.String, db.ForeignKey('sources.source_id'))

    # Classification and effects
    domains = db.Column(db.String)  # Behavioral domain (e.g., foraging, social)
    domains_evidence = db.Column(db.String)
    domains_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    
    anth_effects = db.Column(db.String)  # Anthropogenic effects on behavior
    anth_source = db.Column(db.String, db.ForeignKey('sources.source_id'))

    # Relationships
    group = db.relationship('Group', backref=db.backref('behaviors', lazy=True))

    def __repr__(self):
        return f'<Behavior {self.behavior}>'

    def to_dict(self):
        """Convert behavior to dictionary for API responses."""
        return {
            'behavior_id': self.behavior_id,
            'behavior': self.behavior,
            'group_id': self.group_id,
            'behavior_description': self.behavior_description,
            'behavior_source': self.behavior_source,
            'start_date': self.start_date,
            'end_date': self.end_date,
            'vertical': self.vertical,
            'vertical_evidence': self.vertical_evidence,
            'vertical_source': self.vertical_source,
            'horizontal': self.horizontal,
            'horizontal_evidence': self.horizontal_evidence,
            'horizontal_source': self.horizontal_source,
            'oblique': self.oblique,
            'oblique_evidence': self.oblique_evidence,
            'oblique_source': self.oblique_source,
            'domains': self.domains,
            'domains_evidence': self.domains_evidence,
            'domains_source': self.domains_source,
            'anth_effects': self.anth_effects,
            'anth_source': self.anth_source
        } 