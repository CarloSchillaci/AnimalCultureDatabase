# Animal Culture Database (ACDB)

The Animal Culture Database (ACDB) is a web service and client library designed to provide easy access to data about animal cultural behaviors. The database includes descriptions of behaviors from various species, covering aspects such as vocal communication, migration, predator defense, foraging practices, habitat alteration, play, mating displays, and other social behaviors.

## Quick Start

### Installation
1. Clone the repository:
```bash
git clone https://github.com/carlo/acdb.git
cd acdb
```

2. Create and activate virtual environment:
```bash
python3 -m venv .venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -e .
```

4. Start the application (includes database initialization):
```bash
./start.sh
```

The server will start at http://localhost:5000

## Troubleshooting

### Port in Use
If you see "Address already in use" error when starting the server:

1. Use the start script which automatically handles process cleanup:
```bash
./start.sh
```

2. Or manually:
   - Kill Python processes: `pkill -f python`
   - Kill processes on port 5000: `lsof -ti:5000 | xargs kill -9`
   - On macOS, if port 5000 is in use by AirPlay:
     - Disable AirPlay Receiver in System Preferences -> General -> AirDrop & Handoff

### Virtual Environment
Always use the `.venv` virtual environment:
```bash
# Activate the virtual environment
source .venv/bin/activate  # On Windows: .venv\Scripts\activate

# Run commands
python run.py
python examples/demo.py
```

## Accessing the Database

### 1. Web Interface
- Open http://localhost:5000 in your browser
- Search and browse behaviors
- View statistics and visualizations

### 2. API Documentation
- Interactive API documentation: http://localhost:5000/docs
- Test API endpoints directly through the Swagger UI

### 3. Python Client Library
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

# Basic visualizations
client.plot_class_distribution()  # Distribution of species across classes
client.plot_species_by_class_pie()  # Pie chart view of species distribution

# Advanced visualizations
client.plot_behavior_heatmap()  # Heatmap of behaviors and transmission types
client.plot_behavior_timeline()  # Timeline of behavior observations
client.plot_behavior_trends()  # Multiple behavior trends in one figure

# Analysis
patterns = client.analyze_behavior_patterns()  # Get detailed behavior analysis
client.generate_summary_report()  # Generate comprehensive report with visualizations
```

## Features

### Backend Web Service
- RESTful API built with Flask
- SQLite database integration
- CRUD operations for species, groups, behaviors, and sources
- Advanced querying and data aggregation capabilities
- Statistical analysis endpoints

### Client Library
- Easy-to-use Python interface to the ACDB API
- Data visualization tools using matplotlib and seaborn:
  - `plot_class_distribution()`: Bar plot of species across classes
  - `plot_species_by_class_pie()`: Pie chart of species distribution
  - `plot_behavior_heatmap()`: Heatmap of behaviors across species and transmission types
  - `plot_behavior_timeline()`: Timeline of behavior observations
  - `plot_behavior_trends()`: Multiple behavior-related trends in a single figure
  - `plot_transmission_types()`: Distribution of transmission types
- Comprehensive data analysis methods:
  - `analyze_behavior_patterns()`: Detailed analysis of behavioral patterns
  - `generate_summary_report()`: Comprehensive database summary with visualizations
- Type hints for better IDE support

## API Endpoints

### Species
- `GET /api/species/` - Get all species
- `POST /api/species/` - Create a new species
- `GET /api/species/<species_id>` - Get a specific species by its numeric ID
- `PUT /api/species/<species_id>` - Update a specific species
- `DELETE /api/species/<species_id>` - Delete a specific species
- `GET /api/species/canonical/<canonical_id>` - Get a specific species by its canonical ID
- `GET /api/species/class/<class_name>` - Get species by class
- `GET /api/species/stats/class` - Get species distribution statistics

### Groups
- `GET /api/groups/` - Get all groups
- `POST /api/groups/` - Create a new group
- `GET /api/groups/<group_id>` - Get a specific group
- `PUT /api/groups/<group_id>` - Update a specific group
- `DELETE /api/groups/<group_id>` - Delete a specific group
- `GET /api/groups/species/<species_id>` - Get groups by species
- `GET /api/groups/stats/size` - Get group size statistics

### Behaviors
- `GET /api/behaviors/` - Get all behaviors (supports pagination and filtering)
- `POST /api/behaviors/` - Create a new behavior
- `GET /api/behaviors/<behavior_id>` - Get a specific behavior
- `PUT /api/behaviors/<behavior_id>` - Update a specific behavior
- `DELETE /api/behaviors/<behavior_id>` - Delete a specific behavior
- `GET /api/behaviors/group/<group_id>` - Get behaviors by group
- `GET /api/behaviors/stats/transmission` - Get behavior transmission statistics
- `GET /api/behaviors/search?q=<query>` - Search behaviors
- `GET /api/behaviors/timeline` - Get behavior timeline

### Sources
- `GET /api/sources/` - Get all sources
- `POST /api/sources/` - Create a new source
- `GET /api/sources/<source_id>` - Get a specific source
- `PUT /api/sources/<source_id>` - Update a specific source
- `DELETE /api/sources/<source_id>` - Delete a specific source
- `GET /api/sources/year/<year>` - Get sources by year

## Data Structure

The database consists of four main tables:

1. **Species**: Contains taxonomic data and social structure information
2. **Groups**: Information about specific groups of animals
3. **Behaviors**: Details about cultural behaviors and their transmission
4. **Sources**: References to primary sources

## Contributing

We welcome contributions! Please feel free to submit a Pull Request.

## Running Tests

The project includes a comprehensive test suite using pytest.

To run all backend tests (unit and API):
```bash
PYTHONPATH=. pytest acdb/backend/tests/
```

To run client library tests:
```bash
PYTHONPATH=. pytest acdb/client/tests/
```

To run all tests:
```bash
PYTHONPATH=. pytest
```
You can add the `-s` flag to see print outputs during tests or `-W ignore::DeprecationWarning` to hide deprecation warnings from dependencies.

## License

This project is licensed under the MIT License - see the LICENSE file for details.

## Acknowledgments

Thanks to the authors of the original dataset:
Basava, Kiran Chetana; Alam, Md Nafis Ul; Martinet, Kristen; Roberts, Liam; Cherry, Paige; Garcia-Verdugo, Hector; et al. (2025). The Animal Culture Database (ACDB) v1.0.0 data and code. University of Arizona Research Data Repository. Dataset. https://doi.org/10.25422/azu.data.28850996.v1
