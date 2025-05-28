# Animal Culture Database (ACDB)

The Animal Culture Database (ACDB) is a web service and client library designed to provide easy access to data about animal cultural behaviors. The database includes descriptions of behaviors from various species, covering aspects such as vocal communication, migration, predator defense, foraging practices, habitat alteration, play, mating displays, and other social behaviors.

## System Architecture

### Directory Structure
```
project_root/
│
├── acdb/                # Main source code
│   ├── backend/         # Backend API, models, routes, tests
│   ├── frontend/        # Web frontend (templates, static assets)
│   └── client/          # Python client library and tests
│
├── data/                # Source CSVs and SQLite database
├── init_db.py           # Database initialization script
├── run.py, start.sh     # Application entry points
├── README.md            # Project documentation
└── setup.py, Pipfile    # Packaging and dependencies
```

### Component Overview
- **Backend:** Flask-based REST API, SQLite database, ORM models
- **Frontend:** HTML/CSS/JS (Bootstrap, Chart.js), dynamic data visualization
- **Client Library:** Python package for API access, analysis, and visualization
- **Data:** CSV files for initial import, SQLite for persistent storage

## Data Model

### Entity-Relationship Diagram
```
[Species] 1---* [Groups] 1---* [Behaviors]
   |                        |
   |                        *---* [Sources]
   *---* [Sources]
```

### Table Definitions

#### Species
- `id` (int, PK, autoincrement)
- `canonical_id` (str, unique): e.g., 'Pan_troglodytes'
- `common_name` (str): e.g., 'chimpanzee'
- `GBIF` (int): Global Biodiversity Information Facility ID
- `canonicalName` (str): Scientific name
- `Genus`, `Family`, `Ordr`, `Class`, `Phylum` (str): Taxonomy
- `primary_social_unit` (str): e.g., 'group', 'pair'
- `unit_evidence` (str): Evidence for social unit
- `unit_source` (str, FK): Source reference
- `IUCN` (str): Conservation status

#### Groups
- `group_id` (int, PK)
- `species_id` (int, FK): Links to Species
- `canonical_species_id` (str): Original species ID
- `group_name` (str)
- `group_level` (int)
- `group_above` (str)
- `size` (int)
- `size_evidence`, `size_date`, `size_source` (str/int/FK)
- `location_evidence`, `location_source` (str/FK)
- `lat`, `long` (float): Location

#### Behaviors
- `behavior_id` (int, PK)
- `group_id` (int, FK): Links to Group
- `behavior` (str): Short description
- `behavior_description` (text): Detailed description
- `behavior_source` (str, FK): Source reference
- `start_date`, `end_date` (int): Observation period
- `vertical`, `horizontal`, `oblique` (str): Transmission types
- `vertical_evidence`, `horizontal_evidence`, `oblique_evidence` (str)
- `domains` (str): Behavioral domains (e.g., 'foraging')
- `domains_evidence` (str)

#### Sources
- `source_id` (str, PK)
- `title` (str)
- `year` (int)
- `authors` (str)
- `doi` (str)
- `methods` (str)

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

The server will start at http://localhost:8080

### Running the Demo
The project includes a comprehensive demo that showcases all major features:

1. Make sure the server is running (see Installation steps above)
2. Run the demo:
```bash
pipenv run python examples/demo.py
```

The demo will show:
- List of all species in the database
- Example of getting species information using different ID types
- List of all behaviors
- Various visualizations:
  - Phylum distribution (pie chart)
  - Class distribution (horizontal bar chart)
  - Family distribution (treemap)
  - Genus-behavior correlation
  - Species behavior counts
  - Transmission types distribution
  - Geographic distribution (interactive map)
- Example behavior details
- Search functionality demonstration

The demo is interactive - press Enter to proceed through each section.
When the geographic distribution is shown, open 'behavior_map.html' in your web browser to view the interactive map.

## Troubleshooting

### Port in Use
If you see "Address already in use" error when starting the server:

1. Use the start script which automatically handles process cleanup:
```bash
./start.sh
```

2. Or manually:
   - Kill Python processes: `pkill -f python`
   - Kill processes on port 8080: `lsof -ti:8080 | xargs kill -9`
   - On macOS, port 8080 is typically available as it's not used by system services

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
- Open http://localhost:8080 in your browser
- Search and browse behaviors
- View statistics and visualizations

### 2. API Documentation
- Interactive API documentation: http://localhost:8080/docs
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
