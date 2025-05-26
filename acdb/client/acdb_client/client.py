import requests
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from typing import List, Dict, Any, Optional

class ACDBClient:
    """Client for interacting with the Animal Culture Database (ACDB) API."""
    
    def __init__(self, base_url="http://localhost:5000/api"):
        """Initialize the ACDB client.
        
        Args:
            base_url: Base URL of the ACDB API
        """
        self.base_url = base_url.rstrip('/')
        
    def _get(self, endpoint: str) -> Dict:
        """Make a GET request to the API.
        
        Args:
            endpoint: API endpoint to call
            
        Returns:
            JSON response from the API
        """
        endpoint = endpoint.lstrip('/')
        response = requests.get(f"{self.base_url}/{endpoint}")
        response.raise_for_status()
        return response.json()
    
    def _post(self, endpoint: str, data: Dict) -> Dict:
        """Make a POST request to the API.
        
        Args:
            endpoint: API endpoint to call
            data: Data to send in the request
            
        Returns:
            JSON response from the API
        """
        response = requests.post(f"{self.base_url}/{endpoint}", json=data)
        response.raise_for_status()
        return response.json()
    
    def _put(self, endpoint: str, data: Dict) -> Dict:
        """Make a PUT request to the API.
        
        Args:
            endpoint: API endpoint to call
            data: Data to send in the request
            
        Returns:
            JSON response from the API
        """
        response = requests.put(f"{self.base_url}/{endpoint}", json=data)
        response.raise_for_status()
        return response.json()
    
    def _delete(self, endpoint: str) -> Dict:
        """Make a DELETE request to the API.
        
        Args:
            endpoint: API endpoint to call
            
        Returns:
            JSON response from the API
        """
        response = requests.delete(f"{self.base_url}/{endpoint}")
        response.raise_for_status()
        return response.json()
    
    # Species methods
    def get_all_species(self) -> List[Dict]:
        """Get all species from the database."""
        return self._get("species")
    
    def get_species(self, species_id: str) -> Dict:
        """Get a specific species by ID."""
        return self._get(f"species/{species_id}")
    
    def create_species(self, species_data: Dict) -> Dict:
        """Create a new species."""
        return self._post("species", species_data)
    
    def update_species(self, species_id: str, species_data: Dict) -> Dict:
        """Update an existing species."""
        return self._put(f"species/{species_id}", species_data)
    
    def delete_species(self, species_id: str) -> Dict:
        """Delete a species."""
        return self._delete(f"species/{species_id}")
    
    def get_class_stats(self) -> Dict[str, int]:
        """Get statistics about species classes."""
        return self._get("species/stats/class")
    
    # Groups methods
    def get_all_groups(self) -> List[Dict]:
        """Get all groups from the database."""
        return self._get("groups")
    
    def get_group(self, group_id: int) -> Dict:
        """Get a specific group by ID."""
        return self._get(f"groups/{group_id}")
    
    def get_groups_by_species(self, species_id: str) -> List[Dict]:
        """Get all groups for a specific species."""
        return self._get(f"groups/species/{species_id}")
    
    def get_behaviors_by_group(self, group_id: int) -> List[Dict]:
        """Get all behaviors for a specific group."""
        return self._get(f"behaviors/group/{group_id}")
    
    # Behaviors methods
    def get_all_behaviors(self) -> List[Dict]:
        """Get all behaviors from the database."""
        return self._get("behaviors")
    
    def get_behavior(self, behavior_id: int) -> Dict:
        """Get a specific behavior by ID."""
        return self._get(f"behaviors/{behavior_id}")
    
    def search_behaviors(self, query: str) -> List[Dict]:
        """Search behaviors by description."""
        return self._get(f"behaviors/search?q={query}")
    
    def get_transmission_stats(self) -> Dict:
        """Get statistics about behavior transmission types."""
        return self._get("behaviors/stats/transmission")
    
    # Visualization methods
    def plot_class_distribution(self) -> None:
        """Plot the distribution of species across classes."""
        stats = self.get_class_stats()
        plt.figure(figsize=(10, 6))
        sns.barplot(x=list(stats.keys()), y=list(stats.values()))
        plt.title("Distribution of Species Across Classes")
        plt.xlabel("Class")
        plt.ylabel("Number of Species")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()
    
    def plot_behavior_timeline(self) -> None:
        """Plot the timeline of behaviors."""
        timeline = self._get("behaviors/timeline")
        df = pd.DataFrame(timeline)
        plt.figure(figsize=(12, 6))
        sns.lineplot(data=df, x='year', y='count')
        plt.title('Behavior Timeline')
        plt.xlabel('Year')
        plt.ylabel('Number of Behaviors')
        plt.tight_layout()
        plt.show()
    
    def plot_transmission_types(self) -> None:
        """Plot the distribution of transmission types."""
        stats = self.get_transmission_stats()
        plt.figure(figsize=(8, 6))
        sns.barplot(x=list(stats.keys()), y=list(stats.values()))
        plt.title('Distribution of Transmission Types')
        plt.xlabel('Transmission Type')
        plt.ylabel('Count')
        plt.tight_layout()
        plt.show()
    
    def plot_group_size_distribution(self) -> None:
        """Plot the distribution of group sizes."""
        stats = self._get("groups/stats/size")
        sizes = [int(k) for k in stats.keys()]
        counts = list(stats.values())
        plt.figure(figsize=(10, 6))
        sns.histplot(data=sizes, weights=counts, bins=30)
        plt.title('Distribution of Group Sizes')
        plt.xlabel('Group Size')
        plt.ylabel('Frequency')
        plt.tight_layout()
        plt.show()

    def get_all_sources(self) -> List[Dict]:
        """Get all sources from the database."""
        return self._get("sources")
    
    def get_source(self, source_id: str) -> Dict:
        """Get a specific source by ID."""
        return self._get(f"sources/{source_id}") 