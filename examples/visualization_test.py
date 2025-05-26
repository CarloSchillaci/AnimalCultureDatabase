from acdb_client.client import ACDBClient

def test_all_visualizations():
    # Initialize the client
    client = ACDBClient(base_url="http://localhost:5000/api")
    
    print("=== Testing All Visualization Functions ===\n")
    
    # 1. Taxonomic Distributions
    print("1. Testing Phylum Distribution...")
    client.plot_phylum_distribution()
    input("\nPress Enter to continue...")
    
    print("\n2. Testing Class Distribution...")
    client.plot_class_distribution()
    input("\nPress Enter to continue...")
    
    print("\n3. Testing Family Distribution...")
    client.plot_family_distribution()
    input("\nPress Enter to continue...")
    
    print("\n4. Testing Genus-Behavior Correlation...")
    client.plot_genus_behavior_correlation()
    input("\nPress Enter to continue...")
    
    # 2. Behavior Analysis
    print("\n5. Testing Species-Behavior Counts...")
    client.plot_species_behavior_counts()
    input("\nPress Enter to continue...")
    
    print("\n6. Testing Transmission Distribution...")
    client.plot_transmission_distribution()
    input("\nPress Enter to continue...")
    
    # 3. Geographic Distribution
    print("\n7. Testing Geographic Distribution...")
    client.plot_geographic_distribution()
    input("\nPress Enter to continue...")
    
    # 4. Behavior Catalog
    print("\n8. Testing Single Behavior Display...")
    # Get first behavior ID from the list
    behaviors = client.get_all_behaviors()
    if behaviors:
        first_behavior = behaviors[0]
        client.show_single_behavior(first_behavior['behavior_id'])
    input("\nPress Enter to continue...")
    
    print("\n9. Testing Behavior Search...")
    client.search_behavior_catalog("vocalization")  # Example search term
    input("\nPress Enter to continue...")
    
    print("\n10. Testing Full Behavior Catalog...")
    client.show_behavior_catalog()
    
    print("\nAll visualization tests completed!")

if __name__ == "__main__":
    test_all_visualizations() 