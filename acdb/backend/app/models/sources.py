from acdb.backend.app import db

class Source(db.Model):
    __tablename__ = 'sources'

    source_id = db.Column(db.String, primary_key=True)
    title = db.Column(db.String)
    year = db.Column(db.Integer)
    authors = db.Column(db.String)
    doi = db.Column(db.String)
    methods = db.Column(db.String)

    def __repr__(self):
        return f'<Source {self.title}>'

    def to_dict(self):
        return {
            'source_id': self.source_id,
            'title': self.title,
            'year': self.year,
            'authors': self.authors,
            'doi': self.doi,
            'methods': self.methods
        } 