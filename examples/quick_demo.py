from acdb_client.client import ACDBClient

# Initialize the client
client = ACDBClient()

# Example 1: Just show the phylum distribution pie chart
print("Showing Phylum Distribution...")
client.plot_phylum_distribution()

# Example 2: Just show the class distribution bar chart
print("\nShowing Class Distribution...")
client.plot_class_distribution()

# Example 3: Just show the transmission types
print("\nShowing Transmission Types Distribution...")
client.plot_transmission_distribution() 