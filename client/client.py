import requests
import json

class ACDBClient:
    def __init__(self, base_url="http://127.0.0.1:5000"):
        self.base_url = base_url.rstrip('/')

    def _make_request(self, method, endpoint, data=None, params=None):
        url = f"{self.base_url}/{endpoint.lstrip('/')}"
        headers = {'Content-Type': 'application/json'}
        try:
            if data is not None:
                response = requests.request(method, url, headers=headers, json=data, params=params)
            else:
                response = requests.request(method, url, headers=headers, params=params)
            
            response.raise_for_status() # Raise an exception for HTTP errors (4xx or 5xx)
            
            if response.status_code == 204: # No Content for some DELETE requests
                return {"message": "Operation successful (No Content)"}, response.status_code

            # Handle cases where response might be empty but successful (e.g., some PUTs might return 200 with no body)
            if not response.content:
                 return {"message": "Operation successful (empty response body)"}, response.status_code

            return response.json(), response.status_code
        except requests.exceptions.HTTPError as http_err:
            try:
                # Try to parse error message from server if available
                error_details = response.json()
            except json.JSONDecodeError:
                error_details = {"error": "HTTP error with non-JSON response", "details": str(http_err)}
            return {"error": f"HTTP error occurred: {http_err}", "status_code": response.status_code, "server_message": error_details.get('error', 'N/A')}, response.status_code
        except requests.exceptions.RequestException as req_err:
            return {"error": f"Request failed: {req_err}"}, None # No status code if request itself failed (e.g., connection error)
        except json.JSONDecodeError:
            return {"error": "Failed to decode JSON response from server", "raw_response": response.text}, response.status_code


    # --- Species Methods ---
    def get_all_species(self):
        return self._make_request("GET", "species")

    def add_species(self, species_data):
        # species_data should be a dict like:
        # {"species_id": "PANPAN", "common_name": "Chimpanzee", "canonical_name": "Pan troglodytes", ...}
        return self._make_request("POST", "species", data=species_data)

    def get_species(self, species_id):
        return self._make_request("GET", f"species/{species_id}")

    def update_species(self, species_id, update_data):
        return self._make_request("PUT", f"species/{species_id}", data=update_data)

    def delete_species(self, species_id):
        return self._make_request("DELETE", f"species/{species_id}")

    # --- Group Methods ---
    def get_all_groups(self):
        return self._make_request("GET", "groups")

    def add_group(self, group_data):
        # group_data should be a dict like:
        # {"species_id": "PANPAN", "group_name": "Kasekela Community", ...}
        return self._make_request("POST", "groups", data=group_data)

    def get_group(self, group_id):
        return self._make_request("GET", f"groups/{group_id}")

    def update_group(self, group_id, update_data):
        return self._make_request("PUT", f"groups/{group_id}", data=update_data)

    def delete_group(self, group_id):
        return self._make_request("DELETE", f"groups/{group_id}")

    def get_groups_for_species(self, species_id):
        return self._make_request("GET", f"species/{species_id}/groups")

    # --- Behavior Methods ---
    def get_all_behaviors(self):
        return self._make_request("GET", "behaviors")

    def add_behavior(self, behavior_data):
        # behavior_data should be a dict like:
        # {"behavior_name": "Termite Fishing", "group_id": 1, ...}
        return self._make_request("POST", "behaviors", data=behavior_data)

    def get_behavior(self, behavior_id):
        return self._make_request("GET", f"behaviors/{behavior_id}")

    def update_behavior(self, behavior_id, update_data):
        return self._make_request("PUT", f"behaviors/{behavior_id}", data=update_data)

    def delete_behavior(self, behavior_id):
        return self._make_request("DELETE", f"behaviors/{behavior_id}")

    def get_behaviors_for_group(self, group_id):
        return self._make_request("GET", f"groups/{group_id}/behaviors")

    # --- Source Methods ---
    def get_all_sources(self):
        return self._make_request("GET", "sources")

    def get_source(self, source_id):
        return self._make_request("GET", f"sources/{source_id}")

    # --- Search Methods ---
    def search_species_by_name(self, name_query):
        return self._make_request("GET", "search/species", params={"name": name_query})

    def search_behaviors_by_description(self, description_query):
        return self._make_request("GET", "search/behaviors", params={"description": description_query})

# Example usage (can be commented out or moved to a demo script)
if __name__ == "__main__":
    client = ACDBClient()

    print("--- Testing Species Endpoints ---")
    # Get all species
    species_list, status = client.get_all_species()
    if status == 200:
        print(f"Found {len(species_list)} species. First one: {species_list[0] if species_list else 'N/A'}")
    else:
        print(f"Error getting species: {species_list}")

    # Add a new species (example data)
    # new_species_data = {
    #     "species_id": "TESTSP", 
    #     "common_name": "Test Species", 
    #     "canonical_name": "Testus specificus",
    #     "genus": "Testus",
    #     "family": "Testidae" 
    # }
    # added_species, status = client.add_species(new_species_data)
    # print(f"Add species response (Status {status}): {added_species}")
    # test_species_id = None
    # if status == 201 and added_species and 'species_id' in added_species:
    #     test_species_id = added_species['species_id']
    #     # Get the added species
    #     single_species, status = client.get_species(test_species_id)
    #     print(f"Get species '{test_species_id}' (Status {status}): {single_species}")

    #     # Update the species
    #     updated_data = {"common_name": "Updated Test Species Name"}
    #     updated_species, status = client.update_species(test_species_id, updated_data)
    #     print(f"Update species '{test_species_id}' (Status {status}): {updated_species}")
    
    # # Search species
    # search_results, status = client.search_species_by_name("Gorilla")
    # print(f"Search for 'Gorilla' (Status {status}): {search_results}")


    # print("\n--- Testing Group Endpoints (Illustrative - requires existing species_id) ---")
    # # Note: For add_group, you'd need a valid species_id from your DB
    # # e.g., if 'GORGOR' exists from the initial data load:
    # # new_group_data = {
    # #     "species_id": "GORGOR", 
    # #     "group_name": "Test Group Alpha",
    # #     "group_level": 1 
    # # }
    # # added_group, status = client.add_group(new_group_data)
    # # print(f"Add group response (Status {status}): {added_group}")
    # # test_group_id = None
    # # if status == 201 and added_group and 'group_id' in added_group:
    # #    test_group_id = added_group['group_id']

    # all_groups, status = client.get_all_groups()
    # if status == 200 and all_groups:
    #     print(f"Found {len(all_groups)} groups. First one: {all_groups[0] if all_groups else 'N/A'}")
    #     first_group_id = all_groups[0]['group_id']
        
    #     # Get behaviors for the first group
    #     behaviors_in_group, status = client.get_behaviors_for_group(first_group_id)
    #     print(f"Behaviors in group '{first_group_id}' (Status {status}): {behaviors_in_group}")
    # else:
    #     print(f"Error getting groups or no groups to test with: {all_groups}")


    # print("\n--- Testing Behavior Endpoints (Illustrative - requires existing group_id) ---")
    # # all_behaviors, status = client.get_all_behaviors()
    # # print(f"Get all behaviors (Status {status}): {len(all_behaviors) if status == 200 else all_behaviors}")

    # # Search behaviors
    # search_b_results, status = client.search_behaviors_by_description("food")
    # print(f"Search behaviors for 'food' (Status {status}): {search_b_results}")

    # print("\n--- Testing Source Endpoints ---")
    # all_sources, status = client.get_all_sources()
    # if status == 200 and all_sources:
    #     print(f"Found {len(all_sources)} sources. First source ID: {all_sources[0]['source_id'] if all_sources else 'N/A'}")
    #     if all_sources:
    #         first_source_id = all_sources[0]['source_id']
    #         single_source, status = client.get_source(first_source_id)
    #         print(f"Get source '{first_source_id}' (Status {status}): {single_source}")
    # else:
    #      print(f"Error getting sources or no sources to test: {all_sources}")
    
    # # Example of how to delete (use with caution!)
    # # if test_species_id:
    # #    print(f"\nAttempting to delete species '{test_species_id}'...")
    # #    delete_response, status = client.delete_species(test_species_id)
    # #    print(f"Delete species '{test_species_id}' (Status {status}): {delete_response}")
    # #    # Verify deletion
    # #    verify_deleted, status = client.get_species(test_species_id)
    # #    print(f"Verify deleted species '{test_species_id}' (Status {status}): {verify_deleted}")

    print("\nClient demonstration complete. Uncomment specific sections to test POST/PUT/DELETE.") 