# Animal Culture Database (ACDB)

The Animal Culture Database (ACDB) is a web service and client library designed to provide easy access to data about animal cultural behaviors. The database includes descriptions of behaviors from various species, covering aspects such as vocal communication, migration, predator defense, foraging practices, habitat alteration, play, mating displays, and other social behaviors.

## System Architecture

### Directory Structure
```
project_root/
│
├── acdb/                # Main package directory
│   ├── backend/        # Backend services
│   │   ├── app/       # Core application
│   │   │   ├── models/  # Database models (split by entity)
│   │   │   ├── routes/  # API routes (split by entity)
│   │   │   └── api.py   # API configuration
│   │   └── tests/     # Backend tests
│   └── frontend/       # Web frontend
│
├── data/                # Source CSVs and SQLite database
├── init_db.py           # Database initialization script
├── run.py, start.sh     # Application entry points
├── README.md            # Project documentation
└── setup.py, Pipfile    # Packaging and dependencies
```

### Component Overview
- **Backend:** Flask-based REST API with Flask-RestX, SQLite database, SQLAlchemy ORM models
- **Frontend:** HTML/CSS/JS (Bootstrap, Chart.js), dynamic data visualization
- **Data:** CSV files for initial import, SQLite for persistent storage

## Data Model

### Entity-Relationship Diagram
```
[Species] 1---* [Groups] 1---* [Behaviors]
   |            |
   |            |
   |            |
   |            *---* [Sources]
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

### Prerequisites
- Python 3.8 or higher
- pip (Python package installer)
- git

### Installation

This project uses `pipenv` for managing dependencies and virtual environments during development. For basic usage or deployment, a standard `venv` and `pip` can also be used.

**Recommended for Development (using pipenv):**

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/carlo/group_11_schillaci.git
    cd group_11_schillaci
    ```

2.  **Install pipenv** (if you don't have it already):
    ```bash
    pip install pipenv
    ```

3.  **Install project dependencies and create virtual environment:**
    This command installs all packages from `Pipfile.lock` (including development dependencies like pytest).
    ```bash
    pipenv install --dev
    ```

4.  **Activate the virtual environment:**
    ```bash
    pipenv shell
    ```
    You should now see the virtual environment name (e.g., `(group_11_schillaci)`) in your shell prompt.

**Alternative (using venv and pip):**

1.  **Clone the repository:**
    ```bash
    git clone https://github.com/carlo/group_11_schillaci.git
    cd group_11_schillaci
    ```

2.  **Create and activate a virtual environment:**
    ```bash
    # On Unix/macOS:
    python3 -m venv .venv
    source .venv/bin/activate

    # On Windows:
    python -m venv .venv
    .venv\Scripts\activate
    ```

3.  **Install the package and its dependencies:**
    This installs the `acdb-client` package in editable mode and its core dependencies listed in `setup.py`.
    ```bash
    pip install -e .
    ```

**After setting up the environment using either method, proceed with:**

4.  Initialize the database:
    ```bash
    python init_db.py
    ```

5.  Start the server:
    ```bash
    python run.py --port 5000
    ```

The server will start at http://localhost:5000. If port 5000 is in use, you can specify a different port:
```bash
python run.py --port 8080
```

## Installing the Client Library from a Wheel

If you want to use the ACDB client library as a standalone package, you can install it from the built wheel file:

1. **Build the wheel (if you haven't already):**
   ```bash
   pip install build
   python -m build
   # The wheel file will be in the dist/ directory
   ```

2. **Create and activate a new virtual environment (recommended):**
   ```bash
   python -m venv test_venv
   source test_venv/bin/activate  # On Unix/macOS
   # .\\test_venv\\Scripts\\activate  # On Windows
   ```

3. **Install the wheel:**
   ```bash
   pip install dist/acdb_client-1.0.0-py3-none-any.whl
   ```

4. **Usage example:**
   ```python
   from acdb_client import ACDBClient
   client = ACDBClient('http://localhost:5000')  # or your server URL/port
   species = client.get_all_species()
   print(f"Number of species: {len(species)}")
   print("First species:", species[0] if species else "No species found.")
   ```

This allows you to use the client library in any Python project or environment, just like any other package from PyPI.

### Running the Demo

1. Make sure the server is running (see step 5 above)
2. In a new terminal, activate the virtual environment and run the demo:
```bash
# On Unix/macOS:
source .venv/bin/activate
python examples/demo.py

# On Windows:
.venv\Scripts\activate
python examples/demo.py
```

Note: If you changed the server port in step 5, you'll need to update the port in `examples/demo.py` to match.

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

### Virtual Environment Issues

If you see errors about missing packages:

1. Make sure you're in the virtual environment (you should see `(.venv)` in your prompt)
2. Try reinstalling the package:
   ```bash
   pip install -e .
   ```
3. If you still have issues, try creating a fresh virtual environment:
   ```bash
   deactivate  # if you're in a virtual environment
   rm -rf .venv
   python3 -m venv .venv
   source .venv/bin/activate  # or .venv\Scripts\activate on Windows
   pip install -e .
   ```

### Port in Use

If you see "Address already in use" error when starting the server:

1. Try using a different port:
   ```bash
   python run.py --port 8080  # or any other available port
   ```

2. Or find and kill the process using port 5000:
   ```bash
   # On Unix/macOS:
   lsof -ti:8080 | xargs kill -9
   
   # On Windows (in PowerShell):
   Get-Process -Id (Get-NetTCPConnection -LocalPort 5000).OwningProcess | Stop-Process -Force
   ```

### Database Issues

If you see database-related errors:

1. Make sure the database is initialized:
   ```bash
   python init_db.py
   ```

2. If errors persist, try removing the existing database and reinitializing:
   ```bash
   rm -f data/acdb.sqlite
   python init_db.py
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

## Testing

To run the full test suite:
```bash
python -m pytest
```

This will run all 80 tests, including:
- Backend API tests
- Database model tests
- Client library tests
- Integration tests

Tests are organized in:
- `acdb/backend/tests/` - Backend and API tests
- `acdb/client/tests/` - Client library tests

A separate test database is used to avoid interfering with production data.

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

## Dataset Citation
Basava, K.C., Md Nafis Ul Alam, K. Martinet, L. Roberts, P. Cherry, H. Garcia-Verdugo, C.R. Palacios (2025). Animal Culture Database (ACDB). https://datadiversitylab.github.io/ACDB/

## License
This project and the ACDB dataset are released under the [CC BY 4.0 License](https://creativecommons.org/licenses/by/4.0/).

## Acknowledgements
- Dataset authors and the Data Diversity Lab
- Course instructors and teaching assistants
