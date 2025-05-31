from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.behaviors import Behavior
from acdb.backend.app.validation import validate_behavior_data
from acdb.backend.app.errors import NotFoundError, ValidationError, DatabaseError
from flask_restx import Resource, reqparse, marshal
from acdb.backend.app.api import api, behavior_model, error_model
from acdb.backend.app.db_utils import get_or_404, session_scope
from sqlalchemy import select, func
import logging
from sqlalchemy.exc import IntegrityError

bp = Blueprint('behaviors', __name__)

ns = api.namespace('behaviors', description='Behavior operations')

# Setup pagination and filtering options
parser = reqparse.RequestParser()
parser.add_argument('page', type=int, default=1, help='Page number')
parser.add_argument('per_page', type=int, default=10, help='Items per page')
parser.add_argument('behavior_type', help='Filter by behavior type')
parser.add_argument('start_date_from', type=int, help='Filter by start date (from)')
parser.add_argument('start_date_to', type=int, help='Filter by start date (to)')

@ns.route('/')
class BehaviorList(Resource):
    @ns.doc('list_behaviors')
    @ns.expect(parser)
    @ns.marshal_list_with(behavior_model)
    def get(self):
        """Get all behaviors with pagination and filtering."""
        try:
            args = parser.parse_args()
            page = args['page']
            per_page = min(args['per_page'], 100)  # Cap max items per page at 100
            
            # Build query with filters
            base_query = select(Behavior)
            if args['behavior_type']:
                base_query = base_query.where(Behavior.behavior.ilike(f"%{args['behavior_type']}%"))
            if args['start_date_from']:
                base_query = base_query.where(Behavior.start_date >= args['start_date_from'])
            if args['start_date_to']:
                base_query = base_query.where(Behavior.start_date <= args['start_date_to'])
            
            with session_scope() as session:
                try:
                    # Get total count for pagination
                    count_query = select(func.count()).select_from(base_query.subquery())
                    total = session.execute(count_query).scalar()
                    
                    # Get page of results
                    paginated_query = base_query.offset((page - 1) * per_page).limit(per_page)
                    behaviors = session.execute(paginated_query).scalars().all()
                    
                    # Return results with pagination headers
                    response_data = [b.to_dict() for b in behaviors]
                    headers = {
                        'X-Total-Count': str(total),
                        'X-Page': str(page),
                        'X-Per-Page': str(per_page),
                        'X-Total-Pages': str((total + per_page - 1) // per_page)
                    }
                    return response_data, 200, headers
                except Exception as e:
                    logging.error(f"Error in pagination: {str(e)}")
                    raise
        except Exception as e:
            logging.error(f"Error in get_behaviors: {str(e)}")
            raise DatabaseError("Failed to retrieve behaviors") from e

    @ns.doc('create_behavior')
    @ns.expect(behavior_model)
    @ns.response(400, 'Validation Error', error_model)
    def post(self):
        """Create a new behavior."""
        # Validate request format and required fields
        if not request.is_json:
            return {"message": "Request must be JSON"}, 400
        
        data = request.json
        required_fields = ['behavior_id', 'behavior', 'group_id', 'behavior_description', 'behavior_source']
        missing_fields = [field for field in required_fields if field not in data]
        if missing_fields:
            return {"message": f"Missing required fields: {', '.join(missing_fields)}"}, 400
        
        try:
            # Create and save behavior
            behavior = Behavior(**data)
            with session_scope() as session:
                session.add(behavior)
                session.flush()  # Get ID before commit
                return {"message": "Behavior created successfully", **behavior.to_dict()}, 201
        except IntegrityError as e:
            # Handle foreign key violations
            logging.error(f"Error in create_behavior: {str(e)}")
            return {"message": "Failed to create behavior: foreign key constraint violation"}, 400
        except Exception as e:
            logging.error(f"Error in create_behavior: {str(e)}")
            raise DatabaseError("Failed to create behavior") from e

@ns.route('/<int:behavior_id>')
@ns.param('behavior_id', 'The behavior identifier')
class BehaviorItem(Resource):
    @ns.doc('get_behavior')
    @ns.response(404, 'Behavior not found', error_model)
    def get(self, behavior_id):
        """Get a specific behavior by ID."""
        try:
            with session_scope() as session:
                behavior = session.get(Behavior, behavior_id)
                if not behavior:
                    return {'message': f'Behavior with ID {behavior_id} not found'}, 404
                result = behavior.to_dict()
                return marshal(result, behavior_model)
        except Exception as e:
            logging.error(f"Error in get_behavior: {str(e)}")
            raise DatabaseError("Failed to retrieve behavior") from e

    @ns.doc('update_behavior')
    @ns.expect(behavior_model)
    @ns.marshal_with(behavior_model)
    @ns.response(404, 'Behavior not found', error_model)
    @ns.response(400, 'Validation Error', error_model)
    def put(self, behavior_id):
        """Update a behavior."""
        # Validate request
        if not request.is_json:
            raise ValidationError("Request must be JSON")
        
        data = request.json
        validate_behavior_data(data)
        
        try:
            with session_scope() as session:
                # Update behavior fields
                behavior = session.get(Behavior, behavior_id)
                if not behavior:
                    return {'message': f'Behavior with ID {behavior_id} not found'}, 404
                
                for key, value in data.items():
                    setattr(behavior, key, value)
                session.flush()
                result = behavior.to_dict()
                return result
        except Exception as e:
            logging.error(f"Error in update_behavior: {str(e)}")
            raise DatabaseError("Failed to update behavior") from e

    @ns.doc('delete_behavior')
    @ns.response(204, 'Behavior deleted')
    @ns.response(404, 'Behavior not found', error_model)
    def delete(self, behavior_id):
        """Delete a behavior."""
        try:
            with session_scope() as session:
                behavior = session.get(Behavior, behavior_id)
                if not behavior:
                    return {'message': f'Behavior with ID {behavior_id} not found'}, 404
                session.delete(behavior)
                return '', 204
        except Exception as e:
            logging.error(f"Error in delete_behavior: {str(e)}")
            raise DatabaseError("Failed to delete behavior") from e

@bp.route('/group/<int:group_id>', methods=['GET'])
def get_behaviors_by_group(group_id):
    """Get all behaviors for a specific group."""
    try:
        behaviors = Behavior.query.filter_by(group_id=group_id).all()
        return jsonify([b.to_dict() for b in behaviors])
    except Exception as e:
        raise DatabaseError(f"Failed to retrieve behaviors for group {group_id}") from e

@bp.route('/stats/vertical', methods=['GET'])
def get_vertical_stats():
    """Get count of vertical transmission behaviors."""
    try:
        stats = db.session.query(
            Behavior.vertical,
            db.func.count(Behavior.behavior_id).label('count')
        ).group_by(Behavior.vertical).all()
        
        return jsonify({str(stat[0]): stat[1] for stat in stats})
    except Exception as e:
        raise DatabaseError("Failed to retrieve vertical behavior statistics") from e

@bp.route('/stats/horizontal', methods=['GET'])
def get_horizontal_stats():
    """Get count of horizontal transmission behaviors."""
    try:
        stats = db.session.query(
            Behavior.horizontal,
            db.func.count(Behavior.behavior_id).label('count')
        ).group_by(Behavior.horizontal).all()
        
        return jsonify({str(stat[0]): stat[1] for stat in stats})
    except Exception as e:
        raise DatabaseError("Failed to retrieve horizontal behavior statistics") from e

@bp.route('/stats/transmission', methods=['GET'])
def get_transmission_stats():
    """Get counts for each transmission type."""
    stats = {
        'vertical': db.session.query(db.func.count(Behavior.behavior_id))
            .filter(Behavior.vertical.isnot(None)).scalar() or 0,
        'horizontal': db.session.query(db.func.count(Behavior.behavior_id))
            .filter(Behavior.horizontal.isnot(None)).scalar() or 0,
        'oblique': db.session.query(db.func.count(Behavior.behavior_id))
            .filter(Behavior.oblique.isnot(None)).scalar() or 0
    }
    return jsonify(stats)

@bp.route('/stats/domain', methods=['GET'])
def get_domain_stats():
    """Get behavior counts by domain."""
    stats = db.session.query(
        Behavior.domains,
        db.func.count(Behavior.behavior_id).label('count')
    ).group_by(Behavior.domains).all()
    
    return jsonify({stat[0]: stat[1] for stat in stats if stat[0]})

@bp.route('/search', methods=['GET'])
def search_behaviors():
    """Search behaviors by description or name."""
    query = request.args.get('q', '').strip()
    if not query:
        return jsonify([])  # Return empty list for empty query
    
    try:
        # Search in behavior name, description, and domains
        behaviors = Behavior.query.filter(
            db.or_(
                Behavior.behavior.ilike(f'%{query}%'),
                Behavior.behavior_description.ilike(f'%{query}%'),
                Behavior.domains.ilike(f'%{query}%')
            )
        ).all()
        
        return jsonify([b.to_dict() for b in behaviors])
    except Exception as e:
        logging.error(f"Error in search_behaviors: {str(e)}")
        raise DatabaseError("Failed to search behaviors") from e

@bp.route('/timeline', methods=['GET'])
def get_behavior_timeline():
    """Get behavior counts by year."""
    timeline = db.session.query(
        Behavior.start_date,
        db.func.count(Behavior.behavior_id).label('count')
    ).filter(
        Behavior.start_date.isnot(None)
    ).group_by(
        Behavior.start_date
    ).order_by(
        Behavior.start_date
    ).all()
    
    return jsonify([{
        'year': entry[0],
        'count': entry[1]
    } for entry in timeline])

@ns.route('/species/<species_id>')
@ns.param('species_id', 'The species identifier')
class BehaviorsBySpecies(Resource):
    @ns.doc('get_behaviors_by_species')
    @ns.marshal_list_with(behavior_model)
    def get(self, species_id):
        """Get all behaviors for a species."""
        try:
            behaviors = Behavior.query.filter_by(species_id=species_id).all()
            return [b.to_dict() for b in behaviors]
        except Exception as e:
            raise DatabaseError(f"Failed to retrieve behaviors for species {species_id}") from e

@ns.route('/search')
class BehaviorSearch(Resource):
    search_parser = reqparse.RequestParser()
    search_parser.add_argument('q', required=True, help='Search query')

    @ns.doc('search_behaviors')
    @ns.expect(search_parser)
    @ns.marshal_list_with(behavior_model)
    def get(self):
        """Search behaviors by description or name."""
        try:
            args = self.search_parser.parse_args()
            query = args['q'].strip()
            
            if not query:
                return []  # Return empty list for empty query
            
            with session_scope() as session:
                # Search in behavior name, description, and domains
                behaviors = session.query(Behavior).filter(
                    db.or_(
                        Behavior.behavior.ilike(f'%{query}%'),
                        Behavior.behavior_description.ilike(f'%{query}%'),
                        Behavior.domains.ilike(f'%{query}%')
                    )
                ).all()
                
                results = [b.to_dict() for b in behaviors]
                return results
        except Exception as e:
            logging.error(f"Error in search_behaviors: {str(e)}")
            raise DatabaseError("Failed to search behaviors") from e

@bp.route('/', methods=['POST'])
def post():
    """Create a new behavior."""
    data = request.get_json()
    behavior = Behavior(**data)
    session = db.session

    try:
        session.add(behavior)
        session.flush()  # Get ID before commit
        session.commit()
        return jsonify(behavior.to_dict()), 201
    except IntegrityError as e:
        session.rollback()
        logging.error(f"Error in create_behavior: {str(e)}")
        return jsonify({"message": "Failed to create behavior: integrity error"}), 400
    except Exception as e:
        session.rollback()
        logging.error(f"Error in create_behavior: {str(e)}")
        raise DatabaseError("Failed to create behavior") from e