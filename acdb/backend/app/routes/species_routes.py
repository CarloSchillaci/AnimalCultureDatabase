from flask import request, Blueprint, current_app
from flask_restx import Resource
from sqlalchemy.exc import IntegrityError
from acdb.backend.app import db
from acdb.backend.app.models.species import Species
from acdb.backend.app.validation import validate_species_data
from acdb.backend.app.errors import NotFoundError, ValidationError, DatabaseError, ConflictError
from acdb.backend.app.api import api, species_model, error_model

bp = Blueprint('species', __name__)
ns = api.namespace('species', description='Species operations')

@ns.route('/')
class SpeciesList(Resource):
    @ns.doc('list_species')
    @ns.marshal_list_with(species_model)
    def get(self):
        """Get all species."""
        try:
            species = Species.query.all()
            return [s.to_dict() for s in species]
        except Exception as e:
            raise DatabaseError("Failed to retrieve species") from e

    @ns.doc('create_species')
    @ns.expect(species_model)
    @ns.marshal_with(species_model, code=201)
    @ns.response(400, 'Validation Error', error_model)
    def post(self):
        """Create a new species."""
        if not request.is_json:
            raise ValidationError("Request must be JSON")
        
        data = request.json
        validate_species_data(data)
        
        try:
            species = Species(**data)
            db.session.add(species)
            db.session.commit()
            return species.to_dict(), 201
        except IntegrityError as e:
            db.session.rollback()
            if 'UNIQUE constraint failed' in str(e.orig) or 'Duplicate entry' in str(e.orig).lower():
                raise ConflictError("Species with this canonical_id already exists") from e
            raise DatabaseError("Failed to create species due to a database integrity issue") from e
        except Exception as e:
            db.session.rollback()
            current_app.logger.error(f"Error creating species: {e}")
            raise DatabaseError("Failed to create species") from e

@ns.route('/<int:species_id>')
@ns.param('species_id', 'The species identifier (numeric)')
class SpeciesItem(Resource):
    @ns.doc('get_species')
    @ns.marshal_with(species_model)
    @ns.response(404, 'Species not found', error_model)
    def get(self, species_id):
        """Get a specific species by ID."""
        species = Species.query.get(species_id)
        if not species:
            raise NotFoundError(f"Species with ID {species_id} not found")
        return species.to_dict()

    @ns.doc('update_species')
    @ns.expect(species_model)
    @ns.marshal_with(species_model)
    @ns.response(404, 'Species not found', error_model)
    @ns.response(400, 'Validation Error', error_model)
    def put(self, species_id):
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
            return species.to_dict()
        except Exception as e:
            db.session.rollback()
            raise DatabaseError("Failed to update species") from e

    @ns.doc('delete_species')
    @ns.response(204, 'Species deleted')
    @ns.response(404, 'Species not found', error_model)
    def delete(self, species_id):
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

@ns.route('/canonical/<canonical_id>')
@ns.param('canonical_id', 'The canonical species identifier (e.g. Berardius_bairdii)')
class SpeciesByCanonicalID(Resource):
    @ns.doc('get_species_by_canonical_id')
    @ns.marshal_with(species_model)
    @ns.response(404, 'Species not found', error_model)
    def get(self, canonical_id):
        """Get a specific species by its canonical ID."""
        species = Species.query.filter_by(canonical_id=canonical_id).first()
        if not species:
            raise NotFoundError(f"Species with canonical ID {canonical_id} not found")
        return species.to_dict()

@ns.route('/class/<class_name>')
@ns.param('class_name', 'The taxonomic class name')
class SpeciesByClass(Resource):
    @ns.doc('get_species_by_class')
    @ns.marshal_list_with(species_model)
    def get(self, class_name):
        """Get all species of a specific class."""
        try:
            species = Species.query.filter_by(Class=class_name).all()
            return [s.to_dict() for s in species]
        except Exception as e:
            raise DatabaseError(f"Failed to retrieve species of class {class_name}") from e

@ns.route('/family/<family_name>')
@ns.param('family_name', 'The taxonomic family name')
class SpeciesByFamily(Resource):
    @ns.doc('get_species_by_family')
    @ns.marshal_list_with(species_model)
    def get(self, family_name):
        """Get all species of a specific family."""
        try:
            species = Species.query.filter_by(Family=family_name).all()
            return [s.to_dict() for s in species]
        except Exception as e:
            raise DatabaseError(f"Failed to retrieve species of family {family_name}") from e

@ns.route('/stats/class')
class ClassStats(Resource):
    @ns.doc('get_class_stats')
    def get(self):
        """Get statistics about species distribution across classes."""
        try:
            stats = db.session.query(
                Species.Class,
                db.func.count(Species.id).label('count')
            ).group_by(Species.Class).all()
            
            return {stat[0]: stat[1] for stat in stats}
        except Exception as e:
            raise DatabaseError("Failed to retrieve class statistics") from e 