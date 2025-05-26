from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.sources import Source

bp = Blueprint('sources', __name__, url_prefix='/api/sources')

@bp.route('/', methods=['GET'])
def get_all_sources():
    """Get all sources."""
    sources = Source.query.all()
    return jsonify([s.to_dict() for s in sources])

@bp.route('/<source_id>', methods=['GET'])
def get_source(source_id):
    """Get a specific source by ID."""
    source = Source.query.get_or_404(source_id)
    return jsonify(source.to_dict())

@bp.route('/', methods=['POST'])
def create_source():
    """Create a new source."""
    data = request.json
    source = Source(**data)
    db.session.add(source)
    db.session.commit()
    return jsonify(source.to_dict()), 201

@bp.route('/<source_id>', methods=['PUT'])
def update_source(source_id):
    """Update a source."""
    source = Source.query.get_or_404(source_id)
    data = request.json
    for key, value in data.items():
        setattr(source, key, value)
    db.session.commit()
    return jsonify(source.to_dict())

@bp.route('/<source_id>', methods=['DELETE'])
def delete_source(source_id):
    """Delete a source."""
    source = Source.query.get_or_404(source_id)
    db.session.delete(source)
    db.session.commit()
    return '', 204

@bp.route('/year/<int:year>', methods=['GET'])
def get_sources_by_year(year):
    """Get all sources from a specific year."""
    sources = Source.query.filter_by(year=year).all()
    return jsonify([s.to_dict() for s in sources])

@bp.route('/stats/year', methods=['GET'])
def get_year_stats():
    """Get statistics about sources by year."""
    stats = db.session.query(
        Source.year,
        db.func.count(Source.source_id).label('count')
    ).group_by(Source.year).all()
    
    return jsonify({str(stat[0]): stat[1] for stat in stats if stat[0]})

@bp.route('/stats/method', methods=['GET'])
def get_method_stats():
    """Get statistics about source methods."""
    stats = db.session.query(
        Source.methods,
        db.func.count(Source.source_id).label('count')
    ).group_by(Source.methods).all()
    
    return jsonify({stat[0]: stat[1] for stat in stats if stat[0]})

@bp.route('/search', methods=['GET'])
def search_sources():
    """Search sources by title or authors."""
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    
    sources = Source.query.filter(
        db.or_(
            Source.title.ilike(f'%{query}%'),
            Source.authors.ilike(f'%{query}%')
        )
    ).all()
    
    return jsonify([s.to_dict() for s in sources]) 