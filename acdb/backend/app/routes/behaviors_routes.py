from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.behaviors import Behavior

bp = Blueprint('behaviors', __name__, url_prefix='/api/behaviors')

@bp.route('/', methods=['GET'])
def get_all_behaviors():
    """Get all behaviors."""
    behaviors = Behavior.query.all()
    return jsonify([b.to_dict() for b in behaviors])

@bp.route('/<int:behavior_id>', methods=['GET'])
def get_behavior(behavior_id):
    """Get a specific behavior by ID."""
    behavior = Behavior.query.get_or_404(behavior_id)
    return jsonify(behavior.to_dict())

@bp.route('/', methods=['POST'])
def create_behavior():
    """Create a new behavior."""
    data = request.json
    behavior = Behavior(**data)
    db.session.add(behavior)
    db.session.commit()
    return jsonify(behavior.to_dict()), 201

@bp.route('/<int:behavior_id>', methods=['PUT'])
def update_behavior(behavior_id):
    """Update a behavior."""
    behavior = Behavior.query.get_or_404(behavior_id)
    data = request.json
    for key, value in data.items():
        setattr(behavior, key, value)
    db.session.commit()
    return jsonify(behavior.to_dict())

@bp.route('/<int:behavior_id>', methods=['DELETE'])
def delete_behavior(behavior_id):
    """Delete a behavior."""
    behavior = Behavior.query.get_or_404(behavior_id)
    db.session.delete(behavior)
    db.session.commit()
    return '', 204

@bp.route('/group/<int:group_id>', methods=['GET'])
def get_behaviors_by_group(group_id):
    """Get all behaviors for a specific group."""
    behaviors = Behavior.query.filter_by(group_id=group_id).all()
    return jsonify([b.to_dict() for b in behaviors])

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