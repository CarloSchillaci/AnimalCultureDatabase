import sys
import os
import random

# Adjust the Python path to include the parent directory (project root)
# This allows `from client.client import ACDBClient` to work when demo.py is in a subdirectory
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
sys.path.insert(0, project_root)

from client.client import ACDBClient

def demonstrate_client():
    client = ACDBClient() # Assumes backend is running at http://127.0.0.1:5000

    print("Animal Culture Database API Client Demonstration")
    print("===============================================")

    # 1. Get all species
    print("\nFetching all species...")
    species_list, status = client.get_all_species()
    if status == 200:
        print(f"Successfully fetched {len(species_list)} species.")
        if species_list:
            print(f"First species: {species_list[0]['common_name']} ({species_list[0]['species_id']})")
            # Select a random species for further operations if available
            random_species = random.choice(species_list)
            selected_species_id = random_species['species_id']
            print(f"Selected random species for details: {random_species['common_name']}")
        else:
            selected_species_id = None
            print("No species found in the database.")
    else:
        print(f"Error fetching species: {species_list} (Status: {status})")
        selected_species_id = None

    # 2. Get details for a specific species (if one was selected)
    if selected_species_id:
        print(f"\nFetching details for species ID: {selected_species_id}...")
        species_details, status = client.get_species(selected_species_id)
        if status == 200:
            print(f"Details for {species_details.get('common_name')}: {species_details}")
        else:
            print(f"Error fetching species {selected_species_id}: {species_details} (Status: {status})")

    # 3. Add a new species (Example)
    print("\nAttempting to add a new test species...")
    new_species_data = {
        "species_id": "TEST01",
        "common_name": "Temporary Test Animal",
        "canonical_name": "Testus animalis",
        "genus": "Testus",
        "family": "Testidae",
        "order": "Testordr",
        "class_": "Testclass",
        "phylum": "Testphylum",
        "iucn_status": "LC"
    }
    added_species, status = client.add_species(new_species_data)
    if status == 201:
        print(f"Successfully added species: {added_species['common_name']} (ID: {added_species['species_id']})")
        temp_species_id = added_species['species_id']
    elif status == 500 and added_species.get('server_message', '').startswith('(sqlite3.IntegrityError) UNIQUE constraint failed'):
        print(f"Test species TEST01 already exists. Will proceed with existing.")
        temp_species_id = "TEST01" # Assume it exists if add failed due to constraint
    else:
        print(f"Error adding species: {added_species} (Status: {status})")
        temp_species_id = None

    # 4. Update the newly added/existing test species
    if temp_species_id:
        print(f"\nAttempting to update species ID: {temp_species_id}...")
        update_data = {"common_name": "Updated Temporary Test Animal"}
        updated_species, status = client.update_species(temp_species_id, update_data)
        if status == 200:
            print(f"Successfully updated species: {updated_species['common_name']}")
        else:
            print(f"Error updating species {temp_species_id}: {updated_species} (Status: {status})")

    # 5. Get all groups
    print("\nFetching all groups...")
    groups_list, status = client.get_all_groups()
    selected_group_id = None
    if status == 200:
        print(f"Successfully fetched {len(groups_list)} groups.")
        if groups_list:
            print(f"First group: {groups_list[0]['group_name']} (ID: {groups_list[0]['group_id']})")
            random_group = random.choice(groups_list)
            selected_group_id = random_group['group_id']
            print(f"Selected random group for details: {random_group['group_name']}")

            # 6. Get groups for the previously selected species (if any)
            if selected_species_id:
                print(f"\nFetching groups for species ID: {selected_species_id} ({random_species['common_name']})...")
                species_groups, status = client.get_groups_for_species(selected_species_id)
                if status == 200:
                    print(f"Found {len(species_groups)} groups for {random_species['common_name']}.")
                    # for g in species_groups: print(f"  - {g['group_name']}")
                else:
                    print(f"Error fetching groups for species {selected_species_id}: {species_groups} (Status: {status})")
        else:
            print("No groups found in the database.")
    else:
        print(f"Error fetching groups: {groups_list} (Status: {status})")

    # 7. Add a new group (linked to the test species if created)
    if temp_species_id: # Use the species we tried to add/update
        print(f"\nAttempting to add a new test group for species ID: {temp_species_id}...")
        new_group_data = {
            "species_id": temp_species_id,
            "group_name": "Alpha Test Unit",
            "group_level": 1,
            "location_evidence": "Observation in demo script"
        }
        added_group, status = client.add_group(new_group_data)
        temp_group_id = None
        if status == 201:
            print(f"Successfully added group: {added_group['group_name']} (ID: {added_group['group_id']})")
            temp_group_id = added_group['group_id']
        elif status == 500 and added_group.get('server_message', '').startswith('(sqlite3.IntegrityError) UNIQUE constraint failed'):
             # This assumes group_name or some other field should be unique if this error occurs.
             # For now, we don't have a good way to get ID if add fails for groups based on non-PK unique constraint.
             print(f"Could not add test group due to potential duplicate (or other DB error): {added_group}")
        else:
            print(f"Error adding group: {added_group} (Status: {status})")

    # 8. Get all behaviors
    print("\nFetching all behaviors...")
    behaviors_list, status = client.get_all_behaviors()
    if status == 200:
        print(f"Successfully fetched {len(behaviors_list)} behaviors.")
        if behaviors_list:
            print(f"First behavior: {behaviors_list[0]['behavior_name']} (ID: {behaviors_list[0]['behavior_id']})")
            # 9. Get behaviors for a selected group (if any group was selected)
            if selected_group_id:
                print(f"\nFetching behaviors for group ID: {selected_group_id} ({random_group['group_name']})...")
                group_behaviors, status = client.get_behaviors_for_group(selected_group_id)
                if status == 200:
                    print(f"Found {len(group_behaviors)} behaviors for group {random_group['group_name']}.")
                    # for b in group_behaviors: print(f"  - {b['behavior_name']}")
                else:
                    print(f"Error fetching behaviors for group {selected_group_id}: {group_behaviors} (Status: {status})")    
        else:
            print("No behaviors found in the database.")
    else:
        print(f"Error fetching behaviors: {behaviors_list} (Status: {status})")

    # 10. Add a new behavior (linked to the test group if created)
    # Re-fetch the group if it was added, as ID is needed
    # This is a bit simplistic; a real app might want to query by name if ID isn't returned or add fails.
    final_test_group_id_for_behavior = None
    if temp_species_id: # Only proceed if we had a test species to link the group to
        groups_of_test_species, gs_status = client.get_groups_for_species(temp_species_id)
        if gs_status == 200:
            for g in groups_of_test_species:
                if g['group_name'] == "Alpha Test Unit":
                    final_test_group_id_for_behavior = g['group_id']
                    break
    
    if final_test_group_id_for_behavior:
        print(f"\nAttempting to add a new test behavior for group ID: {final_test_group_id_for_behavior}...")
        new_behavior_data = {
            "behavior_name": "Demo Script Action",
            "group_id": final_test_group_id_for_behavior,
            "behavior_description": "A behavior observed during the demo script execution.",
            "domains": "Technical"
        }
        added_behavior, status = client.add_behavior(new_behavior_data)
        temp_behavior_id = None
        if status == 201:
            print(f"Successfully added behavior: {added_behavior['behavior_name']} (ID: {added_behavior['behavior_id']})")
            temp_behavior_id = added_behavior['behavior_id']
        else:
            print(f"Error adding behavior: {added_behavior} (Status: {status})")
    else:
        print("\nSkipping add behavior demo as test group 'Alpha Test Unit' for TEST01 was not found or not created.")

    # 11. Search species by name
    print("\nSearching for species with name containing 'Chimpanzee'...")
    search_results, status = client.search_species_by_name("Chimpanzee")
    if status == 200:
        print(f"Found {len(search_results)} species matching 'Chimpanzee'.")
        # for s in search_results: print(f"  - {s['common_name']} ({s['species_id']})")
    elif status == 404:
        print("No species found matching 'Chimpanzee'.")
    else:
        print(f"Error searching species: {search_results} (Status: {status})")

    # 12. Search behaviors by description
    print("\nSearching for behaviors with description containing 'tool use'...")
    search_results_b, status = client.search_behaviors_by_description("tool use")
    if status == 200:
        print(f"Found {len(search_results_b)} behaviors matching 'tool use' in description.")
        # for b in search_results_b: print(f"  - {b['behavior_name']} (ID: {b['behavior_id']})")
    elif status == 404:
        print("No behaviors found with 'tool use' in description.")
    else:
        print(f"Error searching behaviors: {search_results_b} (Status: {status})")

    # 13. Get all sources
    print("\nFetching all sources...")
    sources_list, status = client.get_all_sources()
    if status == 200:
        print(f"Successfully fetched {len(sources_list)} sources.")
        if sources_list:
            print(f"First source: {sources_list[0]['title']} (ID: {sources_list[0]['source_id']})")
            # Get details for the first source
            first_source_id = sources_list[0]['source_id']
            print(f"\nFetching details for source ID: {first_source_id}...")
            source_details, status = client.get_source(first_source_id)
            if status == 200:
                print(f"Details for source {source_details.get('source_id')}: {source_details}")
            else:
                print(f"Error fetching source {first_source_id}: {source_details} (Status: {status})")
        else:
            print("No sources found in the database.")
    else:
        print(f"Error fetching sources: {sources_list} (Status: {status})")

    # Clean up: Delete the test species, which should also delete related test group and behavior if foreign keys cascade
    # (or handle them separately if not). Our API DELETE for species checks for groups.
    # Our API DELETE for groups checks for behaviors.
    # So, we need to delete in reverse order of creation or dependency.

    if temp_behavior_id:
        print(f"\nCleaning up: Deleting test behavior ID {temp_behavior_id}...")
        del_b_res, del_b_stat = client.delete_behavior(temp_behavior_id)
        if del_b_stat == 200:
            print(f"Successfully deleted behavior ID {temp_behavior_id}.")
        else:
            print(f"Error deleting behavior ID {temp_behavior_id}: {del_b_res} (Status: {del_b_stat})")
    
    # Find the group ID for "Alpha Test Unit" under "TEST01" again for deletion
    group_to_delete_id = None
    if temp_species_id == "TEST01": # only if the test species was TEST01
        groups_of_test_species_for_del, gs_status_del = client.get_groups_for_species(temp_species_id)
        if gs_status_del == 200:
            for g in groups_of_test_species_for_del:
                if g['group_name'] == "Alpha Test Unit":
                    group_to_delete_id = g['group_id']
                    break

    if group_to_delete_id:
        print(f"\nCleaning up: Deleting test group ID {group_to_delete_id}...")
        del_g_res, del_g_stat = client.delete_group(group_to_delete_id)
        if del_g_stat == 200:
            print(f"Successfully deleted group ID {group_to_delete_id}.")
        else:
            print(f"Error deleting group ID {group_to_delete_id}: {del_g_res} (Status: {del_g_stat})")

    if temp_species_id:
        print(f"\nCleaning up: Deleting test species ID {temp_species_id}...")
        del_s_res, del_s_stat = client.delete_species(temp_species_id)
        if del_s_stat == 200:
            print(f"Successfully deleted species ID {temp_species_id}.")
        elif del_s_stat == 409: # Conflict, likely due to existing groups not cleaned up by this script
             print(f"Could not delete species ID {temp_species_id} due to existing dependencies (e.g. groups not deleted by this script): {del_s_res}")
        else:
            print(f"Error deleting species ID {temp_species_id}: {del_s_res} (Status: {del_s_stat})")

    print("\nDemonstration finished.")

if __name__ == "__main__":
    # First, ensure the backend is running.
    # You might need to run `python backend/app.py` in another terminal.
    print("Please ensure the backend server (backend/app.py) is running before starting the demo.")
    input("Press Enter to continue once the server is running...")
    demonstrate_client()
