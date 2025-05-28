# Animal Culture Database (ACDB)
**Comprehensive Technical Documentation & Project Report**

---

## Table of Contents
1. [Project Overview](#project-overview)
2. [System Architecture](#system-architecture)
    - [Directory Structure](#directory-structure)
    - [Component Overview](#component-overview)
3. [Data Model & Database Schema](#data-model--database-schema)
    - [Entity-Relationship Diagram](#entity-relationship-diagram)
    - [Table Definitions](#table-definitions)
4. [Backend Implementation](#backend-implementation)
    - [Frameworks & Libraries](#frameworks--libraries)
    - [API Endpoints](#api-endpoints)
    - [Error Handling & Validation](#error-handling--validation)
    - [Database Initialization](#database-initialization)
5. [Frontend Implementation](#frontend-implementation)
    - [Technologies](#technologies)
    - [Features & UI Flow](#features--ui-flow)
6. [Python Client Library](#python-client-library)
    - [Features](#features)
    - [Example Usage](#example-usage)
7. [Testing](#testing)
    - [Backend Tests](#backend-tests)
    - [Client Library Tests](#client-library-tests)
8. [Data Sources](#data-sources)
9. [Development Process & Rationale](#development-process--rationale)
    - [Step-by-Step Implementation](#step-by-step-implementation)
    - [Design Choices](#design-choices)
10. [Glossary & Definitions](#glossary--definitions)
11. [Conclusion](#conclusion)
12. [References](#references)

---

## 1. Project Overview

**Purpose:**  
The Animal Culture Database (ACDB) is a web service and client library for accessing, analyzing, and visualizing data on animal cultural behaviors. It aggregates data on species, groups, behaviors, and sources, supporting research and education in animal behavior and cultural transmission.

**Key Features:**
- RESTful API for CRUD operations and advanced queries
- Web frontend for browsing, searching, and visualizing data
- Python client library for programmatic access and analysis
- Data visualization and statistical analysis tools

**Target Users:**
- Researchers in animal behavior, ethology, and cultural evolution
- Educators and students
- Data scientists and developers interested in animal culture datasets

---

## 2. System Architecture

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

**Component Interactions:**
- The backend exposes a RESTful API for all data operations.
- The frontend interacts with the backend via AJAX for dynamic content.
- The client library communicates with the backend API for programmatic access and analysis.

---

## 3. Data Model & Database Schema

### Entity-Relationship Diagram

```
[Species] 1---* [Groups] 1---* [Behaviors]
   |                        |
   |                        *---* [Sources]
   *---* [Sources]
```

- **Species**: Each species can have multiple groups.
- **Groups**: Each group belongs to a species and can have multiple behaviors.
- **Behaviors**: Each behavior is linked to a group and references sources for evidence.
- **Sources**: Bibliographic references, linked to species, groups, and behaviors.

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
- `vertical_source`, `horizontal_source`, `oblique_source` (str, FK)
- `domains` (str): Behavioral domains (e.g., 'foraging')
- `domains_evidence`, `domains_source` (str, FK)
- `anth_effects`, `anth_source` (str, FK): Anthropogenic effects

#### Sources
- `source_id` (str, PK)
- `title` (str)
- `year` (int)
- `authors` (str)
- `doi` (str)
- `methods` (str)

---

## 4. Backend Implementation

### Frameworks & Libraries
- **Flask**: Web server and REST API
- **Flask-RESTx**: API documentation (Swagger UI)
- **SQLAlchemy**: ORM for database models
- **Pandas**: Data import and manipulation (init_db.py)
- **pytest**: Testing

### API Endpoints

#### Species
- `GET /api/species/` – List all species
- `POST /api/species/` – Create a new species
- `GET /api/species/<species_id>` – Get species by numeric ID
- `PUT /api/species/<species_id>` – Update species
- `DELETE /api/species/<species_id>` – Delete species
- `GET /api/species/canonical/<canonical_id>` – Get by canonical ID
- `GET /api/species/class/<class_name>` – Get by class
- `GET /api/species/stats/class` – Class distribution stats

#### Groups
- `GET /api/groups/` – List all groups
- `POST /api/groups/` – Create a new group
- `GET /api/groups/<group_id>` – Get group by ID
- `PUT /api/groups/<group_id>` – Update group
- `DELETE /api/groups/<group_id>` – Delete group
- `GET /api/groups/species/<species_id>` – Get groups by species
- `GET /api/groups/stats/size` – Group size stats

#### Behaviors
- `GET /api/behaviors/` – List all behaviors (pagination/filtering)
- `POST /api/behaviors/` – Create a new behavior
- `GET /api/behaviors/<behavior_id>` – Get behavior by ID
- `PUT /api/behaviors/<behavior_id>` – Update behavior
- `DELETE /api/behaviors/<behavior_id>` – Delete behavior
- `GET /api/behaviors/group/<group_id>` – Get behaviors by group
- `GET /api/behaviors/stats/transmission` – Transmission stats
- `GET /api/behaviors/search?q=<query>` – Search behaviors
- `GET /api/behaviors/timeline` – Behavior timeline

#### Sources
- `GET /api/sources/` – List all sources
- `POST /api/sources/` – Create a new source
- `GET /api/sources/<source_id>` – Get source by ID
- `PUT /api/sources/<source_id>` – Update source
- `DELETE /api/sources/<source_id>` – Delete source
- `GET /api/sources/year/<year>` – Get sources by year

**Advanced Endpoints:**
- Full-text search, statistics, and timeline endpoints for advanced queries and visualizations.

### Error Handling & Validation
- Custom error classes for 404, validation, and database errors
- Input validation for all POST/PUT endpoints
- Consistent error responses for API consumers

### Database Initialization
- `init_db.py` loads CSVs into the database, mapping old IDs to new ones, handling missing/invalid data, and ensuring referential integrity.
- Uses pandas for robust CSV parsing and cleaning.
- Handles edge cases (e.g., missing values, non-numeric fields).

---

## 5. Frontend Implementation

### Technologies
- **HTML5/CSS3**: Structure and styling (Bootstrap for layout)
- **JavaScript/jQuery**: Dynamic content and AJAX
- **Chart.js**: Data visualization (pie charts, bar charts, etc.)

### Features & UI Flow
- **Search Behaviors:** Live search with pagination
- **Data Visualizations:**
  - Behaviors by domain (pie chart)
  - Species distribution (bar chart)
- **Statistics Panel:** Key stats on behaviors, species, and groups
- **Quick Links:** API docs, raw data endpoints
- **Responsive Design:** Mobile-friendly layout

**UI Flow:**
1. User lands on the homepage and sees search, stats, and visualizations.
2. User can search for behaviors, filter results, and view details.
3. Visualizations update dynamically based on search/filter.
4. Quick links provide access to API docs and raw data.

---

## 6. Python Client Library

### Features
- **API Access:** Methods for all CRUD and query endpoints
- **Data Analysis:** Fetch, filter, and aggregate data
- **Visualization:** Matplotlib/Seaborn plots for class distribution, timelines, heatmaps, etc.
- **Advanced Analysis:** Behavior pattern analysis, summary report generation
- **Type Hints:** For better IDE support and code clarity

### Example Usage
```python
from acdb_client.client import ACDBClient
client = ACDBClient()
species = client.get_all_species()
behaviors = client.get_behaviors_by_group(group_id=1)
client.plot_class_distribution()
client.generate_summary_report()
```

**Visualization Methods:**
- `plot_class_distribution()` – Bar plot of species by class
- `plot_species_by_class_pie()` – Pie chart of species distribution
- `plot_behavior_heatmap()` – Heatmap of behaviors and transmission types
- `plot_behavior_timeline()` – Timeline of behavior observations
- `plot_behavior_trends()` – Multiple trends in one figure
- `plot_transmission_types()` – Distribution of transmission types

**Analysis Methods:**
- `analyze_behavior_patterns()` – Detailed pattern analysis
- `generate_summary_report()` – Full report with visualizations

---

## 7. Testing

### Backend Tests
- Located in `acdb/backend/tests/`
- **Unit Tests:** Test models, validation, and utility functions
- **API Tests:** Test all endpoints for correct responses, error handling, and edge cases
- **How to Run:**
  - Backend: `PYTHONPATH=. pytest acdb/backend/tests/`

### Client Library Tests
- Located in `acdb/client/tests/`
- Test all client methods, including API access and analysis
- **How to Run:**
  - Client: `PYTHONPATH=. pytest acdb/client/tests/`

### Full Test Suite
- Run all tests: `PYTHONPATH=. pytest`
- Add `-s` for print output, `-W ignore::DeprecationWarning` to suppress warnings

---

## 8. Data Sources

- **CSV Files:**
  - `data/behaviors.csv`: Behavior records
  - `data/groups.csv`: Group records
  - `data/species.csv`: Species records
  - `data/sources.csv`: Source references
- **SQLite Database:**
  - `data/acdb.sqlite`: Persistent storage, generated from CSVs
- **Original Dataset:**
  - Basava, Kiran Chetana; et al. (2025). The Animal Culture Database (ACDB) v1.0.0 data and code. University of Arizona Research Data Repository.

---

## 9. Development Process & Rationale

### Step-by-Step Implementation

1. **Requirements & Planning:**
   - Identified the need for a unified animal culture database with web and programmatic access.
   - Outlined user stories and use cases.

2. **Data Model Design:**
   - Defined core entities (species, groups, behaviors, sources) and their relationships.
   - Created ER diagrams and table definitions.

3. **Backend Setup:**
   - Chose Flask for its simplicity and extensibility.
   - Designed RESTful endpoints for all CRUD and query operations.
   - Implemented models using SQLAlchemy for maintainability.
   - Added API documentation with Flask-RESTx (Swagger UI).

4. **Database Initialization:**
   - Wrote `init_db.py` to import and clean data from CSVs.
   - Ensured referential integrity and robust error handling.
   - Used pandas for flexible data parsing and cleaning.

5. **Frontend Development:**
   - Used Bootstrap for rapid, responsive UI development.
   - Integrated Chart.js for interactive data visualizations.
   - AJAX for dynamic search and pagination.

6. **Client Library:**
   - Developed a Python package for researchers to access and analyze data.
   - Added visualization and analysis tools using matplotlib and seaborn.
   - Provided type hints and docstrings for usability.

7. **Testing:**
   - Wrote comprehensive tests for backend and client.
   - Used pytest for automation and coverage.

8. **Documentation:**
   - Maintained a detailed README for setup, usage, and contribution.
   - Provided API documentation via Swagger UI.

### Design Choices
- **Flask + Flask-RESTx:** Lightweight, easy to document, and widely used.
- **SQLite:** Simple, file-based DB suitable for research datasets.
- **Pandas:** Efficient CSV import and data cleaning.
- **Separation of Concerns:** Clear division between backend, frontend, and client library.
- **Testing:** Ensured reliability and maintainability.
- **Type Hints & Docstrings:** For clarity and IDE support.

---

## 10. Glossary & Definitions

- **CRUD:** Create, Read, Update, Delete – basic database operations.
- **RESTful API:** Web API following REST principles (stateless, resource-based).
- **ORM (Object-Relational Mapping):** Maps database tables to Python classes.
- **Behavioral Transmission:** How behaviors are passed (vertical: parent-offspring, horizontal: peer-to-peer, oblique: non-parent adult to young).
- **Swagger UI:** Interactive API documentation tool.
- **AJAX:** Asynchronous JavaScript and XML, used for dynamic web content.
- **Bootstrap:** CSS framework for responsive design.
- **Matplotlib/Seaborn:** Python libraries for data visualization.
- **Chart.js:** JavaScript library for interactive charts.
- **Pytest:** Python testing framework.

---

## 11. Conclusion

The ACDB project provides a robust, extensible platform for storing, querying, and analyzing animal cultural behavior data. Its modular design, comprehensive API, and user-friendly interfaces (web and Python) make it a valuable tool for researchers and educators.

---

## 12. References

- Basava, Kiran Chetana; Alam, Md Nafis Ul; Martinet, Kristen; Roberts, Liam; Cherry, Paige; Garcia-Verdugo, Hector; et al. (2025). The Animal Culture Database (ACDB) v1.0.0 data and code. University of Arizona Research Data Repository. Dataset. https://doi.org/10.25422/azu.data.28850996.v1
- Flask Documentation: https://flask.palletsprojects.com/
- Flask-RESTx Documentation: https://flask-restx.readthedocs.io/
- SQLAlchemy Documentation: https://docs.sqlalchemy.org/
- Chart.js Documentation: https://www.chartjs.org/docs/
- Bootstrap Documentation: https://getbootstrap.com/
- Pytest Documentation: https://docs.pytest.org/

</rewritten_file> 