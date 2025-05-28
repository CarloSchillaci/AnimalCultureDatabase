from acdb_client.client import ACDBClient

def main():
    # Initialize the client
    client = ACDBClient(base_url="http://localhost:8080/api")
    
    print("=== Animal Culture Database Analysis ===\n")
    
    # List all available species IDs
    print("\nListing all available species IDs...")
    species = client.get_all_species()
    print("\nAvailable Species:")
    print("=" * 80)
    for s in species:
        print(f"ID: {s['id']:3d} | Canonical ID: {s['canonical_id']:30s} | {s['common_name']}")
    print("=" * 80)
    print(f"\nTotal species: {len(species)}")
    
    # Example of getting a species by numeric ID vs canonical ID
    print("\nExample: Getting species information in two ways:")
    
    # 1. Using numeric ID
    first_species = species[0]
    numeric_id = first_species['id']
    print(f"\n1. Using numeric ID ({numeric_id}):")
    species_by_id = client.get_species(numeric_id)
    print(f"Found: {species_by_id['common_name']} ({species_by_id['canonicalName']})")
    
    # 2. Using canonical ID
    canonical_id = first_species['canonical_id']
    print(f"\n2. Using canonical ID ({canonical_id}):")
    species_by_canonical = client.get_species_by_canonical_id(canonical_id)
    print(f"Found: {species_by_canonical['common_name']} ({species_by_canonical['canonicalName']})")
    
    input("\nPress Enter to continue with behavior IDs...")
    
    # List all available behavior IDs
    print("\nListing all available behavior IDs...")
    client.list_behavior_ids()
    input("\nPress Enter to continue with visualizations...")
    
    # Taxonomic Visualizations
    print("\n1. Just showing Phylum Distribution (pie chart)...")
    client.plot_phylum_distribution()
    input("\nPress Enter to continue...")
    
    print("\n2. Just showing Class Distribution (horizontal bar chart)...")
    client.plot_class_distribution()
    input("\nPress Enter to continue...")
    
    print("\n3. Just showing Family Distribution (treemap)...")
    client.plot_family_distribution()
    input("\nPress Enter to continue...")
    
    print("\n4. Just showing Genus-Behavior Correlation...")
    client.plot_genus_behavior_correlation()
    input("\nPress Enter to continue...")
    
    # Behavior Analysis
    print("\n5. Just showing Species Behavior Counts...")
    client.plot_species_behavior_counts()
    input("\nPress Enter to continue...")
    
    print("\n6. Just showing Transmission Types Distribution...")
    client.plot_transmission_distribution()
    input("\nPress Enter to continue...")
    
    print("\n7. Just showing Geographic Distribution...")
    client.plot_geographic_distribution()
    print("Open 'behavior_map.html' in a web browser to view the interactive map.")
    input("\nPress Enter to continue...")
    
    # Text-based Analysis
    print("\n8. Showing a single behavior example (ID: 2)...")
    client.show_single_behavior(2)
    input("\nPress Enter to continue...")
    
    print("\n9. Searching behaviors with term 'tool'...")
    client.search_behavior_catalog('tool')
    
    print("\nAvailable Methods:")
    print("1. plot_phylum_distribution() - Pie chart of phyla")
    print("2. plot_class_distribution() - Bar chart of classes")
    print("3. plot_family_distribution() - Treemap of families")
    print("4. plot_genus_behavior_correlation() - Top genera by behaviors")
    print("5. plot_species_behavior_counts() - Top species by behaviors")
    print("6. plot_transmission_distribution() - Distribution of transmission types")
    print("7. plot_geographic_distribution() - Interactive map")
    print("8. show_single_behavior(behavior_id) - Details of one behavior")
    print("9. search_behavior_catalog(query) - Search behaviors")
    print("10. show_behavior_catalog() - Full catalog of all behaviors")

if __name__ == '__main__':
    main() 