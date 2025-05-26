from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.behaviors import Behavior
from acdb.backend.app.validation import validate_behavior_data
from acdb.backend.app.errors import NotFoundError, ValidationError, DatabaseError

bp = Blueprint('behaviors', __name__, url_prefix='/api/behaviors')

@bp.route('/', methods=['GET'])
def get_all_behaviors():
    """Get all behaviors."""
    try:
        behaviors = Behavior.query.all()
        return jsonify([b.to_dict() for b in behaviors])
    except Exception as e:
        raise DatabaseError("Failed to retrieve behaviors") from e

@bp.route('/<int:behavior_id>', methods=['GET'])
def get_behavior(behavior_id):
    """Get a specific behavior by ID."""
    behavior = Behavior.query.get(behavior_id)
    if not behavior:
        raise NotFoundError(f"Behavior with ID {behavior_id} not found")
    return jsonify(behavior.to_dict())

@bp.route('/', methods=['POST'])
def create_behavior():
    """Create a new behavior."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.json
    validate_behavior_data(data)
    
    try:
        behavior = Behavior(**data)
        db.session.add(behavior)
        db.session.commit()
        return jsonify(behavior.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to create behavior") from e

@bp.route('/<int:behavior_id>', methods=['PUT'])
def update_behavior(behavior_id):
    """Update a behavior."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    behavior = Behavior.query.get(behavior_id)
    if not behavior:
        raise NotFoundError(f"Behavior with ID {behavior_id} not found")
    
    data = request.json
    validate_behavior_data(data)
    
    try:
        for key, value in data.items():
            setattr(behavior, key, value)
        db.session.commit()
        return jsonify(behavior.to_dict())
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to update behavior") from e

@bp.route('/<int:behavior_id>', methods=['DELETE'])
def delete_behavior(behavior_id):
    """Delete a behavior."""
    behavior = Behavior.query.get(behavior_id)
    if not behavior:
        raise NotFoundError(f"Behavior with ID {behavior_id} not found")
    
    try:
        db.session.delete(behavior)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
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
    """Get statistics about vertical behaviors."""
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
    """Get statistics about horizontal behaviors."""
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
    """Get statistics about behavior transmission types."""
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
    """Get statistics about behavior domains."""
    stats = db.session.query(
        Behavior.domains,
        db.func.count(Behavior.behavior_id).label('count')
    ).group_by(Behavior.domains).all()
    
    return jsonify({stat[0]: stat[1] for stat in stats if stat[0]})

@bp.route('/search', methods=['GET'])
def search_behaviors():
    """Search behaviors by description."""
    query = request.args.get('q', '')
    if not query:
        return jsonify([])
    
    behaviors = Behavior.query.filter(
        Behavior.behavior_description.ilike(f'%{query}%')
    ).all()
    
    return jsonify([b.to_dict() for b in behaviors])

@bp.route('/timeline', methods=['GET'])
def get_behavior_timeline():
    """Get a timeline of behaviors based on start and end dates."""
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