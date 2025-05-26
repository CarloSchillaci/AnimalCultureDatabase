from acdb_client.client import ACDBClient

def main():
    # Initialize the client
    client = ACDBClient(base_url="http://localhost:5000/api")
    
    # Get and print some basic statistics
    print("Species Statistics:")
    class_stats = client.get_class_stats()
    for class_name, count in class_stats.items():
        print(f"{class_name}: {count} species")
    print()
    
    # Get and print all species
    print("All Species:")
    species = client.get_all_species()
    for s in species:
        print(f"{s['common_name']} ({s['species_id']})")
    print()
    
    # Get and print all groups
    print("All Groups:")
    groups = client.get_all_groups()
    for g in groups:
        print(f"Group {g.get('group_id', 'N/A')}: Size: {g.get('size', 'N/A')}")
    print()
    
    # Get and print all behaviors
    print("All Behaviors:")
    behaviors = client.get_all_behaviors()
    for b in behaviors:
        print(f"Behavior {b['behavior_id']}: {b['behavior']}")
    print()
    
    # Create visualization
    print("Creating visualization...")
    client.plot_class_distribution()

if __name__ == '__main__':
    main() 