import pytest
import sys
import os
import json

# Add project root to sys.path to allow importing `client` and `backend`
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, PROJECT_ROOT)

from client.client import ACDBClient # Client for making API requests
# from backend.app import app # To use Flask test client (alternative)

# For tests that modify data, we'll use unique IDs to avoid collisions 
# and ensure cleanup.
TEST_SPECIES_ID = "PYTESTSP"
TEST_GROUP_NAME_PREFIX = "PyTestGroup_"
TEST_BEHAVIOR_NAME_PREFIX = "PyTestBehavior_"

@pytest.fixture(scope="module")
def client():
    """Provides an instance of the ACDBClient."""
    # In a real-world scenario, you might point this to a test database URL
    # or ensure the main app is running against a test DB for isolated tests.
    # For now, it will hit the same dev server as demo.py.
    # Ensure the Flask app (backend/app.py) is running before starting tests.
    print("\nReminder: Ensure the backend Flask application (backend/app.py) is running.")
    return ACDBClient()

def cleanup_species(api_client, species_id):
    # Attempt to delete groups associated with this species first
    groups, status = api_client.get_groups_for_species(species_id)
    if status == 200 and groups:
        for group in groups:
            # Attempt to delete behaviors associated with this group
            behaviors, b_status = api_client.get_behaviors_for_group(group['group_id'])
            if b_status == 200 and behaviors:
                for behavior in behaviors:
                    if behavior['behavior_name'].startswith(TEST_BEHAVIOR_NAME_PREFIX):
                        api_client.delete_behavior(behavior['behavior_id']) # Ignore result for cleanup
            if group['group_name'].startswith(TEST_GROUP_NAME_PREFIX):
                 api_client.delete_group(group['group_id']) # Ignore result for cleanup
    # Finally, delete the species itself
    api_client.delete_species(species_id) # Ignore result for cleanup

@pytest.fixture(scope="module", autouse=True)
def manage_test_species(client):
    """Ensure the main test species PYTESTSP is clean before and after tests."""
    # Cleanup before tests (in case previous run failed)
    cleanup_species(client, TEST_SPECIES_ID)
    
    # Add the main test species for other tests to use
    species_data = {
        "species_id": TEST_SPECIES_ID,
        "common_name": "PyTest Species",
        "canonical_name": "Pytestus specificus",
        "genus": "Pytestus",
        "family": "Pytestidae",
        "order": "Pytestordr",
        "class_": "Pytestclass",
        "phylum": "Pytestphylum",
        "iucn_status": "NE" # Not Evaluated
    }
    response, status = client.add_species(species_data)
    assert status == 201, f"Failed to create setup species {TEST_SPECIES_ID}: {response}"
    
    yield # This is where the tests will run
    
    # Cleanup after all tests in the module are done
    cleanup_species(client, TEST_SPECIES_ID)
    print(f"Cleaned up test species {TEST_SPECIES_ID} and its related entities.")

# --- Test Species Endpoints ---

def test_get_all_species(client):
    data, status = client.get_all_species()
    assert status == 200
    assert isinstance(data, list)
    assert len(data) > 0 # Assuming the DB is prepopulated by database_setup.py
    assert TEST_SPECIES_ID in [s['species_id'] for s in data]

def test_get_specific_species(client):
    data, status = client.get_species(TEST_SPECIES_ID)
    assert status == 200
    assert data['species_id'] == TEST_SPECIES_ID
    assert data['common_name'] == "PyTest Species"

def test_get_non_existent_species(client):
    data, status = client.get_species("NONEXISTENTID")
    assert status == 404
    assert "error" in data

def test_update_species(client):
    update_payload = {"common_name": "PyTest Species Updated", "iucn_status": "LC"}
    data, status = client.update_species(TEST_SPECIES_ID, update_payload)
    assert status == 200
    assert data['common_name'] == "PyTest Species Updated"
    assert data['iucn_status'] == "LC"

    # Verify update by fetching again
    fetched_data, fetch_status = client.get_species(TEST_SPECIES_ID)
    assert fetch_status == 200
    assert fetched_data['common_name'] == "PyTest Species Updated"

# --- Test Group Endpoints ---
# These tests will create groups under TEST_SPECIES_ID

@pytest.fixture(scope="function") # Use function scope for individual group cleanup
def test_group(client):
    group_name = f"{TEST_GROUP_NAME_PREFIX}{random.randint(1000,9999)}"
    group_data = {
        "species_id": TEST_SPECIES_ID,
        "group_name": group_name,
        "group_level": 1,
        "location_evidence": "Test setup"
    }
    response, status = client.add_group(group_data)
    assert status == 201, f"Failed to create test group: {response}"
    group_id = response['group_id']
    
    yield response # provide the created group data to the test
    
    # Cleanup: delete the group after the test using it is done
    del_resp, del_stat = client.delete_group(group_id)
    # assert del_stat == 200 or del_stat == 404 # Allow 404 if test deleted it
    if del_stat not in [200, 404]:
        print(f"Warning: Failed to cleanup test group ID {group_id}. Status: {del_stat}, Resp: {del_resp}")

def test_add_group(client, test_group): # test_group fixture is implicitly used here
    assert test_group['species_id'] == TEST_SPECIES_ID
    assert test_group['group_name'].startswith(TEST_GROUP_NAME_PREFIX)

def test_get_specific_group(client, test_group):
    group_id = test_group['group_id']
    data, status = client.get_group(group_id)
    assert status == 200
    assert data['group_id'] == group_id
    assert data['group_name'] == test_group['group_name']

def test_get_all_groups(client, test_group): # ensure at least one group exists
    data, status = client.get_all_groups()
    assert status == 200
    assert isinstance(data, list)
    assert len(data) > 0
    assert test_group['group_id'] in [g['group_id'] for g in data]

def test_update_group(client, test_group):
    group_id = test_group['group_id']
    updated_name = f"{test_group['group_name']}_Updated"
    update_payload = {"group_name": updated_name, "group_level": 2}
    data, status = client.update_group(group_id, update_payload)
    assert status == 200
    assert data['group_name'] == updated_name
    assert data['group_level'] == 2

def test_get_groups_for_species(client, test_group):
    data, status = client.get_groups_for_species(TEST_SPECIES_ID)
    assert status == 200
    assert isinstance(data, list)
    assert len(data) > 0
    assert test_group['group_id'] in [g['group_id'] for g in data]

# --- Test Behavior Endpoints ---
# These tests will create behaviors under a test_group

@pytest.fixture(scope="function")
def test_behavior(client, test_group):
    group_id = test_group['group_id']
    behavior_name = f"{TEST_BEHAVIOR_NAME_PREFIX}{random.randint(1000,9999)}"
    behavior_data = {
        "group_id": group_id,
        "behavior_name": behavior_name,
        "behavior_description": "A behavior created for testing purposes.",
        "domains": "Test Domain"
    }
    response, status = client.add_behavior(behavior_data)
    assert status == 201, f"Failed to create test behavior: {response}"
    behavior_id = response['behavior_id']
    
    yield response # provide created behavior data
    
    # Cleanup: delete the behavior
    del_resp, del_stat = client.delete_behavior(behavior_id)
    if del_stat not in [200, 404]:
         print(f"Warning: Failed to cleanup test behavior ID {behavior_id}. Status: {del_stat}, Resp: {del_resp}")

def test_add_behavior(client, test_behavior): # test_behavior fixture implicitly used
    assert test_behavior['behavior_name'].startswith(TEST_BEHAVIOR_NAME_PREFIX)
    assert test_behavior['behavior_description'] == "A behavior created for testing purposes."

def test_get_specific_behavior(client, test_behavior):
    behavior_id = test_behavior['behavior_id']
    data, status = client.get_behavior(behavior_id)
    assert status == 200
    assert data['behavior_id'] == behavior_id
    assert data['behavior_name'] == test_behavior['behavior_name']

def test_get_all_behaviors(client, test_behavior): # ensure at least one behavior exists
    data, status = client.get_all_behaviors()
    assert status == 200
    assert isinstance(data, list)
    assert len(data) > 0
    assert test_behavior['behavior_id'] in [b['behavior_id'] for b in data]

def test_update_behavior(client, test_behavior):
    behavior_id = test_behavior['behavior_id']
    updated_description = "Updated behavior description for PyTest."
    update_payload = {"behavior_description": updated_description, "domains": "Updated Test Domain"}
    data, status = client.update_behavior(behavior_id, update_payload)
    assert status == 200
    assert data['behavior_description'] == updated_description
    assert data['domains'] == "Updated Test Domain"

def test_get_behaviors_for_group(client, test_group, test_behavior):
    group_id = test_group['group_id']
    data, status = client.get_behaviors_for_group(group_id)
    assert status == 200
    assert isinstance(data, list)
    assert len(data) > 0
    assert test_behavior['behavior_id'] in [b['behavior_id'] for b in data]

# --- Test Source Endpoints (Read-only based on current API) ---
def test_get_all_sources(client):
    data, status = client.get_all_sources()
    assert status == 200
    assert isinstance(data, list)
    if data: # Only check first element if list is not empty
        assert 'source_id' in data[0]
        assert 'title' in data[0]
    # If the DB might be empty of sources initially, this test needs to be more robust
    # or we need a fixture to ensure at least one source exists.
    # For now, assume database_setup.py populates it.
    assert len(data) > 0 

def test_get_specific_source(client):
    # First, get all sources to find a valid source_id
    sources, s_status = client.get_all_sources()
    assert s_status == 200
    assert len(sources) > 0, "No sources found in DB to test get_specific_source"
    test_source_id = sources[0]['source_id'] # Use the first available source
    
    data, status = client.get_source(test_source_id)
    assert status == 200
    assert data['source_id'] == test_source_id

def test_get_non_existent_source(client):
    data, status = client.get_source("NONEXISTENTSOURCEID")
    assert status == 404
    assert "error" in data

# --- Test Search Endpoints ---
def test_search_species_by_name(client):
    # Search for the test species common name
    data, status = client.search_species_by_name("PyTest Species")
    assert status == 200
    assert isinstance(data, list)
    assert len(data) >= 1
    assert TEST_SPECIES_ID in [s['species_id'] for s in data]

    # Search for a partial name (case-insensitive)
    data_partial, status_partial = client.search_species_by_name("pytest spec")
    assert status_partial == 200
    assert len(data_partial) >= 1
    assert TEST_SPECIES_ID in [s['species_id'] for s in data_partial]

def test_search_species_not_found(client):
    data, status = client.search_species_by_name("NonExistentSpeciesName123")
    assert status == 404 # API returns 404 if no results
    assert "message" in data # Should be a message like "No species found..."

def test_search_behaviors_by_description(client, test_behavior):
    # test_behavior fixture ensures a behavior with a known description part exists
    search_term = "created for testing"
    data, status = client.search_behaviors_by_description(search_term)
    assert status == 200
    assert isinstance(data, list)
    assert len(data) >= 1
    # Check if our specific test_behavior is in the results
    assert test_behavior['behavior_id'] in [b['behavior_id'] for b in data]

def test_search_behaviors_not_found(client):
    data, status = client.search_behaviors_by_description("NonExistentBehaviorDescriptionXYZ")
    assert status == 404
    assert "message" in data

# --- Test Delete Cascade (Conceptual - actual cascade is DB level) ---
# We test the API's handling of foreign key constraints.

def test_delete_species_with_group_fails(client, test_group):
    # test_group creates a group under TEST_SPECIES_ID
    data, status = client.delete_species(TEST_SPECIES_ID)
    assert status == 409 # Conflict
    assert "error" in data
    assert "Cannot delete species with associated groups" in data["error"]

def test_delete_group_with_behavior_fails(client, test_behavior):
    # test_behavior creates a behavior under a test_group
    group_id_of_behavior = test_behavior['group_id']
    data, status = client.delete_group(group_id_of_behavior)
    assert status == 409 # Conflict
    assert "error" in data
    assert "Cannot delete group with associated behaviors" in data["error"]


# To run these tests:
# 1. Make sure the backend Flask server (backend/app.py) is running.
# 2. Navigate to the project root in your terminal.
# 3. Run the command: pytest
#    (You might need to install pytest: pip install pytest)
import random 