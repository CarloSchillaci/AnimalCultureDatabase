from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.species import Species

bp = Blueprint('species', __name__, url_prefix='/api/species')

@bp.route('/', methods=['GET'])
def get_all_species():
    """Get all species."""
    species = Species.query.all()
    return jsonify([s.to_dict() for s in species])

@bp.route('/<species_id>', methods=['GET'])
def get_species(species_id):
    """Get a specific species by ID."""
    species = Species.query.get_or_404(species_id)
    return jsonify(species.to_dict())

@bp.route('/', methods=['POST'])
def create_species():
    """Create a new species."""
    data = request.json
    species = Species(**data)
    db.session.add(species)
    db.session.commit()
    return jsonify(species.to_dict()), 201

@bp.route('/<species_id>', methods=['PUT'])
def update_species(species_id):
    """Update a species."""
    species = Species.query.get_or_404(species_id)
    data = request.json
    for key, value in data.items():
        setattr(species, key, value)
    db.session.commit()
    return jsonify(species.to_dict())

@bp.route('/<species_id>', methods=['DELETE'])
def delete_species(species_id):
    """Delete a species."""
    species = Species.query.get_or_404(species_id)
    db.session.delete(species)
    db.session.commit()
    return '', 204

@bp.route('/class/<class_name>', methods=['GET'])
def get_species_by_class(class_name):
    """Get all species of a specific class."""
    species = Species.query.filter_by(Class=class_name).all()
    return jsonify([s.to_dict() for s in species])

@bp.route('/family/<family_name>', methods=['GET'])
def get_species_by_family(family_name):
    """Get all species of a specific family."""
    species = Species.query.filter_by(Family=family_name).all()
    return jsonify([s.to_dict() for s in species])

@bp.route('/stats/class', methods=['GET'])
def get_class_stats():
    """Get statistics about species distribution across classes."""
    stats = db.session.query(
        Species.Class,
        db.func.count(Species.species_id).label('count')
    ).group_by(Species.Class).all()
    
    return jsonify({stat[0]: stat[1] for stat in stats}) 