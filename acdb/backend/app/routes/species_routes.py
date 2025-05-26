from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.species import Species
from acdb.backend.app.validation import validate_species_data
from acdb.backend.app.errors import NotFoundError, ValidationError

bp = Blueprint('species', __name__, url_prefix='/api/species')

@bp.route('/', methods=['GET'])
def get_all_species():
    """Get all species."""
    try:
        species = Species.query.all()
        return jsonify([s.to_dict() for s in species])
    except Exception as e:
        raise DatabaseError("Failed to retrieve species") from e

@bp.route('/<species_id>', methods=['GET'])
def get_species(species_id):
    """Get a specific species by ID."""
    species = Species.query.get(species_id)
    if not species:
        raise NotFoundError(f"Species with ID {species_id} not found")
    return jsonify(species.to_dict())

@bp.route('/', methods=['POST'])
def create_species():
    """Create a new species."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    data = request.json
    validate_species_data(data)
    
    try:
        species = Species(**data)
        db.session.add(species)
        db.session.commit()
        return jsonify(species.to_dict()), 201
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to create species") from e

@bp.route('/<species_id>', methods=['PUT'])
def update_species(species_id):
    """Update a species."""
    if not request.is_json:
        raise ValidationError("Request must be JSON")
    
    species = Species.query.get(species_id)
    if not species:
        raise NotFoundError(f"Species with ID {species_id} not found")
    
    data = request.json
    validate_species_data(data)
    
    try:
        for key, value in data.items():
            setattr(species, key, value)
        db.session.commit()
        return jsonify(species.to_dict())
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to update species") from e

@bp.route('/<species_id>', methods=['DELETE'])
def delete_species(species_id):
    """Delete a species."""
    species = Species.query.get(species_id)
    if not species:
        raise NotFoundError(f"Species with ID {species_id} not found")
    
    try:
        db.session.delete(species)
        db.session.commit()
        return '', 204
    except Exception as e:
        db.session.rollback()
        raise DatabaseError("Failed to delete species") from e

@bp.route('/class/<class_name>', methods=['GET'])
def get_species_by_class(class_name):
    """Get all species of a specific class."""
    try:
        species = Species.query.filter_by(Class=class_name).all()
        return jsonify([s.to_dict() for s in species])
    except Exception as e:
        raise DatabaseError(f"Failed to retrieve species of class {class_name}") from e

@bp.route('/family/<family_name>', methods=['GET'])
def get_species_by_family(family_name):
    """Get all species of a specific family."""
    try:
        species = Species.query.filter_by(Family=family_name).all()
        return jsonify([s.to_dict() for s in species])
    except Exception as e:
        raise DatabaseError(f"Failed to retrieve species of family {family_name}") from e

@bp.route('/stats/class', methods=['GET'])
def get_class_stats():
    """Get statistics about species distribution across classes."""
    try:
        stats = db.session.query(
            Species.Class,
            db.func.count(Species.species_id).label('count')
        ).group_by(Species.Class).all()
        
        return jsonify({stat[0]: stat[1] for stat in stats})
    except Exception as e:
        raise DatabaseError("Failed to retrieve class statistics") from e 