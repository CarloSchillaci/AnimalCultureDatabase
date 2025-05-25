from .base import db

class Behavior(db.Model):
    __tablename__ = 'behaviors'

    behavior_id = db.Column(db.Integer, primary_key=True)
    behavior = db.Column(db.String)
    group_id = db.Column(db.Integer, db.ForeignKey('groups.group_id'))
    behavior_description = db.Column(db.String)
    behavior_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    start_date = db.Column(db.Integer)
    end_date = db.Column(db.Integer)
    vertical = db.Column(db.String)
    vertical_evidence = db.Column(db.String)
    vertical_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    horizontal = db.Column(db.String)
    horizontal_evidence = db.Column(db.String)
    horizontal_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    oblique = db.Column(db.String)
    oblique_evidence = db.Column(db.String)
    oblique_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    domains = db.Column(db.String)
    domains_evidence = db.Column(db.String)
    domains_source = db.Column(db.String, db.ForeignKey('sources.source_id'))
    anth_effects = db.Column(db.String)
    anth_source = db.Column(db.String, db.ForeignKey('sources.source_id'))

    def serialize(self):
        return {c.name: getattr(self, c.name) for c in self.__table__.columns}
