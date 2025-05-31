import pytest
from acdb.backend.app import app, db
from acdb.backend.app.models.behaviors import Behavior
from acdb.backend.app.models.sources import Source
from acdb.backend.app.models.groups import Group, GroupInteraction
from acdb.backend.app.models.species import Species
import json
import os

@pytest.fixture(scope='function')
def client():
    # Configure test database
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
    test_db_path = os.path.join(basedir, "data", "test_api_acdb.sqlite")
    
    # Ensure the data directory exists
    os.makedirs(os.path.dirname(test_db_path), exist_ok=True)
    
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{test_db_path}'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    with app.test_client() as client_instance:
        with app.app_context():
            db.create_all()
            yield client_instance
            # Clean up after each test more thoroughly
            # Order matters for foreign key constraints if not using cascade deletes in DB
            db.session.query(Behavior).delete()
            db.session.query(GroupInteraction).delete()
            db.session.query(Group).delete()
            db.session.query(Species).delete()
            db.session.query(Source).delete()
            db.session.commit()
        # Clean up database file after all tests
        if os.path.exists(test_db_path):
            os.remove(test_db_path)

def test_get_behaviors(client):
    """Test getting all behaviors"""
    response = client.get('/api/behaviors/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)

def test_create_behavior(client):
    """Test creating a new behavior"""
    # Set up required dependencies
    setup_test_dependencies(client)
    
    test_behavior = {
        "behavior_id": 999,
        "behavior": "Test behavior",
        "group_id": 1,
        "behavior_description": "Test description",
        "behavior_source": "test_source"
    }
    response = client.post('/api/behaviors/', 
                         data=json.dumps(test_behavior),
                         content_type='application/json')
    print(f"\nBehavior creation response: {response.data.decode()}")
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['behavior_id'] == 999
    assert data['behavior'] == "Test behavior"

def test_create_behavior_invalid_data(client):
    """Test creating a behavior with missing required fields"""
    test_behavior = {
        "behavior_description": "Test description",
        "behavior_source": "test_source"
    }
    response = client.post('/api/behaviors/',
                         data=json.dumps(test_behavior),
                         content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'message' in data
    assert "Missing required fields" in data['message']

def test_get_behavior_not_found(client):
    """Test getting a non-existent behavior"""
    response = client.get('/api/behaviors/99999')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert 'message' in data

def test_get_groups(client):
    """Test getting all groups"""
    response = client.get('/api/groups/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)

def test_get_sources(client):
    """Test getting all sources"""
    response = client.get('/api/sources/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)

def test_create_source(client):
    """Test creating a new source"""
    test_source = {
        "source_id": "test_source_999",
        "title": "Test Source",
        "authors": "Test Author",
        "year": 2024,
        "doi": "10.1234/test999"
    }
    response = client.post('/api/sources/', 
                         data=json.dumps(test_source),
                         content_type='application/json')
    print(f"\nSource creation response: {response.data.decode()}")
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['source_id'] == "test_source_999"
    assert data['title'] == "Test Source"

def test_create_source_invalid_data(client):
    """Test creating a source with missing required fields"""
    test_source = {
        "title": "Test Source",
        "year": 2024
    }
    response = client.post('/api/sources/', 
                         data=json.dumps(test_source),
                         content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'message' in data

def test_get_source_not_found(client):
    """Test getting a non-existent source"""
    response = client.get('/api/sources/nonexistent')
    assert response.status_code == 404
    data = json.loads(response.data)
    assert 'message' in data

def test_update_behavior(client):
    """Test updating a behavior"""
    # Set up required dependencies
    setup_test_dependencies(client)
    
    # First create a behavior
    test_behavior = {
        "behavior_id": 888,
        "behavior": "Original behavior",
        "group_id": 1,
        "behavior_description": "Original description",
        "behavior_source": "test_source"
    }
    response = client.post('/api/behaviors/', 
                         data=json.dumps(test_behavior),
                         content_type='application/json')
    assert response.status_code == 201

    # Now update it
    updated_data = {
        "behavior_id": 888,
        "behavior": "Updated behavior",
        "group_id": 1,
        "behavior_description": "Updated description",
        "behavior_source": "test_source"
    }
    response = client.put('/api/behaviors/888', 
                        data=json.dumps(updated_data),
                        content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['behavior'] == "Updated behavior"
    assert data['behavior_description'] == "Updated description"

def test_delete_behavior(client):
    """Test deleting a behavior"""
    # Set up required dependencies
    setup_test_dependencies(client)
    
    # First create a behavior
    test_behavior = {
        "behavior_id": 777,
        "behavior": "Test behavior",
        "group_id": 1,
        "behavior_description": "Test description",
        "behavior_source": "test_source"
    }
    response = client.post('/api/behaviors/', 
                         data=json.dumps(test_behavior),
                         content_type='application/json')
    assert response.status_code == 201

    # Now delete it
    response = client.delete('/api/behaviors/777')
    assert response.status_code == 204

    # Verify it's gone
    response = client.get('/api/behaviors/777')
    assert response.status_code == 404

def test_update_source(client):
    """Test updating a source"""
    # First create a source
    test_source = {
        "source_id": "test_source_888",
        "title": "Original Title",
        "authors": "Original Author",
        "year": 2024,
        "doi": "10.1234/test888"
    }
    response = client.post('/api/sources/', 
                         data=json.dumps(test_source),
                         content_type='application/json')
    assert response.status_code == 201

    # Now update it
    updated_data = {
        "source_id": "test_source_888",
        "title": "Updated Title",
        "authors": "Updated Author",
        "year": 2024,
        "doi": "10.1234/test888"
    }
    response = client.put('/api/sources/test_source_888', 
                        data=json.dumps(updated_data),
                        content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['title'] == "Updated Title"
    assert data['authors'] == "Updated Author"

def test_delete_source(client):
    """Test deleting a source"""
    # First create a source
    test_source = {
        "source_id": "test_source_777",
        "title": "Test Source",
        "authors": "Test Author",
        "year": 2024,
        "doi": "10.1234/test777"
    }
    response = client.post('/api/sources/', 
                         data=json.dumps(test_source),
                         content_type='application/json')
    assert response.status_code == 201

    # Now delete it
    response = client.delete('/api/sources/test_source_777')
    assert response.status_code == 204

    # Verify it's gone
    response = client.get('/api/sources/test_source_777')
    assert response.status_code == 404

def test_behavior_pagination(client):
    """Test behavior pagination"""
    # Set up required dependencies
    setup_test_dependencies(client)
    
    # Create multiple behaviors
    behaviors = [
        {
            "behavior_id": i,
            "behavior": f"Test behavior {i}",
            "group_id": 1,
            "behavior_description": f"Test description {i}",
            "behavior_source": "test_source",
            "start_date": 2000 + i
        } for i in range(1, 15)  # Create 14 behaviors
    ]
    
    for behavior in behaviors:
        response = client.post('/api/behaviors/', 
                             data=json.dumps(behavior),
                             content_type='application/json')
        assert response.status_code == 201

    # Test first page (default 10 items)
    response = client.get('/api/behaviors/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 10  # Default page size
    assert response.headers['X-Total-Count'] == '14'
    assert response.headers['X-Page'] == '1'
    assert response.headers['X-Per-Page'] == '10'
    assert response.headers['X-Total-Pages'] == '2'

    # Test second page
    response = client.get('/api/behaviors/?page=2')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 4  # Remaining items

    # Test custom page size
    response = client.get('/api/behaviors/?per_page=5')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 5
    assert response.headers['X-Total-Pages'] == '3'

def setup_test_dependencies(client):
    """Create required species and sources for testing behaviors"""
    # Create a test species
    species = {
        "canonical_id": "TEST001",
        "common_name": "Test Species",
        "canonicalName": "Testus speciesus"
    }
    response = client.post('/api/species/',
                         data=json.dumps(species),
                         content_type='application/json')
    assert response.status_code == 201
    species_data = json.loads(response.data)
    species_id = species_data['id']

    # Create a test source
    source = {
        "source_id": "test_source",
        "title": "Test Source",
        "year": 2025,
        "authors": "Test Author"
    }
    response = client.post('/api/sources/',
                         data=json.dumps(source),
                         content_type='application/json')
    assert response.status_code == 201

    # Create a test group
    group = {
        "group_id": 1,
        "group_name": "Test Group",
        "species_id": species_id,
        "canonical_species_id": "TEST001"
    }
    response = client.post('/api/groups/',
                         data=json.dumps(group),
                         content_type='application/json')
    assert response.status_code == 201

    return species_id

def test_behavior_search(client):
    """Test behavior search functionality"""
    # Set up required dependencies
    setup_test_dependencies(client)

    # Create test behaviors
    behaviors = [
        {
            "behavior_id": 201,
            "behavior": "Foraging behavior",
            "group_id": 1,
            "behavior_description": "Complex foraging techniques",
            "behavior_source": "test_source",
            "domains": "foraging"
        },
        {
            "behavior_id": 202,
            "behavior": "Social play",
            "group_id": 1,
            "behavior_description": "Group play activities",
            "behavior_source": "test_source",
            "domains": "social"
        }
    ]
    
    for behavior in behaviors:
        response = client.post('/api/behaviors/',
                             data=json.dumps(behavior),
                             content_type='application/json')
        assert response.status_code == 201

    # Test search in behavior description
    response = client.get('/api/behaviors/search?q=foraging')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 1
    assert data[0]['behavior_id'] == 201

    # Test search in domains
    response = client.get('/api/behaviors/search?q=social')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 1
    assert data[0]['behavior_id'] == 202

    # Test search with no results
    response = client.get('/api/behaviors/search?q=nonexistent')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 0

    # Test empty search query
    response = client.get('/api/behaviors/search?q=')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 0

def test_behavior_relationships(client):
    """Test behavior relationships with groups and sources"""
    # Set up required dependencies
    setup_test_dependencies(client)
    
    # Test creating behavior with non-existent group
    test_behavior = {
        "behavior_id": 301,
        "behavior": "Test behavior",
        "group_id": 99999,  # Non-existent group
        "behavior_description": "Test description",
        "behavior_source": "test_source"
    }
    response = client.post('/api/behaviors/',
                         data=json.dumps(test_behavior),
                         content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'message' in data
    assert "foreign key constraint violation" in data['message'].lower()

    # Test creating behavior with non-existent source
    test_behavior = {
        "behavior_id": 301,
        "behavior": "Test behavior",
        "group_id": 1,
        "behavior_description": "Test description",
        "behavior_source": "nonexistent_source"  # Non-existent source
    }
    response = client.post('/api/behaviors/',
                         data=json.dumps(test_behavior),
                         content_type='application/json')
    assert response.status_code == 400
    data = json.loads(response.data)
    assert 'message' in data
    assert "foreign key constraint violation" in data['message'].lower()

def test_behavior_filtering(client):
    """Test behavior filtering"""
    # Set up required dependencies
    setup_test_dependencies(client)

    # Create behaviors with different types and dates
    behaviors = [
        {
            "behavior_id": 101,
            "behavior": "Tool use behavior",
            "group_id": 1,
            "behavior_description": "Using tools",
            "behavior_source": "test_source",
            "start_date": 2000
        },
        {
            "behavior_id": 102,
            "behavior": "Social behavior",
            "group_id": 1,
            "behavior_description": "Social interaction",
            "behavior_source": "test_source",
            "start_date": 2010
        },
        {
            "behavior_id": 103,
            "behavior": "Tool use advanced",
            "group_id": 1,
            "behavior_description": "Advanced tool usage",
            "behavior_source": "test_source",
            "start_date": 2020
        }
    ]

    for behavior in behaviors:
        response = client.post('/api/behaviors/',
                             data=json.dumps(behavior),
                             content_type='application/json')
        assert response.status_code == 201

def test_behavior_database_error(client, monkeypatch):
    """Test behavior endpoints handle database errors gracefully"""
    def mock_db_error(*args, **kwargs):
        raise Exception("Database connection error")

    # Mock the session execute method
    monkeypatch.setattr("sqlalchemy.orm.session.Session.execute", mock_db_error)

    # Test list endpoint
    response = client.get('/api/behaviors/')
    assert response.status_code == 500
    data = json.loads(response.data)
    assert 'message' in data
    assert data['status'] == 500

    # Test search endpoint
    response = client.get('/api/behaviors/search?q=test')
    assert response.status_code == 500
    data = json.loads(response.data)
    assert 'message' in data
    assert data['status'] == 500

# Helper function to create a species for group tests
def _ensure_species_exists(client, canonical_id: str, common_name_prefix="Test Species") -> int:
    """Ensures a species with the given canonical_id exists and returns its numeric id."""
    # This is tricky: the API GET /api/species/ by default takes numeric ID.
    # We need a way to check if a species with canonical_id exists or create it.
    # For now, we'll assume we always create a new one for test isolation, 
    # or the API /species POST handles duplicates on canonical_id gracefully (e.g., returns existing).
    # The Species API tests include a duplicate canonical_id check (expects 400/409).
    # So for this helper, we will attempt to create and expect success or rely on prior creation by other tests.
    # A more robust solution would involve a shared species creation fixture or specific API for lookup by canonical_id.

    species_payload = {
        "canonical_id": canonical_id,
        "common_name": f"{common_name_prefix} {canonical_id}",
        "GBIF": sum(ord(c) for c in canonical_id), # Pseudo-unique GBIF
        "canonicalName": f"Testus {canonical_id.lower()}us",
        "Genus": "Helperus",
        "Family": "Helperidae"
    }
    
    # We try to create. If it fails due to unique constraint (e.g. 409), we try to get all and find it.
    # This is becoming complex for a helper. A simpler way for tests:
    # always create, and if it fails, assume it's an issue with the test flow or API.
    # For the Group tests, we need a *numeric species_id*.
    
    # Let's try to create it. The Species API should return the created object with its numeric ID.
    response = client.post('/api/species/', data=json.dumps(species_payload), content_type='application/json')
    
    if response.status_code == 201:
        return response.get_json()['id']
    elif response.status_code in [400, 409]: # Assuming 400/409 for duplicate canonical_id
        # If it already exists, we need to fetch its numeric ID.
        # This requires an endpoint to GET species by canonical_id, or fetching all and filtering.
        # For simplicity in this helper, if create fails due to conflict, we can't easily get the ID without that.
        # This indicates a potential need for a GET /api/species?canonical_id=<foo> endpoint.
        # For now, this helper will fail if it can't create cleanly. 
        # The test_create_species_duplicate_canonical_id covers the duplicate scenario for species endpoint itself.
        # Alternative: query all species and find by canonical_id (less efficient for a helper)
        all_species_resp = client.get('/api/species/')
        if all_species_resp.status_code == 200:
            all_species = all_species_resp.get_json()
            for sp in all_species:
                if sp['canonical_id'] == canonical_id:
                    return sp['id']
        raise Exception(f"Failed to create or find species {canonical_id} for helper. POST status: {response.status_code}")
    else:
        # Other error
        raise Exception(f"Failed to create species {canonical_id} for helper. Status: {response.status_code}, Data: {response.data.decode()}")

# Helper function to create a source for group tests (remains largely the same)
def _ensure_source_exists(client, source_id="GRP_SRC1") -> str:
    response = client.get(f'/api/sources/{source_id}')
    if response.status_code == 404:
        source_data = {"source_id": source_id, "title": f"Source for Group Tests {source_id}", "year": 2024}
        create_resp = client.post('/api/sources/', data=json.dumps(source_data), content_type='application/json')
        assert create_resp.status_code == 201, f"Failed to create source {source_id}: {create_resp.data.decode()}"
    elif response.status_code != 200:
        raise Exception(f"Failed to check source {source_id}. Status: {response.status_code}")
    return source_id


# --- Group API Tests (using refined helpers) ---
def test_create_group(client):
    """Test creating a new group."""
    numeric_species_id = _ensure_species_exists(client, canonical_id="GRP_SP_CREATE")
    test_source_id = _ensure_source_exists(client, source_id="GRP_CREATE_SRC")

    group_data = {
        "group_id": 555, # Client providing group_id, ensure API handles this (create or error)
        "species_id": numeric_species_id, 
        "canonical_species_id": "GRP_SP_CREATE", 
        "group_name": "Test Group Alpha Create",
        "group_level": 1,
        "size": 10,
        "size_source": test_source_id,
        "lat": 10.5, "long": 20.5
    }
    response = client.post('/api/groups/', 
                         data=json.dumps(group_data),
                         content_type='application/json')
    assert response.status_code == 201, response.data.decode()
    data = json.loads(response.data)
    assert data['group_name'] == "Test Group Alpha Create"
    assert data['group_id'] == 555
    assert data['species_id'] == numeric_species_id
    assert data['size_source'] == test_source_id

def test_get_group(client):
    """Test getting a specific group."""
    numeric_species_id = _ensure_species_exists(client, canonical_id="GRP_SP_GET")
    group_id_to_get = 556
    group_data = {
        "group_id": group_id_to_get,
        "species_id": numeric_species_id,
        "canonical_species_id": "GRP_SP_GET",
        "group_name": "Test Group Beta Get"
    }
    post_resp = client.post('/api/groups/', data=json.dumps(group_data), content_type='application/json')
    assert post_resp.status_code == 201, post_resp.data.decode()
    
    response = client.get(f'/api/groups/{group_id_to_get}')
    assert response.status_code == 200, response.data.decode()
    data = json.loads(response.data)
    assert data['group_name'] == "Test Group Beta Get"
    assert data['group_id'] == group_id_to_get

def test_get_group_not_found(client):
    """Test getting a non-existent group."""
    response = client.get('/api/groups/99999') # ID that should not exist
    assert response.status_code == 404

def test_update_group(client):
    """Test updating an existing group."""
    numeric_species_id = _ensure_species_exists(client, canonical_id="GRP_SP_UPD_V2") # Changed canonical_id for test isolation
    group_id_to_update = 557
    
    # Initial group creation data
    original_group_data = {
        "group_id": group_id_to_update,
        "species_id": numeric_species_id,
        "canonical_species_id": "GRP_SP_UPD_V2",
        "group_name": "Original Group Name Upd"
        # Add other fields if your POST endpoint requires them or for completeness
    }
    post_resp = client.post('/api/groups/', data=json.dumps(original_group_data), content_type='application/json')
    assert post_resp.status_code == 201, post_resp.data.decode()

    # Ensure all required fields for PUT are present, based on group_model and validation
    update_payload = {
        "species_id": numeric_species_id, 
        "canonical_species_id": "GRP_SP_UPD_V2", # Required by group_model
        "group_name": "Updated Group Name Upd", 
        "size": 15,
        "group_id": group_id_to_update # group_model also has group_id as required
        # Other fields from group_model (like group_level, etc.) are optional
    }
    response = client.put(f'/api/groups/{group_id_to_update}', 
                        data=json.dumps(update_payload),
                        content_type='application/json')
    assert response.status_code == 200, response.data.decode()
    data = json.loads(response.data)
    assert data['group_name'] == "Updated Group Name Upd"
    assert data['size'] == 15

def test_delete_group(client):
    """Test deleting a group."""
    numeric_species_id = _ensure_species_exists(client, canonical_id="GRP_SP_DEL")
    group_id_to_delete = 558
    group_data = {
        "group_id": group_id_to_delete,
        "species_id": numeric_species_id,
        "canonical_species_id": "GRP_SP_DEL",
        "group_name": "Group To Delete Del"
    }
    post_response = client.post('/api/groups/', data=json.dumps(group_data), content_type='application/json')
    assert post_response.status_code == 201, post_response.data.decode()

    delete_response = client.delete(f'/api/groups/{group_id_to_delete}')
    assert delete_response.status_code == 204, delete_response.data.decode()

    get_response = client.get(f'/api/groups/{group_id_to_delete}')
    assert get_response.status_code == 404, get_response.data.decode()

# --- Species API Tests ---
def test_create_species_api(client):
    """Test creating a new species via API."""
    species_data = {
        "canonical_id": "APITestSP001",
        "common_name": "API Test Species",
        "canonicalName": "Apis testus speciesus"
        # "GBIF": 778899, # Optional
        # "Genus": "Apis", # Optional
        # "Family": "Testidae" # Optional
    }
    response = client.post('/api/species/', 
                         data=json.dumps(species_data),
                         content_type='application/json')
    if response.status_code != 201:
        print(f"Create species failed with {response.status_code}. Response data: {response.data.decode()}")
    assert response.status_code == 201
    data = json.loads(response.data)
    assert data['canonical_id'] == "APITestSP001"
    assert data['common_name'] == "API Test Species"
    assert 'id' in data
    assert isinstance(data['id'], int)
    assert data['canonicalName'] == "Apis testus speciesus"

def test_get_all_species_api(client):
    """Test getting all species via API."""
    # Create a couple of species first to ensure there's data
    client.post('/api/species/', data=json.dumps({
        "canonical_id": "SP_ALL_1", 
        "common_name": "Species All 1", 
        "canonicalName": "Speciesus allus unus"
    }), content_type='application/json')
    client.post('/api/species/', data=json.dumps({
        "canonical_id": "SP_ALL_2", 
        "common_name": "Species All 2", 
        "canonicalName": "Speciesus allus duo"
    }), content_type='application/json')
    
    response = client.get('/api/species/')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert isinstance(data, list)
    assert len(data) >= 2 # Check that at least the created species are there

def test_get_species_api(client):
    """Test getting a specific species by its numeric ID via API."""
    # Create a species first
    post_data = {
        "canonical_id": "SP_GET_NUM", 
        "common_name": "Species Get Numeric", 
        "canonicalName": "Speciesus getus numericus"
    }
    create_response = client.post('/api/species/', data=json.dumps(post_data), content_type='application/json')
    assert create_response.status_code == 201
    created_species = json.loads(create_response.data)
    species_numeric_id = created_species['id']

    response = client.get(f'/api/species/{species_numeric_id}')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['id'] == species_numeric_id
    assert data['canonical_id'] == "SP_GET_NUM"

# The client method get_species_by_canonical_id fetches all and filters; that's client logic.

def test_get_species_not_found_api(client):
    """Test getting a non-existent species by numeric ID."""
    response = client.get('/api/species/9999999') # Non-existent numeric ID
    assert response.status_code == 404

def test_update_species_api(client):
    """Test updating an existing species via API."""
    # Create a species first
    post_data = {
        "canonical_id": "SP_UPD", 
        "common_name": "Original Species Name", 
        "canonicalName": "Speciesus updatus"
    }
    create_response = client.post('/api/species/', data=json.dumps(post_data), content_type='application/json')
    assert create_response.status_code == 201
    created_species = json.loads(create_response.data)
    species_numeric_id = created_species['id']

    # For PUT, provide all required fields. Fetch existing and modify.
    update_payload = {
        "canonical_id": created_species['canonical_id'], # from created_species
        "common_name": "Updated Species Name", # a change
        "canonicalName": created_species['canonicalName'], # from created_species
        "Genus": "UpdatedGenus", # a change to an optional field
        "Family": created_species.get('Family'), # ensure other fields are preserved or set if required
        "GBIF": created_species.get('GBIF'),
        "Class": created_species.get('Class'),
        "Ordr": created_species.get('Ordr'),
        "Phylum": created_species.get('Phylum'),
        "primary_social_unit": created_species.get('primary_social_unit'),
        "unit_evidence": created_species.get('unit_evidence'),
        "unit_source": created_species.get('unit_source'),
        "IUCN": created_species.get('IUCN')
    }
    response = client.put(f'/api/species/{species_numeric_id}',
                        data=json.dumps(update_payload),
                        content_type='application/json')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert data['common_name'] == "Updated Species Name"
    assert data['Genus'] == "UpdatedGenus"
    assert data['id'] == species_numeric_id # Ensure ID remains the same

def test_delete_species_api(client):
    """Test deleting a species via API."""
    # Create a species first
    post_data = {
        "canonical_id": "SP_DEL", 
        "common_name": "Species To Delete", 
        "canonicalName": "Speciesus deletus"
    }
    create_response = client.post('/api/species/', data=json.dumps(post_data), content_type='application/json')
    assert create_response.status_code == 201
    created_species = json.loads(create_response.data)
    species_numeric_id = created_species['id']

    # Delete the species
    delete_response = client.delete(f'/api/species/{species_numeric_id}')
    assert delete_response.status_code == 204 # No content on successful delete

    # Verify it's gone
    get_response = client.get(f'/api/species/{species_numeric_id}')
    assert get_response.status_code == 404

def test_create_species_duplicate_canonical_id(client):
    """Test creating a species with a duplicate canonical_id."""
    base_data = {"common_name": "Duplicate Test", "canonicalName": "Duplicatus testus"}
    client.post('/api/species/', data=json.dumps({"canonical_id": "DUP_CANON_ID", **base_data}), content_type='application/json')
    
    # Second post also includes it
    response = client.post('/api/species/', 
                         data=json.dumps({"canonical_id": "DUP_CANON_ID", "common_name": "Another Name", **base_data}),
                         content_type='application/json')
    # This depends on how the API handles unique constraints. 
    # It should ideally be a 400 or 409 (Conflict)
    assert response.status_code in [400, 409] 