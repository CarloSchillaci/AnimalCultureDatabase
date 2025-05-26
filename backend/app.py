from flask import Flask, jsonify, request
from flask_sqlalchemy import SQLAlchemy
import os

# Initialize Flask app
app = Flask(__name__)

# Configure SQLAlchemy
# Construct the absolute path to the database file
# The database is in the data/ directory, which is a sibling to the backend/ directory
# So, from app.py (in backend/), we go one level up (../) and then into data/
current_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(current_dir, '..', 'data', 'acdb.sqlite')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy with the Flask app
db = SQLAlchemy(app)

# Import models after db is initialized to avoid circular imports with models.py needing db
# However, our models.py defines Base, not using db directly for model definitions.
# So, we can import them here.
from backend.models import Base, Source, Species, Group, Behavior # Base might not be needed here directly

# Helper function to convert SQLAlchemy model instance to dictionary
def model_to_dict(model_instance):
    return {c.name: getattr(model_instance, c.name) for c in model_instance.__table__.columns}

# A simple test route
@app.route('/')
def home():
    return jsonify({"message": "Welcome to the Animal Culture Database API!"})

# --- Species Endpoints ---
@app.route('/species', methods=['GET'])
def get_all_species():
    try:
        species_list = Species.query.all()
        return jsonify([model_to_dict(s) for s in species_list]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/species', methods=['POST'])
def add_species():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400
    
    # Basic validation (can be expanded based on model constraints)
    required_fields = ['species_id', 'common_name', 'canonical_name'] # Adjust as per your model
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({"error": f"Missing required field: {field}"}), 400

    try:
        new_species = Species(**data)
        db.session.add(new_species)
        db.session.commit()
        return jsonify(model_to_dict(new_species)), 201
    except Exception as e: # Catch more specific exceptions like IntegrityError for duplicates
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/species/<string:species_id>', methods=['GET'])
def get_species_by_id(species_id):
    try:
        species = Species.query.get(species_id)
        if species:
            return jsonify(model_to_dict(species)), 200
        else:
            return jsonify({"error": "Species not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/species/<string:species_id>', methods=['PUT'])
def update_species(species_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    try:
        species = Species.query.get(species_id)
        if not species:
            return jsonify({"error": "Species not found"}), 404

        for key, value in data.items():
            if hasattr(species, key):
                setattr(species, key, value)
            # else: # Optional: handle unexpected fields
            #     print(f"Warning: Field {key} not in Species model")
        
        db.session.commit()
        return jsonify(model_to_dict(species)), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/species/<string:species_id>', methods=['DELETE'])
def delete_species(species_id):
    try:
        species = Species.query.get(species_id)
        if not species:
            return jsonify({"error": "Species not found"}), 404
        
        # Check for related groups before deleting
        if species.groups:
            return jsonify({"error": "Cannot delete species with associated groups. Delete groups first."}), 409 # Conflict

        db.session.delete(species)
        db.session.commit()
        return jsonify({"message": "Species deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

# --- End Species Endpoints ---

# --- Group Endpoints ---
@app.route('/groups', methods=['GET'])
def get_all_groups():
    try:
        group_list = Group.query.all()
        return jsonify([model_to_dict(g) for g in group_list]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/groups', methods=['POST'])
def add_group():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    required_fields = ['species_id', 'group_name'] # group_id is auto-incrementing PK
    for field in required_fields:
        if field not in data or not data[field]:
            return jsonify({"error": f"Missing required field: {field}"}), 400
    
    # Check if species_id exists
    if not Species.query.get(data['species_id']):
        return jsonify({"error": f"Species with id {data['species_id']} not found."}), 404

    try:
        new_group = Group(**data)
        db.session.add(new_group)
        db.session.commit()
        return jsonify(model_to_dict(new_group)), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/groups/<int:group_id>', methods=['GET'])
def get_group_by_id(group_id):
    try:
        group = Group.query.get(group_id)
        if group:
            return jsonify(model_to_dict(group)), 200
        else:
            return jsonify({"error": "Group not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/groups/<int:group_id>', methods=['PUT'])
def update_group(group_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    try:
        group = Group.query.get(group_id)
        if not group:
            return jsonify({"error": "Group not found"}), 404

        # If species_id is being updated, check if the new one exists
        if 'species_id' in data and data['species_id'] != group.species_id:
            if not Species.query.get(data['species_id']):
                return jsonify({"error": f"Species with id {data['species_id']} not found for update."}), 404

        for key, value in data.items():
            if hasattr(group, key):
                setattr(group, key, value)
        
        db.session.commit()
        return jsonify(model_to_dict(group)), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/groups/<int:group_id>', methods=['DELETE'])
def delete_group(group_id):
    try:
        group = Group.query.get(group_id)
        if not group:
            return jsonify({"error": "Group not found"}), 404
        
        # Check for related behaviors before deleting
        if group.behaviors:
            return jsonify({"error": "Cannot delete group with associated behaviors. Delete behaviors first."}), 409

        db.session.delete(group)
        db.session.commit()
        return jsonify({"message": "Group deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/species/<string:species_id>/groups', methods=['GET'])
def get_groups_for_species(species_id):
    try:
        species = Species.query.get(species_id)
        if not species:
            return jsonify({"error": "Species not found"}), 404
        
        groups = species.groups # Uses the relationship
        return jsonify([model_to_dict(g) for g in groups]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- End Group Endpoints ---

# --- Behavior Endpoints ---
@app.route('/behaviors', methods=['GET'])
def get_all_behaviors():
    try:
        behavior_list = Behavior.query.all()
        return jsonify([model_to_dict(b) for b in behavior_list]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/behaviors', methods=['POST'])
def add_behavior():
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    required_fields = ['behavior_name', 'group_id'] # behavior_id is auto-incrementing PK
    for field in required_fields:
        if field not in data or (data[field] is None and field != 'group_id'): # group_id can be None if not provided initially and auto-generated or from CSV
             if field == 'group_id' and ('group_id' not in data or data['group_id'] is None):
                 pass # Allow group_id to be none if it's an int and optional
             elif not data[field]:
                return jsonify({"error": f"Missing required field: {field}"}), 400

    if 'group_id' in data and data['group_id'] is not None:
        if not Group.query.get(data['group_id']):
            return jsonify({"error": f"Group with id {data['group_id']} not found."}), 404
    else: # If group_id is not provided or is None, it's problematic as it's a FK
        # Depending on DB schema, group_id might be nullable or not.
        # For this setup, let's assume group_id is required for a new behavior entry via API.
        # If it were truly optional and auto-generated in some other way, this logic would change.
        return jsonify({"error": "Missing required field: group_id"}), 400

    try:
        new_behavior = Behavior(**data)
        db.session.add(new_behavior)
        db.session.commit()
        return jsonify(model_to_dict(new_behavior)), 201
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/behaviors/<int:behavior_id>', methods=['GET'])
def get_behavior_by_id(behavior_id):
    try:
        behavior = Behavior.query.get(behavior_id)
        if behavior:
            return jsonify(model_to_dict(behavior)), 200
        else:
            return jsonify({"error": "Behavior not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/behaviors/<int:behavior_id>', methods=['PUT'])
def update_behavior(behavior_id):
    data = request.get_json()
    if not data:
        return jsonify({"error": "No input data provided"}), 400

    try:
        behavior = Behavior.query.get(behavior_id)
        if not behavior:
            return jsonify({"error": "Behavior not found"}), 404

        if 'group_id' in data and data['group_id'] != behavior.group_id:
            if data['group_id'] is not None and not Group.query.get(data['group_id']):
                return jsonify({"error": f"Group with id {data['group_id']} not found for update."}), 404
            # If data['group_id'] is None, it depends on whether the FK is nullable.
            # Assuming group_id is required for Behavior, so setting it to None might be an issue
            # unless the DB schema allows it.

        for key, value in data.items():
            if hasattr(behavior, key):
                setattr(behavior, key, value)
        
        db.session.commit()
        return jsonify(model_to_dict(behavior)), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/behaviors/<int:behavior_id>', methods=['DELETE'])
def delete_behavior(behavior_id):
    try:
        behavior = Behavior.query.get(behavior_id)
        if not behavior:
            return jsonify({"error": "Behavior not found"}), 404
        
        db.session.delete(behavior) # Behaviors don't have child tables that would block deletion in this schema
        db.session.commit()
        return jsonify({"message": "Behavior deleted successfully"}), 200
    except Exception as e:
        db.session.rollback()
        return jsonify({"error": str(e)}), 500

@app.route('/groups/<int:group_id>/behaviors', methods=['GET'])
def get_behaviors_for_group(group_id):
    try:
        group = Group.query.get(group_id)
        if not group:
            return jsonify({"error": "Group not found"}), 404
        
        behaviors = group.behaviors # Uses the relationship
        return jsonify([model_to_dict(b) for b in behaviors]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- End Behavior Endpoints ---

# --- Source Endpoints (Bonus) ---
@app.route('/sources', methods=['GET'])
def get_all_sources():
    try:
        source_list = Source.query.all()
        return jsonify([model_to_dict(s) for s in source_list]), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/sources/<string:source_id>', methods=['GET'])
def get_source_by_id(source_id):
    try:
        source = Source.query.get(source_id)
        if source:
            return jsonify(model_to_dict(source)), 200
        else:
            return jsonify({"error": "Source not found"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- End Source Endpoints ---

# --- Search Endpoints (Bonus) ---
@app.route('/search/species', methods=['GET'])
def search_species_by_name():
    name_query = request.args.get('name')
    if not name_query:
        return jsonify({"error": "Missing 'name' query parameter"}), 400
    try:
        # Using ilike for case-insensitive partial match
        species_results = Species.query.filter(
            (Species.common_name.ilike(f'%{name_query}%')) |
            (Species.canonical_name.ilike(f'%{name_query}%'))
        ).all()
        if species_results:
            return jsonify([model_to_dict(s) for s in species_results]), 200
        else:
            return jsonify({"message": "No species found matching the query"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route('/search/behaviors', methods=['GET'])
def search_behaviors_by_description():
    desc_query = request.args.get('description')
    if not desc_query:
        return jsonify({"error": "Missing 'description' query parameter"}), 400
    try:
        behavior_results = Behavior.query.filter(
            Behavior.behavior_description.ilike(f'%{desc_query}%')
        ).all()
        if behavior_results:
            return jsonify([model_to_dict(b) for b in behavior_results]), 200
        else:
            return jsonify({"message": "No behaviors found matching the description query"}), 404
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# --- End Search Endpoints ---

if __name__ == '__main__':
    # Ensure the database file exists. If not, prompt to run database_setup.py.
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}.")
        print("Please run backend/database_setup.py first to initialize the database.")
    else:
        app.run(debug=True) 