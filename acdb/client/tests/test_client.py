import pytest
from unittest.mock import Mock, patch
from acdb_client.client import ACDBClient

@pytest.fixture
def client():
    return ACDBClient()

@pytest.fixture
def mock_response():
    mock = Mock()
    mock.json.return_value = {}
    mock.raise_for_status.return_value = None
    return mock

def test_client_initialization():
    """Test client initialization with default and custom URLs."""
    client = ACDBClient()
    assert client.base_url == "http://localhost:5000/api"
    
    client = ACDBClient("http://example.com/api/")
    assert client.base_url == "http://example.com/api"

@patch('requests.get')
def test_get_all_species(mock_get, client, mock_response):
    """Test getting all species."""
    mock_response.json.return_value = [
        {"species_id": "sp1", "common_name": "Lion"},
        {"species_id": "sp2", "common_name": "Elephant"}
    ]
    mock_get.return_value = mock_response
    
    result = client.get_all_species()
    assert len(result) == 2
    assert result[0]["common_name"] == "Lion"
    mock_get.assert_called_once_with(f"{client.base_url}/species")

@patch('requests.get')
def test_get_species(mock_get, client, mock_response):
    """Test getting a specific species."""
    mock_response.json.return_value = {"species_id": "sp1", "common_name": "Lion"}
    mock_get.return_value = mock_response
    
    result = client.get_species("sp1")
    assert result["common_name"] == "Lion"
    mock_get.assert_called_once_with(f"{client.base_url}/species/sp1")

@patch('requests.get')
def test_get_behaviors_by_group(mock_get, client, mock_response):
    """Test getting behaviors for a specific group."""
    mock_response.json.return_value = [
        {"behavior_id": 1, "behavior": "Hunting"},
        {"behavior_id": 2, "behavior": "Playing"}
    ]
    mock_get.return_value = mock_response
    
    result = client.get_behaviors_by_group(1)
    assert len(result) == 2
    assert result[0]["behavior"] == "Hunting"
    mock_get.assert_called_once_with(f"{client.base_url}/behaviors/group/1")

@patch('requests.get')
def test_get_transmission_stats(mock_get, client, mock_response):
    """Test getting behavior transmission statistics."""
    mock_response.json.return_value = {
        "vertical": 10,
        "horizontal": 15,
        "oblique": 5,
        "vertical_percentage": 33.33,
        "horizontal_percentage": 50.00,
        "oblique_percentage": 16.67
    }
    mock_get.return_value = mock_response
    
    result = client.get_transmission_stats()
    assert result["vertical"] == 10
    assert result["horizontal"] == 15
    assert result["oblique"] == 5
    mock_get.assert_called_once_with(f"{client.base_url}/behaviors/stats/transmission")

@patch('requests.get')
def test_search_behaviors(mock_get, client, mock_response):
    """Test searching behaviors."""
    mock_response.json.return_value = [
        {"behavior_id": 1, "behavior": "Group hunting"},
        {"behavior_id": 2, "behavior": "Cooperative hunting"}
    ]
    mock_get.return_value = mock_response
    
    result = client.search_behaviors("hunting")
    assert len(result) == 2
    assert "hunting" in result[0]["behavior"].lower()
    mock_get.assert_called_once_with(f"{client.base_url}/behaviors/search?q=hunting") 