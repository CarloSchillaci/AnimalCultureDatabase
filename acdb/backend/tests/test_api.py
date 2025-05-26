import pytest
from acdb.backend.app import app, db
import json
import os

@pytest.fixture(scope='session')
def client():
    # Configure test database
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))))
    test_db_path = os.path.join(basedir, "data", "test_acdb.sqlite")
    
    # Ensure the data directory exists
    os.makedirs(os.path.dirname(test_db_path), exist_ok=True)
    
    app.config['TESTING'] = True
    app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{test_db_path}'
    
    with app.test_client() as client:
        with app.app_context():
            # Create all tables
            db.create_all()
        yield client
        # Clean up
        with app.app_context():
            db.session.remove()
            db.drop_all()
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