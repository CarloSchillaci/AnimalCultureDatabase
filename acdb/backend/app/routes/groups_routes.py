from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.groups import Group
from acdb.backend.app.validation import validate_group_data
from acdb.backend.app.errors import NotFoundError, ValidationError, DatabaseError

bp = Blueprint('groups', __name__, url_prefix='/api/groups')

@bp.route('/', methods=['GET'])
def get_all_groups():
    """Get all groups."""
    try:
        groups = Group.query.all()
        return jsonify([g.to_dict() for g in groups])
    except Exception as e:
        raise DatabaseError("Failed to retrieve groups") from e

@bp.route('/<int:group_id>', methods=['GET'])
def get_group(group_id):
    """Get a specific group by ID."""
    group = Group.query.get(group_id)
    if not group:
        raise NotFoundError(f"Group with ID {group_id} not found")
    return jsonify(group.to_dict())

@bp.route('/', methods=['POST'])
def create_group():
    """Create a new group."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.json
    validate_group_data(data)
    
    try:
        group = Group(**data)
        db.session.add(group)
        db.session.commit()
        return jsonify(group.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to create group") from e

@bp.route('/<int:group_id>', methods=['PUT'])
def update_group(group_id):
    """Update a group."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    group = Group.query.get(group_id)
    if not group:
        raise NotFoundError(f"Group with ID {group_id} not found")
    
    data = request.json
    validate_group_data(data)
    
    try:
        for key, value in data.items():
            setattr(group, key, value)
        db.session.commit()
        return jsonify(group.to_dict())
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to update group") from e

@bp.route('/<int:group_id>', methods=['DELETE'])
def delete_group(group_id):
    """Delete a group."""
    group = Group.query.get(group_id)
    if not group:
        raise NotFoundError(f"Group with ID {group_id} not found")
    
    try:
        db.session.delete(group)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to delete group") from e

@bp.route('/species/<species_id>', methods=['GET'])
def get_groups_by_species(species_id):
    """Get all groups for a specific species."""
    try:
        groups = Group.query.filter_by(species_id=species_id).all()
        return jsonify([g.to_dict() for g in groups])
    except Exception as e:
        raise DatabaseError(f"Failed to retrieve groups for species {species_id}") from e

@bp.route('/stats/size', methods=['GET'])
def get_size_stats():
    """Get statistics about group sizes."""
    stats = db.session.query(
        Group.size,
        db.func.count(Group.group_id).label('count')
    ).group_by(Group.size).all()
    
    return jsonify({str(stat[0]): stat[1] for stat in stats})

@bp.route('/stats/location', methods=['GET'])
def get_location_stats():
    """Get statistics about group locations."""
    stats = {
        'lat_min': db.session.query(db.func.min(Group.lat)).scalar(),
        'lat_max': db.session.query(db.func.max(Group.lat)).scalar(),
        'long_min': db.session.query(db.func.min(Group.long)).scalar(),
        'long_max': db.session.query(db.func.max(Group.long)).scalar(),
        'total_groups': db.session.query(db.func.count(Group.group_id)).scalar()
    }
    return jsonify(stats) 