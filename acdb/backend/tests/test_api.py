import pytest
from acdb.backend.app import app, db
from acdb.backend.app.models.behaviors import Behavior
from acdb.backend.app.models.sources import Source
import json
import os

@pytest.fixture(scope='function')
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
            # Clean up after each test
            db.session.query(Behavior).delete()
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

def test_behavior_pagination(client):
    """Test behavior pagination"""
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

def test_behavior_filtering(client):
    """Test behavior filtering"""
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

    # Test filtering by behavior type
    response = client.get('/api/behaviors/?behavior_type=tool')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 2
    assert all('tool' in b['behavior'].lower() for b in data)

    # Test filtering by date range
    response = client.get('/api/behaviors/?start_date_from=2010&start_date_to=2020')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 2
    assert all(2010 <= b['start_date'] <= 2020 for b in data)

    # Test combined filtering
    response = client.get('/api/behaviors/?behavior_type=tool&start_date_from=2015')
    assert response.status_code == 200
    data = json.loads(response.data)
    assert len(data) == 1
    assert data[0]['behavior_id'] == 103 