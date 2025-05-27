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

# --- CRUD and additional logic tests ---

@patch('requests.post')
def test_create_species(mock_post, client, mock_response):
    """Test creating a new species."""
    species_data = {"common_name": "Tiger", "canonical_id": "PANTHERA_TIGRIS"}
    mock_response.json.return_value = {**species_data, "id": 1}
    mock_post.return_value = mock_response
    
    result = client.create_species(species_data)
    assert result["common_name"] == "Tiger"
    assert result["id"] == 1
    mock_post.assert_called_once_with(f"{client.base_url}/species", json=species_data)

@patch('requests.put')
def test_update_species(mock_put, client, mock_response):
    """Test updating an existing species."""
    species_data = {"common_name": "Lion Cub", "id": 1}
    mock_response.json.return_value = species_data
    mock_put.return_value = mock_response
    
    result = client.update_species(1, {"common_name": "Lion Cub"})
    assert result["common_name"] == "Lion Cub"
    mock_put.assert_called_once_with(f"{client.base_url}/species/1", json={"common_name": "Lion Cub"})

@patch('requests.delete')
def test_delete_species(mock_delete, client, mock_response):
    """Test deleting a species."""
    mock_response.json.return_value = {"message": "Species deleted"} # Or whatever the API returns
    mock_delete.return_value = mock_response
    
    client.delete_species(1)
    mock_delete.assert_called_once_with(f"{client.base_url}/species/1")

@patch.object(ACDBClient, 'get_all_species')
def test_get_species_by_canonical_id_found(mock_get_all_species, client):
    """Test get_species_by_canonical_id when species is found."""
    mock_species_list = [
        {"id": 1, "canonical_id": "ID_ONE", "common_name": "Species One"},
        {"id": 2, "canonical_id": "ID_TWO", "common_name": "Species Two"}
    ]
    mock_get_all_species.return_value = mock_species_list
    
    result = client.get_species_by_canonical_id("ID_ONE")
    assert result["common_name"] == "Species One"
    mock_get_all_species.assert_called_once()

@patch.object(ACDBClient, 'get_all_species')
def test_get_species_by_canonical_id_not_found(mock_get_all_species, client):
    """Test get_species_by_canonical_id when species is not found."""
    mock_get_all_species.return_value = [
        {"id": 1, "canonical_id": "ID_ONE", "common_name": "Species One"}
    ]
    with pytest.raises(ValueError, match="No species found with canonical ID NOT_FOUND_ID"):
        client.get_species_by_canonical_id("NOT_FOUND_ID")
    mock_get_all_species.assert_called_once()

@patch.object(ACDBClient, '_get')
def test_get_all_behaviors_pagination(mock_private_get, client):
    """Test get_all_behaviors handles pagination correctly."""
    # Mock responses for two pages of data, then an empty list for the third call
    mock_private_get.side_effect = [
        [{"id": 1, "behavior": "B1"}, {"id": 2, "behavior": "B2"}], # Page 1
        [{"id": 3, "behavior": "B3"}],                             # Page 2
        []                                                          # Page 3 (empty, end pagination)
    ]
    
    expected_behaviors = [
        {"id": 1, "behavior": "B1"}, {"id": 2, "behavior": "B2"}, {"id": 3, "behavior": "B3"}
    ]
    
    result = client.get_all_behaviors()
    
    assert result == expected_behaviors
    assert mock_private_get.call_count == 3
    mock_private_get.assert_any_call("behaviors/?page=1")
    mock_private_get.assert_any_call("behaviors/?page=2")
    mock_private_get.assert_any_call("behaviors/?page=3")

# Example test for a simple plotting method - testing data prep part
@patch.object(ACDBClient, 'get_all_species')
@patch('matplotlib.pyplot.barh') # Mock the plotting function itself
@patch('matplotlib.pyplot.show')   # Mock show to prevent plot display during test
@patch('matplotlib.pyplot.title')
@patch('matplotlib.pyplot.xlabel')
@patch('matplotlib.pyplot.ylabel')
@patch('matplotlib.pyplot.tight_layout')
@patch('matplotlib.pyplot.figure')
def test_plot_class_distribution_data_prep(
    mock_figure, mock_tight_layout, mock_ylabel, mock_xlabel, mock_title, 
    mock_show, mock_barh, mock_get_all_species, client
):
    """Test the data preparation part of plot_class_distribution."""
    mock_get_all_species.return_value = [
        {'Class': 'Mammalia', 'common_name': 'Lion'},
        {'Class': 'Aves', 'common_name': 'Eagle'},
        {'Class': 'Mammalia', 'common_name': 'Tiger'},
        {'Class': 'Reptilia', 'common_name': 'Snake'},
        {'Class': 'Mammalia', 'common_name': 'Elephant'},
        {'Class': 'Aves', 'common_name': 'Sparrow'},
        {'Class': None, 'common_name': 'Unknown Creature'} # Test handling of None Class
    ]
    
    client.plot_class_distribution()
    
    mock_get_all_species.assert_called_once()
    # Expected sorted counts: Mammalia (3), Aves (2), Reptilia (1)
    # plt.barh is called with ([class_names], [counts])
    # The items are sorted by count descending: ('Mammalia', 3), ('Aves', 2), ('Reptilia', 1)
    # So, call_args[0][0] should be ['Mammalia', 'Aves', 'Reptilia']
    # And call_args[0][1] should be [3, 2, 1]
    args, _ = mock_barh.call_args
    assert list(args[0]) == ['Mammalia', 'Aves', 'Reptilia']
    assert list(args[1]) == [3, 2, 1]
    mock_show.assert_called_once()
    mock_figure.assert_called_once()
    mock_title.assert_called_with('Distribution by Class') 