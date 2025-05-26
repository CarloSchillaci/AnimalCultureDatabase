# Animal Culture Database (ACDB)

The Animal Culture Database (ACDB) is a web service and client library designed to provide easy access to data about animal cultural behaviors. The database includes descriptions of behaviors from various species, covering aspects such as vocal communication, migration, predator defense, foraging practices, habitat alteration, play, mating displays, and other social behaviors.

## Features

### Backend Web Service
- RESTful API built with Flask
- SQLite database integration
- CRUD operations for species, groups, behaviors, and sources
- Advanced querying and data aggregation capabilities
- Statistical analysis endpoints

### Client Library
- Easy-to-use Python interface to the ACDB API
- Data visualization tools using matplotlib and seaborn
- Comprehensive data analysis methods
- Type hints for better IDE support

## Installation

### Backend

1. Clone the repository:
```bash
git clone https://github.com/carlo/acdb.git
cd acdb
```

2. Create a virtual environment and activate it:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Run the Flask application:
```bash
python -m acdb.backend.app
```

### Client Library

Install the client library using pip:
```bash
pip install acdb-client
```

## Usage

### Using the Client Library

```python
from acdb_client.client import ACDBClient

# Initialize the client
client = ACDBClient()

# Get all species
species = client.get_all_species()

# Get behaviors for a specific group
behaviors = client.get_behaviors_by_group(group_id=1)

# Search for behaviors
results = client.search_behaviors("foraging")

# Create visualizations
client.plot_species_by_class()
client.plot_behavior_timeline()
client.plot_transmission_types()
client.plot_group_size_distribution()
```

### API Endpoints

#### Species
- `GET /api/species/` - Get all species
- `GET /api/species/<species_id>` - Get a specific species
- `GET /api/species/class/<class_name>` - Get species by class
- `GET /api/species/stats/class` - Get species distribution statistics

#### Groups
- `GET /api/groups/` - Get all groups
- `GET /api/groups/<group_id>` - Get a specific group
- `GET /api/groups/species/<species_id>` - Get groups by species
- `GET /api/groups/stats/size` - Get group size statistics

#### Behaviors
- `GET /api/behaviors/` - Get all behaviors
- `GET /api/behaviors/<behavior_id>` - Get a specific behavior
- `GET /api/behaviors/group/<group_id>` - Get behaviors by group
- `GET /api/behaviors/stats/transmission` - Get behavior transmission statistics
- `GET /api/behaviors/search?q=<query>` - Search behaviors
- `GET /api/behaviors/timeline` - Get behavior timeline

#### Sources
- `GET /api/sources/` - Get all sources
- `GET /api/sources/<source_id>` - Get a specific source
- `GET /api/sources/year/<year>` - Get sources by year
- `GET /api/sources/stats/years` - Get source year statistics

## Data Structure

The database consists of four main tables:

1. **Species**: Contains taxonomic data and social structure information
2. **Groups**: Information about specific groups of animals
3. **Behaviors**: Details about cultural behaviors and their transmission
4. **Sources**: References to primary sources

## Contributing

We welcome contributions! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

Thanks to the authors of the original dataset:
Basava, Kiran Chetana; Alam, Md Nafis Ul; Martinet, Kristen; Roberts, Liam; Cherry, Paige; Garcia-Verdugo, Hector; et al. (2025). The Animal Culture Database (ACDB) v1.0.0 data and code. University of Arizona Research Data Repository. Dataset. https://doi.org/10.25422/azu.data.28850996.v1
