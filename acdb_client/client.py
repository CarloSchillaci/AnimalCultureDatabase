# ACDB Python client library
# Provides programmatic access to the Animal Culture Database API

from typing import Dict, List, Optional
import requests
import logging
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
import numpy as np
from collections import Counter, defaultdict
import networkx as nx
import squarify

class ACDBClient:
    """Client for interacting with the Animal Culture Database (ACDB) API."""
    
    def __init__(self, base_url: str = 'http://localhost:5000'):
        """Initialize client with API base URL."""
        self.base_url = base_url.rstrip('/')

    def _get(self, endpoint: str) -> Dict:
        """Make GET request to API endpoint."""
        try:
            response = requests.get(f"{self.base_url}/api/{endpoint}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"API request failed: {e}")
            raise

    def _post(self, endpoint: str, data: Dict) -> Dict:
        """Make POST request to API endpoint."""
        try:
            response = requests.post(
                f"{self.base_url}/api/{endpoint}",
                json=data
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"API request failed: {e}")
            raise

    def _put(self, endpoint: str, data: Dict) -> Dict:
        """Make PUT request to API endpoint."""
        try:
            response = requests.put(
                f"{self.base_url}/api/{endpoint}",
                json=data
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"API request failed: {e}")
            raise

    def _delete(self, endpoint: str) -> Dict:
        """Make DELETE request to API endpoint."""
        try:
            response = requests.delete(f"{self.base_url}/api/{endpoint}")
            response.raise_for_status()
            return response.json()
        except requests.exceptions.RequestException as e:
            logging.error(f"API request failed: {e}")
            raise

    # Species methods
    def get_all_species(self) -> List[Dict]:
        """Get all species."""
        return self._get("species")
    
    def get_species(self, species_id: str) -> Dict:
        """Get a specific species by ID."""
        return self._get(f"species/{species_id}")
    
    def get_species_by_class(self, class_name: str) -> List[Dict]:
        """Get all species in a taxonomic class."""
        return self._get(f"species/class/{class_name}")
    
    def get_class_stats(self) -> Dict[str, int]:
        """Get count of species by taxonomic class."""
        return self._get("species/stats/class")
    
    # Group methods
    def get_all_groups(self) -> List[Dict]:
        """Get all groups from the database."""
        return self._get("groups")
    
    def get_group(self, group_id: int) -> Dict:
        """Get a specific group by ID."""
        return self._get(f"groups/{group_id}")
    
    def get_groups_by_species(self, species_id: str) -> List[Dict]:
        """Get all groups for a species."""
        return self._get(f"groups/species/{species_id}")
    
    def get_behaviors_by_group(self, group_id: int) -> List[Dict]:
        """Get behaviors for a specific group."""
        return self._get(f"groups/{group_id}/behaviors")
    
    # Behavior methods
    def get_all_behaviors(self) -> List[Dict]:
        """Get all behaviors with pagination."""
        all_behaviors = []
        page = 1
        while True:
            response = self._get(f"behaviors/?page={page}")
            if not response:  # Empty list means no more behaviors
                break
            all_behaviors.extend(response)
            page += 1
        return all_behaviors
    
    def get_behavior(self, behavior_id: int) -> Dict:
        """Get a specific behavior by ID."""
        return self._get(f"behaviors/{behavior_id}")
    
    def search_behaviors(self, query: str) -> List[Dict]:
        """Search behaviors by query string."""
        return self._get(f"behaviors/search?q={query}")
    
    def get_transmission_stats(self) -> Dict:
        """Get behavior transmission statistics."""
        return self._get("behaviors/transmission_stats")
    
    def get_domain_stats(self) -> Dict:
        """Get counts of behaviors by domain."""
        return self._get("behaviors/stats/domain")
    
    def get_behavior_timeline(self) -> List[Dict]:
        """Get behavior counts by year."""
        return self._get("behaviors/timeline")
    
    def get_species_by_canonical_id(self, canonical_id: str) -> Optional[Dict]:
        """Get a specific species by its canonical ID (e.g. 'Berardius_bairdii').

        Args:
            canonical_id: Canonical ID of the species (e.g. 'Berardius_bairdii')
        Returns:
            Species data if found, None if not found
        """
        species = self.get_all_species()
        for s in species:
            if s['canonical_id'] == canonical_id:
                return s
        return None
    
    def create_species(self, species_data: Dict) -> Dict:
        """Create a new species."""
        return self._post("species", species_data)
    
    def update_species(self, species_id: int, species_data: Dict) -> Dict:
        """Update an existing species."""
        return self._put(f"species/{species_id}", species_data)
    
    def delete_species(self, species_id: int) -> Dict:
        """Delete a species."""
        return self._delete(f"species/{species_id}")
    
    # Visualization methods
    def plot_class_distribution(self) -> None:
        """Plot only the distribution of species across classes as a horizontal bar chart."""
        species = self.get_all_species()
        class_counts = Counter(s['Class'] for s in species if s.get('Class'))
        
        plt.figure(figsize=(12, 8))
        class_items = sorted(class_counts.items(), key=lambda x: x[1], reverse=True)
        plt.barh([x[0] for x in class_items], [x[1] for x in class_items])
        plt.title('Distribution by Class')
        plt.xlabel('Number of Species')
        plt.ylabel('Class')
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

    # Advanced Visualization and Analysis Methods
    def plot_species_by_class_pie(self) -> None:
        """Plot the distribution of species across classes as a pie chart."""
        stats = self.get_class_stats()
        plt.figure(figsize=(10, 8))
        plt.pie(list(stats.values()), labels=list(stats.keys()), autopct='%1.1f%%')
        plt.title('Distribution of Species by Class')
        plt.axis('equal')
        plt.show()
    
    def plot_behavior_heatmap(self) -> None:
        """Create a heatmap of behaviors across species and transmission types."""
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        
        # Create group to species mapping
        group_species = {g['group_id']: g['canonical_species_id'] for g in groups}
        
        # Extract unique species and transmission types
        species_ids = set()
        transmission_types = {'vertical', 'horizontal', 'oblique'}
        
        # Get species IDs through groups
        for behavior in behaviors:
            if behavior['group_id'] in group_species:
                species_ids.add(group_species[behavior['group_id']])
        
        # Create matrix
        matrix = np.zeros((len(species_ids), len(transmission_types)))
        species_list = sorted(list(species_ids))
        trans_list = sorted(list(transmission_types))
        
        # Fill matrix
        for behavior in behaviors:
            if behavior['group_id'] in group_species:
                species_id = group_species[behavior['group_id']]
                i = species_list.index(species_id)
                
                # Count each transmission type
                for j, trans_type in enumerate(trans_list):
                    if behavior.get(trans_type):
                        matrix[i, j] += 1
        
        # Create heatmap
        plt.figure(figsize=(12, 8))
        sns.heatmap(matrix, xticklabels=trans_list, yticklabels=species_list, 
                   cmap='YlOrRd', annot=True, fmt='g')
        plt.title('Behavior Distribution: Species vs Transmission Types')
        plt.xlabel('Transmission Type')
        plt.ylabel('Species ID')
        plt.tight_layout()
        plt.show()

    def analyze_behavior_patterns(self) -> Dict:
        """Analyze patterns in behavioral data and return statistics."""
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        species = self.get_all_species()
        
        group_dict = {g['group_id']: g.get('canonical_species_id') for g in groups if g.get('canonical_species_id')}
        species_dict = {s.get('canonical_id'): s.get('common_name') for s in species if s.get('canonical_id')}
        
        analysis = {
            'total_behaviors': len(behaviors),
            'behaviors_per_species': Counter(),
            'transmission_types': Counter(),
            'most_common_behaviors': Counter(),
            'species_with_most_behaviors': []
        }
        
        for behavior in behaviors:
            group_id = behavior.get('group_id')
            canonical_species_id = group_dict.get(group_id)
            if canonical_species_id:
                species_name = species_dict.get(canonical_species_id, canonical_species_id) # Fallback to canonical_id if common name not found
                analysis['behaviors_per_species'][species_name] += 1
            
            if behavior.get('vertical'): analysis['transmission_types']['vertical'] += 1
            if behavior.get('horizontal'): analysis['transmission_types']['horizontal'] += 1
            if behavior.get('oblique'): analysis['transmission_types']['oblique'] += 1
            
            analysis['most_common_behaviors'][behavior.get('behavior', 'Unknown Behavior')[:50] + '...'] += 1
        
        analysis['species_with_most_behaviors'] = analysis['behaviors_per_species'].most_common(5)
        return analysis

    def plot_behavior_trends(self) -> None:
        """Plot multiple behavior-related trends in a single figure."""
        analysis = self.analyze_behavior_patterns()
        
        # Create a figure with subplots
        fig = plt.figure(figsize=(20, 10))
        
        # 1. Species with most behaviors
        plt.subplot(1, 2, 1)
        species_names = [x[0] for x in analysis['species_with_most_behaviors']]
        behavior_counts = [x[1] for x in analysis['species_with_most_behaviors']]
        sns.barplot(x=behavior_counts, y=species_names)
        plt.title('Top 5 Species by Number of Behaviors')
        plt.xlabel('Number of Behaviors')
        
        # 2. Transmission types distribution
        plt.subplot(1, 2, 2)
        trans_types = list(analysis['transmission_types'].keys())
        trans_counts = list(analysis['transmission_types'].values())
        sns.barplot(x=trans_types, y=trans_counts)
        plt.title('Distribution of Transmission Types')
        plt.xticks(rotation=45)
        
        plt.tight_layout()
        plt.show()

    def generate_summary_report(self) -> None:
        """Generate and print a comprehensive summary report of the database."""
        analysis = self.analyze_behavior_patterns()
        stats = self.get_class_stats()
        
        print("=== Animal Culture Database Summary Report ===\n")
        
        print("Species Distribution:")
        for class_name, count in stats.items():
            print(f"  {class_name}: {count} species")
        print()
        
        print("Behavior Statistics:")
        print(f"  Total Behaviors: {analysis['total_behaviors']}")
        print("\nTop 5 Species by Number of Behaviors:")
        for species, count in analysis['species_with_most_behaviors']:
            print(f"  {species}: {count} behaviors")
        print("\nTransmission Types Distribution:")
        for trans_type, count in analysis['transmission_types'].items():
            print(f"  {trans_type}: {count} behaviors")
        print("\nAverage Behaviors per Species: {:.2f}".format(
            analysis['total_behaviors'] / len(stats)
        ))
        
        # Create visualizations
        self.plot_species_by_class_pie()
        self.plot_behavior_trends()
        self.plot_behavior_heatmap()

    def plot_behavior_network(self) -> None:
        """Create a network visualization showing relationships between species, behaviors, and transmission types."""
        # Get data
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        species = self.get_all_species()
        
        # Create lookups
        group_species = {g['group_id']: g['canonical_species_id'] for g in groups}
        species_names = {s['canonical_id']: s['common_name'] for s in species}
        
        # Create graph
        G = nx.Graph()
        
        # Add species nodes
        for s in species:
            G.add_node(s['canonical_id'], type='species', name=s['common_name'])
        
        # Add behavior nodes and edges
        for b in behaviors:
            behavior_id = f"B{b['behavior_id']}"
            G.add_node(behavior_id, type='behavior', name=b['behavior'])
            
            # Connect behavior to species
            if b['group_id'] in group_species:
                species_id = group_species[b['group_id']]
                G.add_edge(species_id, behavior_id)
                
                # Add transmission type nodes and edges
                for trans_type in ['vertical', 'horizontal', 'oblique']:
                    if b.get(trans_type):
                        trans_node = f"{behavior_id}_{trans_type}"
                        G.add_node(trans_node, type='transmission', name=trans_type)
                        G.add_edge(behavior_id, trans_node)
        
        # Create layout
        pos = nx.spring_layout(G)
        
        # Plot
        plt.figure(figsize=(15, 10))
        
        # Draw species nodes
        species_nodes = [n for n, d in G.nodes(data=True) if d['type'] == 'species']
        nx.draw_networkx_nodes(G, pos, nodelist=species_nodes, node_color='lightblue', 
                             node_size=1000, alpha=0.7)
        
        # Draw behavior nodes
        behavior_nodes = [n for n, d in G.nodes(data=True) if d['type'] == 'behavior']
        nx.draw_networkx_nodes(G, pos, nodelist=behavior_nodes, node_color='lightgreen',
                             node_size=800, alpha=0.7)
        
        # Draw transmission nodes
        trans_nodes = [n for n, d in G.nodes(data=True) if d['type'] == 'transmission']
        nx.draw_networkx_nodes(G, pos, nodelist=trans_nodes, node_color='pink',
                             node_size=500, alpha=0.7)
        
        # Draw edges
        nx.draw_networkx_edges(G, pos, alpha=0.5)
        
        # Add labels
        labels = {n: d['name'] for n, d in G.nodes(data=True)}
        nx.draw_networkx_labels(G, pos, labels, font_size=8)
        
        plt.title('Behavior Network: Species, Behaviors, and Transmission Types')
        plt.legend(['Species', 'Behaviors', 'Transmission Types'])
        plt.axis('off')
        plt.tight_layout()
        plt.show()

    def plot_behavior_analysis(self) -> None:
        """Create a comprehensive visualization of behavior patterns and evidence."""
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        species = self.get_all_species()
        
        # Create species lookup
        group_species = {g['group_id']: g['species_id'] for g in groups}
        species_names = {s['species_id']: s['common_name'] for s in species}
        
        # Organize behaviors by domain
        domain_behaviors = {}
        for b in behaviors:
            domains = b.get('domains', 'Unknown').split(',')
            for domain in domains:
                domain = domain.strip()
                if domain not in domain_behaviors:
                    domain_behaviors[domain] = []
                
                # Get species name
                species_id = group_species.get(b['group_id'])
                species_name = species_names.get(species_id, 'Unknown Species')
                
                # Add behavior with evidence
                behavior_info = {
                    'name': b['behavior'],
                    'species': species_name,
                    'description': b['behavior_description'],
                    'evidence': {
                        'vertical': b.get('vertical_evidence'),
                        'horizontal': b.get('horizontal_evidence'),
                        'oblique': b.get('oblique_evidence'),
                        'domain': b.get('domains_evidence')
                    },
                    'start_date': b.get('start_date'),
                    'end_date': b.get('end_date')
                }
                domain_behaviors[domain].append(behavior_info)
        
        # Create visualization
        num_domains = len(domain_behaviors)
        fig = plt.figure(figsize=(15, num_domains * 3))
        gs = plt.GridSpec(num_domains, 2, width_ratios=[2, 1])
        
        for idx, (domain, behaviors) in enumerate(domain_behaviors.items()):
            # Left subplot: Timeline of behaviors in this domain
            ax1 = plt.subplot(gs[idx, 0])
            
            # Plot behaviors on timeline
            y_positions = range(len(behaviors))
            for i, b in enumerate(behaviors):
                if b['start_date']:
                    ax1.plot([b['start_date'], b.get('end_date', 2025)], [i, i], 
                            linewidth=2, label=b['species'])
                    ax1.scatter(b['start_date'], i, zorder=5)
                    
                    # Add behavior name and species
                    ax1.text(b['start_date'], i, f" {b['name']}\n ({b['species']})", 
                            verticalalignment='center')
            
            ax1.set_yticks([])
            ax1.set_title(f'Domain: {domain}')
            ax1.set_xlabel('Year')
            ax1.grid(True, alpha=0.3)
            
            # Right subplot: Evidence summary
            ax2 = plt.subplot(gs[idx, 1])
            evidence_types = ['vertical', 'horizontal', 'oblique', 'domain']
            evidence_counts = [sum(1 for b in behaviors if b['evidence'][e]) 
                             for e in evidence_types]
            
            bars = ax2.barh(evidence_types, evidence_counts)
            ax2.set_title('Evidence Types')
            
            # Add percentage labels
            total = len(behaviors)
            for i, bar in enumerate(bars):
                width = bar.get_width()
                percentage = (width / total) * 100 if total > 0 else 0
                ax2.text(width, bar.get_y() + bar.get_height()/2,
                        f' {percentage:.0f}%',
                        va='center')
        
        plt.tight_layout()
        plt.show()

    def show_behavior_details(self) -> None:
        """Display detailed information about behaviors in a clear, readable format."""
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        species = self.get_all_species()
        sources = self.get_all_sources()
        
        # Create lookups
        group_species = {g['group_id']: g['species_id'] for g in groups}
        species_names = {s['species_id']: s['common_name'] for s in species}
        source_info = {s['source_id']: s for s in sources}
        
        # Create figure with scrollable text
        fig = plt.figure(figsize=(15, 10))
        ax = fig.add_subplot(111)
        ax.axis('off')
        
        # Create text display
        full_text = []
        for i, b in enumerate(behaviors, 1):
            # Get species name
            species_id = group_species.get(b['group_id'])
            species_name = species_names.get(species_id, 'Unknown Species')
            
            # Format temporal information
            temporal = f"[{b.get('start_date', 'Unknown')} - {b.get('end_date', 'Present')}]"
            
            # Get source details
            source = source_info.get(b.get('behavior_source', ''), {})
            source_text = f"{source.get('authors', 'Unknown')} ({source.get('year', 'n.d.')})"
            if source.get('doi'):
                source_text += f"\nDOI: {source['doi']}"
            
            # Format behavior text
            behavior_text = (
                f"Behavior #{i}: {b['behavior']}\n"
                f"Species: {species_name}\n"
                f"Time Period: {temporal}\n"
                f"Description: {b.get('behavior_description', 'No description available')}\n"
                f"Source: {source_text}\n"
            )
            
            # Add transmission information if available
            transmission_info = []
            if b.get('vertical'):
                transmission_info.append(f"Vertical: {b.get('vertical_evidence', 'No evidence provided')}")
            if b.get('horizontal'):
                transmission_info.append(f"Horizontal: {b.get('horizontal_evidence', 'No evidence provided')}")
            if b.get('oblique'):
                transmission_info.append(f"Oblique: {b.get('oblique_evidence', 'No evidence provided')}")
            
            if transmission_info:
                behavior_text += "Transmission Evidence:\n- " + "\n- ".join(transmission_info) + "\n"
            
            behavior_text += "\n" + "=" * 80 + "\n\n"  # Separator
            full_text.append(behavior_text)
        
        # Display text with scrollbar
        text_box = ax.text(0, 1, "\n".join(full_text),
                          fontsize=10, fontfamily='monospace',
                          verticalalignment='top',
                          bbox=dict(facecolor='white', alpha=0.8, pad=10))
        
        plt.tight_layout()
        plt.show()

    def show_behavior_catalog(self) -> None:
        """Display a well-organized catalog of behaviors grouped by species."""
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        species_list = self.get_all_species()
        sources = self.get_all_sources()
        
        group_species = {g.get('group_id'): g.get('canonical_species_id') for g in groups if g.get('group_id') and g.get('canonical_species_id')}
        species_names = {s.get('canonical_id'): s.get('common_name') for s in species_list if s.get('canonical_id')}
        source_info = {s.get('source_id'): s for s in sources if s.get('source_id')}
        
        species_behaviors = defaultdict(list)
        for b in behaviors:
            canonical_species_id = group_species.get(b.get('group_id'))
            species_name = species_names.get(canonical_species_id, 'Unknown Species') if canonical_species_id else 'Unknown Species'
            
            if species_name not in species_behaviors:
                species_behaviors[species_name] = []
            species_behaviors[species_name].append(b)
        
        sorted_species_names = sorted(species_behaviors.keys())
        
        full_text = []
        for species_name_key in sorted_species_names:
            full_text.append(f"\n{'=' * 80}")
            full_text.append(f"Species: {species_name_key}")
            full_text.append('=' * 80 + "\n")
            
            sorted_behaviors = sorted(species_behaviors[species_name_key], key=lambda x: x.get('behavior_id', 0))
            
            for b_item in sorted_behaviors:
                temporal = f"[{b_item.get('start_date', 'Unknown')} - {b_item.get('end_date', 'Present')}]"
                source_details = source_info.get(b_item.get('behavior_source', ''), {})
                source_text = f"{source_details.get('authors', 'Unknown')} ({source_details.get('year', 'n.d.')})"
                if source_details.get('doi'): source_text += f"\nDOI: {source_details['doi']}"
                
                behavior_text = [
                    f"Behavior #{b_item.get('behavior_id', 'N/A')}: {b_item.get('behavior', 'N/A')}",
                    f"Time Period: {temporal}",
                    f"Description: {b_item.get('behavior_description', 'No description available')}",
                    f"Source: {source_text}"
                ]
                
                transmission_info = []
                if b_item.get('vertical'): transmission_info.append(f"Vertical: {b_item.get('vertical_evidence', 'No evidence provided')}")
                if b_item.get('horizontal'): transmission_info.append(f"Horizontal: {b_item.get('horizontal_evidence', 'No evidence provided')}")
                if b_item.get('oblique'): transmission_info.append(f"Oblique: {b_item.get('oblique_evidence', 'No evidence provided')}")
                
                if transmission_info: behavior_text.extend(["Transmission Evidence:"] + [f"- {info}" for info in transmission_info])
                
                full_text.append("\n".join(behavior_text))
                full_text.append("-" * 40 + "\n")
        
        with open('behavior_catalog.txt', 'w') as f:
            f.write("\n".join(full_text))
        
        print(f"\nBehavior catalog has been saved to 'behavior_catalog.txt'")
        print("The catalog is organized by species and includes detailed information about each behavior.")

    def search_behavior_catalog(self, query: str) -> None:
        """Search through behaviors and display matching entries."""
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        species_list = self.get_all_species()
        sources = self.get_all_sources()
        
        group_species = {g.get('group_id'): g.get('canonical_species_id') for g in groups if g.get('group_id') and g.get('canonical_species_id')}
        species_names = {s.get('canonical_id'): s.get('common_name') for s in species_list if s.get('canonical_id')}
        source_info = {s.get('source_id'): s for s in sources if s.get('source_id')}
        
        matches = []
        query_lower = query.lower()
        for b in behaviors:
            if (query_lower in b.get('behavior', '').lower() or 
                query_lower in b.get('behavior_description', '').lower() or
                query_lower in str(b.get('vertical_evidence', '')).lower() or
                query_lower in str(b.get('horizontal_evidence', '')).lower() or
                query_lower in str(b.get('oblique_evidence', '')).lower()):
                matches.append(b)
        
        if not matches: print(f"\nNo behaviors found matching '{query}'"); return
        
        print(f"\nFound {len(matches)} matching behaviors:\n")
        for b_item in matches:
            canonical_species_id = group_species.get(b_item.get('group_id'))
            species_name = species_names.get(canonical_species_id, 'Unknown Species') if canonical_species_id else 'Unknown Species'
            temporal = f"[{b_item.get('start_date', 'Unknown')} - {b_item.get('end_date', 'Present')}]"
            source_details = source_info.get(b_item.get('behavior_source', ''), {})
            source_text = f"{source_details.get('authors', 'Unknown')} ({source_details.get('year', 'n.d.')})"
            if source_details.get('doi'): source_text += f"\nDOI: {source_details['doi']}"
            
            print(f"Behavior #{b_item.get('behavior_id', 'N/A')}: {b_item.get('behavior', 'N/A')}")
            print(f"Species: {species_name}")
            print(f"Time Period: {temporal}")
            print(f"Description: {b_item.get('behavior_description', 'No description available')}")
            print(f"Source: {source_text}")
            
            transmission_info = []
            if b_item.get('vertical'): transmission_info.append(f"Vertical: {b_item.get('vertical_evidence', 'No evidence provided')}")
            if b_item.get('horizontal'): transmission_info.append(f"Horizontal: {b_item.get('horizontal_evidence', 'No evidence provided')}")
            if b_item.get('oblique'): transmission_info.append(f"Oblique: {b_item.get('oblique_evidence', 'No evidence provided')}")
            
            if transmission_info: print("\nTransmission Evidence:"); print("\n".join([f"- {info}" for info in transmission_info]))
            print("\n" + "=" * 80 + "\n")

    def show_single_behavior(self, behavior_id: int) -> None:
        """Display detailed information about a single behavior."""
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        species_list = self.get_all_species()
        sources = self.get_all_sources()
        
        behavior_item = None
        for b_iter in behaviors:
            if b_iter.get('behavior_id') == behavior_id:
                behavior_item = b_iter
                break
        
        if not behavior_item: print(f"\nNo behavior found with ID {behavior_id}"); return
        
        group_species = {g.get('group_id'): g.get('canonical_species_id') for g in groups if g.get('group_id') and g.get('canonical_species_id')}
        species_names = {s.get('canonical_id'): s.get('common_name') for s in species_list if s.get('canonical_id')}
        source_info = {s.get('source_id'): s for s in sources if s.get('source_id')}
        
        canonical_species_id = group_species.get(behavior_item.get('group_id'))
        species_name = species_names.get(canonical_species_id, 'Unknown Species') if canonical_species_id else 'Unknown Species'
        temporal = f"[{behavior_item.get('start_date', 'Unknown')} - {behavior_item.get('end_date', 'Present')}]"
        source_details = source_info.get(behavior_item.get('behavior_source', ''), {})
        source_text = f"{source_details.get('authors', 'Unknown')} ({source_details.get('year', 'n.d.')})"
        if source_details.get('doi'): source_text += f"\nDOI: {source_details['doi']}"
        
        print("\n" + "=" * 80)
        print(f"Behavior #{behavior_item.get('behavior_id', 'N/A')}: {behavior_item.get('behavior', 'N/A')}")
        print("=" * 80 + "\n")
        print(f"Species: {species_name}")
        print(f"Time Period: {temporal}")
        print(f"\nDescription:"); print(behavior_item.get('behavior_description', 'No description available'))
        print(f"\nSource:"); print(source_text)
        
        transmission_info = []
        if behavior_item.get('vertical'): transmission_info.append(f"Vertical: {behavior_item.get('vertical_evidence', 'No evidence provided')}")
        if behavior_item.get('horizontal'): transmission_info.append(f"Horizontal: {behavior_item.get('horizontal_evidence', 'No evidence provided')}")
        if behavior_item.get('oblique'): transmission_info.append(f"Oblique: {behavior_item.get('oblique_evidence', 'No evidence provided')}")
        
        if transmission_info: print("\nTransmission Evidence:"); print("\n".join([f"- {info}" for info in transmission_info]))
        print("\n" + "=" * 80)

    def plot_taxonomic_distributions(self) -> None:
        """Create visualizations showing the distribution of species across taxonomic levels."""
        species = self.get_all_species()
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()
        
        # Create species to behavior count mapping
        species_behavior_counts = defaultdict(int)
        group_species = {g['group_id']: g['species_id'] for g in groups}
        for behavior in behaviors:
            if behavior['group_id'] in group_species:
                species_behavior_counts[group_species[behavior['group_id']]] += 1
        
        # Create taxonomic counts
        phylum_counts = Counter(s['Phylum'] for s in species if s.get('Phylum'))
        class_counts = Counter(s['Class'] for s in species if s.get('Class'))
        family_counts = Counter(s['Family'] for s in species if s.get('Family'))
        genus_counts = Counter(s['Genus'] for s in species if s.get('Genus'))
        
        # Create figure with subplots
        fig = plt.figure(figsize=(20, 15))
        
        # 1. Phylum distribution (pie chart)
        ax1 = plt.subplot(2, 2, 1)
        plt.pie(phylum_counts.values(), labels=phylum_counts.keys(), autopct='%1.1f%%')
        plt.title('Distribution by Phylum')
        
        # 2. Class distribution (horizontal bar chart)
        ax2 = plt.subplot(2, 2, 2)
        class_items = sorted(class_counts.items(), key=lambda x: x[1], reverse=True)
        plt.barh([x[0] for x in class_items], [x[1] for x in class_items])
        plt.title('Distribution by Class')
        
        # 3. Family distribution (treemap)
        ax3 = plt.subplot(2, 2, 3)
        family_sizes = [count for count in family_counts.values()]
        family_labels = [f"{name}\n({count} species)" for name, count in family_counts.items()]
        squarify.plot(sizes=family_sizes, label=family_labels, alpha=0.8)
        plt.axis('off')
        plt.title('Distribution by Family')
        
        # 4. Genus and behavior correlation
        ax4 = plt.subplot(2, 2, 4)
        genus_behavior_counts = defaultdict(list)
        for s in species:
            if s.get('Genus') and s['species_id'] in species_behavior_counts:
                genus_behavior_counts[s['Genus']].append(species_behavior_counts[s['species_id']])
        
        # Calculate average behaviors per genus
        genus_avg_behaviors = {
            genus: sum(counts)/len(counts) 
            for genus, counts in genus_behavior_counts.items()
            if counts  # Only include genera with behavior data
        }
        
        # Plot top 10 genera by average behaviors
        top_genera = sorted(genus_avg_behaviors.items(), key=lambda x: x[1], reverse=True)[:10]
        plt.bar([x[0] for x in top_genera], [x[1] for x in top_genera])
        plt.xticks(rotation=45, ha='right')
        plt.title('Top 10 Genera by Average Behaviors')
        plt.ylabel('Average Behaviors per Species')
        
        plt.tight_layout()
        plt.show()
        
        # Print summary statistics
        print("\nTaxonomic Distribution Summary:")
        print(f"Number of Phyla: {len(phylum_counts)}")
        print(f"Number of Classes: {len(class_counts)}")
        print(f"Number of Families: {len(family_counts)}")
        print(f"Number of Genera: {len(genus_counts)}")
        print(f"\nMost Common Classes:")
        for class_name, count in sorted(class_counts.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  {class_name}: {count} species")
        print(f"\nMost Studied Genera (by number of documented behaviors):")
        for genus, avg_behaviors in sorted(genus_avg_behaviors.items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  {genus}: {avg_behaviors:.1f} behaviors per species")

    def plot_geographic_distribution(self) -> None:
        """Create a world map showing the distribution of behaviors across locations."""
        import folium
        from collections import defaultdict
        
        groups = self.get_all_groups()
        species_list = self.get_all_species() # Renamed to avoid conflict
        behaviors = self.get_all_behaviors()
        sources = self.get_all_sources()
        
        species_names_map = {s.get('canonical_id'): s.get('common_name') for s in species_list if s.get('canonical_id')} # Renamed and ensure check
        source_info = {s.get('source_id'): s for s in sources if s.get('source_id')}
        
        location_behaviors = defaultdict(list)
        for group in groups:
            if not group.get('lat') or not group.get('long'):
                continue
            
            group_behaviors_list = [b for b in behaviors if b.get('group_id') == group.get('group_id')] # Renamed and ensure check
            if group_behaviors_list:
                canonical_id = group.get('canonical_species_id')
                species_name = species_names_map.get(canonical_id, 'Unknown Species') if canonical_id else 'Unknown Species'
                location_behaviors[(float(group['lat']), float(group['long']))].extend([
                    {
                        'species': species_name,
                        'group_name': group.get('group_name', 'Unknown Group'),
                        'behavior': b.get('behavior', 'N/A'),
                        'description': b.get('behavior_description', ''),
                        'start_date': b.get('start_date', 'Unknown'),
                        'end_date': b.get('end_date', 'Present'),
                        'source': source_info.get(b.get('behavior_source', ''), {}).get('title', 'Unknown Source')
                    }
                    for b in group_behaviors_list
                ])
        
        if not location_behaviors:
            print("No geographic data available for visualization")
            return
        
        lats = [lat for lat, _ in location_behaviors.keys()]
        lons = [lon for _, lon in location_behaviors.keys()]
        center_lat = sum(lats) / len(lats) if lats else 0
        center_lon = sum(lons) / len(lons) if lons else 0
        
        m = folium.Map(location=[center_lat, center_lon], zoom_start=2)
        
        for (lat, lon), bhvs in location_behaviors.items(): # Renamed behaviors to bhvs
            behaviors_by_species = defaultdict(list)
            for b_item in bhvs: # Renamed b to b_item
                behaviors_by_species[b_item['species']].append(b_item)
            
            popup_content = f"<h4>{len(bhvs)} behaviors at {bhvs[0]['group_name'] if bhvs else 'N/A'}</h4>"
            
            for spcs, spcs_bhvs in behaviors_by_species.items(): # Renamed species to spcs, species_behaviors to spcs_bhvs
                popup_content += f"<div style='margin-top: 10px'><b>{spcs}</b>:"
                popup_content += "<ul style='margin-top: 5px'>"
                for b_detail in spcs_bhvs: # Renamed b to b_detail
                    popup_content += f"<li><b>{b_detail['behavior']}</b><br>"
                    if b_detail['description']: popup_content += f"Description: {b_detail['description']}<br>"
                    popup_content += f"Period: {b_detail['start_date']} - {b_detail['end_date']}<br>"
                    popup_content += f"Source: {b_detail['source']}</li>"
                popup_content += "</ul></div>"
            
            folium.CircleMarker(
                location=[lat, lon],
                radius=min(len(bhvs) * 2, 20),
                popup=folium.Popup(popup_content, max_width=400),
                color='red', fill=True, fill_color='red', fill_opacity=0.7, weight=2
            ).add_to(m)
        
        m.save('behavior_map.html')
        print("\nGeographic distribution map has been saved to 'behavior_map.html'")

    def plot_phylum_distribution(self) -> None:
        """Plot only the distribution of species across phyla as a pie chart."""
        species = self.get_all_species()
        phylum_counts = Counter(s['Phylum'] for s in species if s.get('Phylum'))
        
        plt.figure(figsize=(10, 8))
        plt.pie(phylum_counts.values(), labels=phylum_counts.keys(), autopct='%1.1f%%')
        plt.title('Distribution by Phylum')
        plt.axis('equal')
        plt.show()

    def plot_family_distribution(self) -> None:
        """Plot only the distribution of species across families as a treemap."""
        species = self.get_all_species()
        family_counts = Counter(s['Family'] for s in species if s.get('Family'))
        
        plt.figure(figsize=(12, 8))
        family_sizes = [count for count in family_counts.values()]
        family_labels = [f"{name}\n({count} species)" for name, count in family_counts.items()]
        squarify.plot(sizes=family_sizes, label=family_labels, alpha=0.8)
        plt.axis('off')
        plt.title('Distribution by Family')
        plt.show()

    def plot_genus_behavior_correlation(self) -> None:
        """Plot correlation between genus and number of documented behaviors."""
        species_list = self.get_all_species()
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()

        group_to_canonical_species_id = {g.get('group_id'): g.get('canonical_species_id') for g in groups if g.get('group_id') and g.get('canonical_species_id')}
        species_canonical_to_genus = {s.get('canonical_id'): s.get('Genus') for s in species_list if s.get('canonical_id') and s.get('Genus')}

        genus_behavior_counts = Counter()
        for behavior in behaviors:
            group_id = behavior.get('group_id')
            canonical_species_id = group_to_canonical_species_id.get(group_id)
            if canonical_species_id:
                genus = species_canonical_to_genus.get(canonical_species_id)
                if genus:
                    genus_behavior_counts[genus] += 1
        
        if not genus_behavior_counts:
            print("No data to plot for genus-behavior correlation.")
            return

        sorted_genera = sorted(genus_behavior_counts.items(), key=lambda x: x[1], reverse=True)
        genera = [g[0] for g in sorted_genera]
        counts = [g[1] for g in sorted_genera]
        
        plt.figure(figsize=(12, 6))
        plt.bar(genera, counts)
        plt.xticks(rotation=45, ha='right')
        plt.title('Number of Documented Behaviors by Genus')
        plt.xlabel('Genus')
        plt.ylabel('Number of Behaviors')
        plt.tight_layout()
        plt.show()

    def plot_transmission_distribution(self) -> None:
        """Plot only the distribution of transmission types."""
        analysis = self.analyze_behavior_patterns()
        
        plt.figure(figsize=(10, 6))
        trans_types = list(analysis['transmission_types'].keys())
        trans_counts = list(analysis['transmission_types'].values())
        sns.barplot(x=trans_types, y=trans_counts)
        plt.title('Distribution of Transmission Types')
        plt.xlabel('Transmission Type')
        plt.ylabel('Count')
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.show()

    def plot_species_behavior_counts(self) -> None:
        """Plot the number of documented behaviors for each species."""
        species_list = self.get_all_species()
        behaviors = self.get_all_behaviors()
        groups = self.get_all_groups()

        group_to_canonical_species_id = {g.get('group_id'): g.get('canonical_species_id') for g in groups if g.get('group_id') and g.get('canonical_species_id')}
        species_canonical_to_common_name = {s.get('canonical_id'): s.get('common_name') for s in species_list if s.get('canonical_id')}

        species_behavior_counts = Counter()
        for behavior in behaviors:
            group_id = behavior.get('group_id')
            canonical_species_id = group_to_canonical_species_id.get(group_id)
            if canonical_species_id:
                species_behavior_counts[canonical_species_id] += 1

        if not species_behavior_counts:
            print("No data to plot for species-behavior counts.")
            return

        plot_data = []
        for canonical_id, count in species_behavior_counts.items():
            common_name = species_canonical_to_common_name.get(canonical_id, canonical_id)
            plot_data.append((common_name, count))

        sorted_plot_data = sorted(plot_data, key=lambda x: x[1], reverse=True)
        
        species_names = [item[0] for item in sorted_plot_data]
        counts = [item[1] for item in sorted_plot_data]
        
        plt.figure(figsize=(12, 8))
        plt.bar(species_names, counts)
        plt.xticks(rotation=60, ha='right')
        plt.title('Number of Documented Behaviors by Species')
        plt.xlabel('Species')
        plt.ylabel('Number of Behaviors')
        plt.tight_layout()
        plt.show()

    def list_behavior_ids(self) -> None:
        """List all available behavior IDs with their names."""
        behaviors = self.get_all_behaviors()
        print("\nAvailable Behavior IDs:")
        print("=" * 50)
        for behavior in behaviors:
            print(f"ID: {behavior['behavior_id']:3d} | {behavior['behavior']}")
        print("=" * 50)
        print(f"\nTotal behaviors: {len(behaviors)}")

    def list_species_ids(self) -> None:
        """List all available species IDs with their common names."""
        species = self.get_all_species()
        print("\nAvailable Species IDs:")
        print("=" * 60)
        for s in species:
            print(f"ID: {s['species_id']:3} | {s['common_name']} ({s.get('canonicalName', 'N/A')})")
        print("=" * 60)
        print(f"\nTotal species: {len(species)}") 