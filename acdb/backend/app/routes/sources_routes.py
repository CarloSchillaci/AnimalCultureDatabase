from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.sources import Source
from acdb.backend.app.validation import validate_source_data
from acdb.backend.app.errors import NotFoundError, ValidationError, DatabaseError
from flask_restx import Resource
from acdb.backend.app.api import api, source_model, error_model
from acdb.backend.app.db_utils import get_or_404, session_scope

bp = Blueprint('sources', __name__, url_prefix='/api/sources')

ns = api.namespace('sources', description='Source operations', path='/sources')

@ns.route('/')
class SourceList(Resource):
    @ns.doc('list_sources')
    @ns.marshal_list_with(source_model)
    def get(self):
        """Get all sources."""
        try:
            with session_scope() as session:
                sources = session.execute(db.select(Source)).scalars().all()
                return [s.to_dict() for s in sources]
        except Exception as e:
            raise DatabaseError("Failed to retrieve sources") from e

    @ns.doc('create_source')
    @ns.expect(source_model)
    @ns.marshal_with(source_model, code=201)
    @ns.response(400, 'Validation Error', error_model)
    def post(self):
        """Create a new source."""
        if not request.is_json:
            raise ValidationError("Request must be JSON")
        
        data = request.json
        validate_source_data(data)
        
        try:
            source = Source(**data)
            with session_scope() as session:
                session.add(source)
                session.flush()  # Flush to get the ID
                return source.to_dict(), 201
        except Exception as e:
            raise DatabaseError("Failed to create source") from e

@ns.route('/<source_id>')
@ns.param('source_id', 'The source identifier')
class SourceItem(Resource):
    @ns.doc('get_source')
    @ns.marshal_with(source_model)
    @ns.response(404, 'Source not found', error_model)
    def get(self, source_id):
        """Get a specific source by ID."""
        source = get_or_404(Source, source_id)
        if not source:
            raise NotFoundError(f"Source with ID {source_id} not found")
        return source.to_dict()

    @ns.doc('update_source')
    @ns.expect(source_model)
    @ns.marshal_with(source_model)
    @ns.response(404, 'Source not found', error_model)
    @ns.response(400, 'Validation Error', error_model)
    def put(self, source_id):
        """Update a source."""
        if not request.is_json:
            raise ValidationError("Request must be JSON")
        
        data = request.json
        validate_source_data(data)
        
        try:
            with session_scope() as session:
                source = session.get(Source, source_id)
                if not source:
                    raise NotFoundError(f"Source with ID {source_id} not found")
                
                for key, value in data.items():
                    setattr(source, key, value)
                session.flush()
                return source.to_dict()
        except Exception as e:
            raise DatabaseError("Failed to update source") from e

    @ns.doc('delete_source')
    @ns.response(204, 'Source deleted')
    @ns.response(404, 'Source not found', error_model)
    def delete(self, source_id):
        """Delete a source."""
        try:
            with session_scope() as session:
                source = session.get(Source, source_id)
                if not source:
                    raise NotFoundError(f"Source with ID {source_id} not found")
                session.delete(source)
                return '', 204
        except Exception as e:
            raise DatabaseError("Failed to delete source") from e

@ns.route('/year/<int:year>')
@ns.param('year', 'The publication year')
class SourcesByYear(Resource):
    @ns.doc('get_sources_by_year')
    @ns.marshal_list_with(source_model)
    def get(self, year):
        """Get all sources from a specific year."""
        try:
            sources = Source.query.filter_by(year=year).all()
            return [s.to_dict() for s in sources]
        except Exception as e:
            raise DatabaseError(f"Failed to retrieve sources for year {year}") from e

@bp.route('/stats/year', methods=['GET'])
def get_year_stats():
    """Get statistics about sources by year."""
    try:
        stats = db.session.query(
            Source.year,
            db.func.count(Source.source_id).label('count')
        ).group_by(Source.year).all()
        
        return jsonify({str(stat[0]): stat[1] for stat in stats})
    except Exception as e:
        raise DatabaseError("Failed to retrieve source year statistics") from e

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
    """Search sources by title or author."""
    query = request.args.get('q', '')
    if not query:
        raise ValidationError("Search query parameter 'q' is required")
    
    try:
        sources = Source.query.filter(
            db.or_(
                Source.title.ilike(f'%{query}%'),
                Source.authors.ilike(f'%{query}%')
            )
        ).all()
        return jsonify([s.to_dict() for s in sources])
    except Exception as e:
        raise DatabaseError("Failed to search sources") from e 