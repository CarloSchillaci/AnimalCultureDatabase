from flask import Blueprint, jsonify, request
from acdb.backend.app import db
from acdb.backend.app.models.groups import Group
from acdb.backend.app.validation import validate_group_data
from acdb.backend.app.errors import NotFoundError, ValidationError, DatabaseError
from flask_restx import Resource
from acdb.backend.app.api import api, group_model, error_model

bp = Blueprint('groups', __name__, url_prefix='/api/groups')

ns = api.namespace('groups', description='Group operations', path='/api/groups')

@ns.route('/')
class GroupList(Resource):
    @ns.doc('list_groups')
    @ns.marshal_list_with(group_model)
    def get(self):
        """Get all groups."""
        try:
            groups = Group.query.all()
            return [g.to_dict() for g in groups]
        except Exception as e:
            raise DatabaseError("Failed to retrieve groups") from e

    @ns.doc('create_group')
    @ns.expect(group_model)
    @ns.marshal_with(group_model, code=201)
    @ns.response(400, 'Validation Error', error_model)
    def post(self):
        """Create a new group."""
        if not request.is_json:
            raise ValidationError("Request must be JSON")
        
        data = request.json
        validate_group_data(data)
        
        try:
            group = Group(**data)
            db.session.add(group)
            db.session.commit()
            return group.to_dict(), 201
        except Exception as e:
            db.session.rollback()
            raise DatabaseError("Failed to create group") from e

@ns.route('/<int:group_id>')
@ns.param('group_id', 'The group identifier')
class GroupItem(Resource):
    @ns.doc('get_group')
    @ns.marshal_with(group_model)
    @ns.response(404, 'Group not found', error_model)
    def get(self, group_id):
        """Get a specific group by ID."""
        group = Group.query.get(group_id)
        if not group:
            raise NotFoundError(f"Group with ID {group_id} not found")
        return group.to_dict()

    @ns.doc('update_group')
    @ns.expect(group_model)
    @ns.marshal_with(group_model)
    @ns.response(404, 'Group not found', error_model)
    @ns.response(400, 'Validation Error', error_model)
    def put(self, group_id):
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
            return group.to_dict()
        except Exception as e:
            db.session.rollback()
            raise DatabaseError("Failed to update group") from e

    @ns.doc('delete_group')
    @ns.response(204, 'Group deleted')
    @ns.response(404, 'Group not found', error_model)
    def delete(self, group_id):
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

@ns.route('/species/<species_id>')
@ns.param('species_id', 'The species identifier')
class GroupsBySpecies(Resource):
    @ns.doc('get_groups_by_species')
    @ns.marshal_list_with(group_model)
    def get(self, species_id):
        """Get all groups for a specific species."""
        try:
            groups = Group.query.filter_by(species_id=species_id).all()
            return [g.to_dict() for g in groups]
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