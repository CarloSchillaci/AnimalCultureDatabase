# Animal Culture Database (ACDB) - Project Report - by Carlo Schillaci


## Table of Contents
1. [Abstract](#abstract)
2. [Introduction](#introduction)
3. [Motivation and Context](#1-motivation-and-context)
4. [Problem](#2-problem)
5. [State of the Art](#3-state-of-the-art)
6. [Approach to the Problem](#4-approach-to-the-problem)
7. [Results](#5-results)
8. [Conclusion](#6-conclusion)
9. [Technical Documentation](#technical-documentation)
    - [System Architecture](#system-architecture)
    - [Data Model & Database Schema](#data-model--database-schema)
    - [Backend Implementation](#backend-implementation)
    - [Frontend Implementation](#frontend-implementation)
    - [Python Client Library](#python-client-library)
    - [Testing](#testing)
    - [Data Sources](#data-sources)
    - [Development Process & Rationale](#development-process--rationale)
    - [Glossary & Definitions](#glossary--definitions)
10. [References](#references)

## Abstract
The Animal Culture Database (ACDB) project addresses the need for a comprehensive, accessible database of animal cultural behaviors. This web service and client library solution enables researchers, educators, and data scientists to access, analyze, and visualize data about animal cultural behaviors across species. The project implements a Flask-based REST API backend with SQLite database integration, a web frontend for user interaction, and a Python client library for programmatic access. Key achievements include successful implementation of CRUD operations, advanced querying capabilities, data visualization tools, and comprehensive testing coverage. The system effectively manages data about species, groups, behaviors, and bibliographic sources, supporting research in animal behavior and cultural evolution. While the current implementation successfully meets its core objectives, future enhancements could include real-time data updates and machine learning integration for behavior pattern analysis.

## Dataset Provenance and Structure
The ACDB project is built upon the open-access Animal Culture Database. The dataset synthesizes data on 128 socially transmitted behaviors across 61 animal species, including vocal communication, migration, predator defense, foraging, play, mating displays, and more. The database structure includes four main tables:
- **species.csv**: Taxonomic and social structure data for each species.
- **groups.csv**: Group-level data, including location, size, and social hierarchy.
- **behaviors.csv**: Descriptions of cultural behaviors, transmission modes, and anthropogenic effects.
- **sources.csv**: Bibliographic references for all data points.

This dataset is a critical resource for understanding the distribution and ecological significance of animal cultural behaviors, and is accessible at: https://datadiversitylab.github.io/ACDB/.

## Introduction
This report presents the development and implementation of the Animal Culture Database (ACDB) project. The document is structured as follows:
1. Motivation and context of the project
2. Problem definition and requirements
3. State of the art in animal behavior databases
4. Our approach to implementing the solution
5. Results and achievements
6. Conclusions and future work

## 1. Motivation and Context
The study of animal cultural behaviors is a growing field in behavioral ecology and evolutionary biology. However, accessing and analyzing data about animal cultural behaviors has been challenging due to the dispersed nature of research data and lack of standardized tools. The ACDB project aims to address this gap by providing a centralized platform for storing, accessing, and analyzing animal cultural behavior data. This work takes place in the context of increasing interest in animal culture and the need for tools that support both research and education in this field.

## 2. Problem
The key challenges addressed by this project include:
- Lack of centralized access to animal cultural behavior data
- Need for standardized data structures for animal behavior research
- Difficulty in visualizing and analyzing behavior patterns across species
- Requirement for programmatic access to behavior data
- Need for robust data validation and error handling
- Challenge of managing complex relationships between species, groups, and behaviors

## 3. State of the Art
Current solutions for managing animal behavior data include:
- Traditional research databases (e.g., Web of Science, Scopus)
- Species-specific databases (e.g., PanTHERIA for mammals)
- General biodiversity databases (e.g., GBIF)
However, these solutions lack:
- Focus on cultural behaviors
- Programmatic access through modern APIs
- Integration of visualization tools
- Flexible querying capabilities
- Support for behavior pattern analysis

## 4. Approach to the Problem

### 4.1 Mapping Course Concepts to Implementation

| Course Concept         | Implementation in ACDB Project                                                                                 |
|-----------------------|----------------------------------------------------------------------------------------------------------------|
| Object Oriented Prog. | All core components (models, API, client) are implemented as Python classes, using OOP principles.             |
| Encapsulation         | Data and methods are encapsulated within classes (e.g., Species, Group, Behavior, ACDBClient).                 |
| Inheritance           | Shared logic is abstracted in base classes; e.g., common API resource patterns, model inheritance.             |
| Abstraction           | Abstract base classes and interfaces are used for extensibility (e.g., analysis/visualization tools).          |
| Polymorphism          | Methods like plot_behavior_distribution() work with different data types and subclasses.                        |
| Modules & Packages    | Code is organized into logical packages: backend, frontend, client, models, routes, tests.                     |
| Dependency Mgmt.      | Pipenv is used for dependency management; all dependencies are declared in Pipfile.                             |
| Web Services (Flask)  | Backend is a Flask REST API, exposing CRUD and advanced endpoints.                                              |
| Version Management    | GIT is used for source control, with feature branches and main branch integration.                              |
| Software Testing      | Pytest is used for unit and integration testing; coverage includes backend, client, and integration flows.      |

### 4.2 Software Engineering Best Practices
- **Encapsulation**: All data access and business logic are encapsulated in classes and methods, preventing direct manipulation of internal state.
- **Inheritance & Abstraction**: Shared logic is abstracted in base classes for models and client utilities, supporting code reuse and extension.
- **Polymorphism**: Visualization and analysis methods are designed to operate on various data types and subclasses.
- **Modular Design**: The project is structured into clear modules and packages, supporting maintainability and scalability.
- **Dependency Management**: Pipenv ensures reproducible environments and easy dependency updates.
- **Testing**: Comprehensive unit and integration tests ensure reliability and facilitate refactoring.
- **Documentation**: All public methods and classes are documented; API documentation is auto-generated with Swagger.
- **Version Control**: GIT is used for all development, with feature branches, pull requests, and code reviews.

### 4.3 Version Management and GIT Workflow
- **Repository Structure**: All code is versioned in the provided GIT repository.
- **Branching Model**: Development occurs on feature branches, merged into main after review and testing.
- **Commit Practices**: Commits are atomic and descriptive, referencing issues or features.
- **Continuous Integration**: Tests are run before merging to main, ensuring code quality.
- **Release Management**: The client library is packaged as a wheel for distribution.

### 4.4 Demo Application and Deliverables
- **Demo Application**: A sample script and web frontend demonstrate the client library's ability to interact with the web service, perform CRUD operations, advanced queries, and generate visualizations.
- **Deliverables**:
  1. Demo application showcasing client and web service features.
  2. Source code of all components, versioned in GIT.
  3. This technical project report.
  4. Final presentation summarizing the project and demonstrating key features.

### 4.4 Development Methodology

Our development process followed an iterative approach with continuous integration practices. Here's a detailed narrative of how each phase was implemented:

#### Phase 1: Initial Setup and Planning

The project began with establishing a solid foundation for development. First, we created a Git repository and structured it following Python best practices:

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
│   ├── frontend/       # Web frontend
│   │
│   └── client/
│       └── tests/ # acdb_client tests
│
├── acdb_client/   # Client package
│   └─ client.py  # Client library
│   
├── examples/
│   └── demo.py          # Showcasing demo 
├── data/                # Source CSVs and SQLite database
├── init_db.py           # Database initialization script
├── run.py, start.sh     # Application entry points
├── README.md            # Project documentation
└── setup.py, Pipfile, pyproject.toml    # Packaging and dependencies
```

For dependency management, we chose `pipenv` over traditional `requirements.txt` for its superior dependency resolution and virtual environment management. The initial `Pipfile` was created with core dependencies:

```toml
[[source]]
url = "https://pypi.org/simple"
verify_ssl = true
name = "pypi"

[packages]
flask = "*"
flask-sqlalchemy = "*"
pandas = "*"
pytest = "*"

[dev-packages]
black = "*"
flake8 = "*"
```

Development environment setup included:
1. Virtual environment creation with `pipenv`
2. Git hooks for code style checking
3. Editor configuration (`.editorconfig`)
4. Python path configuration
5. Logging setup

#### Phase 2: Data Model Design

The data model design phase began with analyzing the requirements for animal behavior research. We identified four core entities:

1. **Species Entity Development**:
   ```python
   class Species(db.Model):
       id = db.Column(db.Integer, primary_key=True)
       canonical_id = db.Column(db.String(100), unique=True)
       common_name = db.Column(db.String(100))
       # ... additional fields
   ```

   The Species model was designed to handle taxonomic hierarchies and link to external databases (GBIF, IUCN).

2. **Groups Entity Implementation**:
   ```python
   class Group(db.Model):
       group_id = db.Column(db.Integer, primary_key=True)
       species_id = db.Column(db.Integer, db.ForeignKey('species.id'))
       # ... additional fields
   ```

   Groups were implemented with careful consideration of hierarchical relationships and location data.

3. **Behaviors Entity Design**:
   ```python
   class Behavior(db.Model):
       behavior_id = db.Column(db.Integer, primary_key=True)
       group_id = db.Column(db.Integer, db.ForeignKey('group.group_id'))
       # ... additional fields
   ```

   The Behaviors model incorporated complex transmission types and evidence tracking.

4. **Sources Entity Creation**:
   ```python
   class Source(db.Model):
       source_id = db.Column(db.String(50), primary_key=True)
       title = db.Column(db.String(500))
       # ... additional fields
   ```

   Sources were designed to track bibliographic information and research methods.

#### Phase 3: Database Layer Implementation

The database implementation was a critical phase that required careful handling of data integrity and relationships:

1. **Database Initialization Script Development**:
   The `init_db.py` script was developed iteratively:

   a. First version - Basic CSV import:
   ```python
   def init_db():
       db.create_all()
       load_csv_data()
   ```

   b. Enhanced version with data validation:
   ```python
   def safe_int_convert(value):
       if pd.isna(value):
           return None
       try:
           return int(float(value))
       except (ValueError, TypeError):
           return None
   ```

   c. Final version with relationship handling:
   ```python
   def init_db():
       with app.app_context():
           db.drop_all()
           db.create_all()
           
           # Load and process data
           sources_df = pd.read_csv('data/sources.csv')
           species_df = pd.read_csv('data/species.csv')
           # ... process each entity
           
           # Handle relationships
           species_id_map = {}
           for _, row in species_df.iterrows():
               species = Species(...)
               db.session.add(species)
               db.session.flush()
               species_id_map[row['species_id']] = species.id
   ```

2. **Data Import Pipeline Development**:
   The data import process was developed to handle:
   - CSV file reading with pandas
   - Data cleaning and validation
   - Foreign key relationship maintenance
   - Error handling and logging

3. **Database Schema Evolution**:
   The schema evolved through several iterations:
   a. Initial schema with basic relationships
   b. Enhanced schema with additional indexes
   c. Final schema with optimized query support

#### Phase 4: Backend Development

The backend development was structured into three main components:

1. **Core Application Setup**:
   ```python
   # __init__.py
   app = Flask(__name__)
   
   # Configure paths
   project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
   app.template_folder = os.path.join(project_root, 'frontend', 'templates')
   
   # Database configuration
   db_path = os.path.join(project_root, "data", "acdb.sqlite")
   app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
   
   # Initialize extensions
   db = SQLAlchemy(app)
   CORS(app)
   ```

2. **API Development**:
   The API was developed using Flask-RESTx:
   ```python
   # api.py
   api = Api(
       title='Animal Culture Database API',
       version='1.0',
       description='API for accessing animal cultural behavior data'
   )
   
   @api.route('/api/species')
   class SpeciesResource(Resource):
       @api.doc('list_species')
       @api.marshal_list_with(species_model)
       def get(self):
           return Species.query.all()
   ```

3. **Business Logic Implementation**:
   ```python
   class BehaviorAnalysis:
       def analyze_patterns(self, group_id):
           behaviors = Behavior.query.filter_by(group_id=group_id).all()
           return self._process_patterns(behaviors)
   ```

#### Phase 5: Frontend Development

The frontend was developed using a combination of Bootstrap and custom components:

1. **Base Template Development**:
   ```html
   <!-- base.html -->
   <!DOCTYPE html>
   <html>
   <head>
       <title>{% block title %}{% endblock %} - ACDB</title>
       <link rel="stylesheet" href="{{ url_for('static', filename='css/bootstrap.min.css') }}">
   </head>
   <body>
       {% block content %}{% endblock %}
   </body>
   </html>
   ```

2. **Interactive Features**:
   ```javascript
   // search.js
   function searchBehaviors() {
       $.ajax({
           url: '/api/behaviors/search',
           data: { q: $('#search-input').val() },
           success: function(data) {
               updateResults(data);
           }
       });
   }
   ```

3. **Visualization Implementation**:
   ```javascript
   // charts.js
   function createBehaviorChart(data) {
       new Chart(ctx, {
           type: 'bar',
           data: {
               labels: data.labels,
               datasets: [{
                   label: 'Behaviors by Species',
                   data: data.values
               }]
           }
       });
   }
   ```

#### Phase 6: Client Library Development

The client library was developed to provide easy access to the API:

1. **Core Client Implementation**:
   ```python
   class ACDBClient:
       def __init__(self, base_url='http://localhost:8080'):
           self.base_url = base_url
           self.session = requests.Session()
   
       def get_species(self, species_id):
           response = self.session.get(f'{self.base_url}/api/species/{species_id}')
           return response.json()
   ```

2. **Analysis Tools Development**:
   ```python
   class BehaviorAnalyzer:
       def analyze_transmission_patterns(self, behaviors):
           patterns = defaultdict(int)
           for behavior in behaviors:
               patterns[behavior.transmission_type] += 1
           return patterns
   ```

3. **Visualization Methods**:
   ```python
   def plot_behavior_distribution(self, data):
       plt.figure(figsize=(10, 6))
       sns.barplot(x='species', y='behavior_count', data=data)
       plt.title('Behavior Distribution by Species')
       plt.xticks(rotation=45)
       plt.tight_layout()
   ```

#### Phase 7: Testing Implementation

The project uses pytest as its testing framework, with a comprehensive test suite covering all components. Here's how the testing system works:

#### Test Command and Discovery
The command `python -m pytest` works by:
1. Discovering all files that match the pattern `test_*.py` or `*_test.py` in the project
2. Loading test fixtures from `conftest.py` for environment setup
3. Running all test functions found in these files
4. Providing a detailed summary of test results

#### Test Environment Setup
The test environment is configured in `conftest.py`, which provides:
```python
@pytest.fixture(scope='session')
def app():
    """Session-wide test Flask application."""
    test_db_path = os.path.join(basedir, "data", "test_unit_acdb.sqlite")
    flask_app.config['TESTING'] = True
    flask_app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{test_db_path}'
    
    with flask_app.app_context():
        yield flask_app 
    
    # Cleanup after tests
    if os.path.exists(test_db_path):
        os.remove(test_db_path)
```

#### Component Testing Integration
The test suite enables testing all components together through:

1. **Database Layer Testing**:
   - Model validation and relationships
   - Data type conversions
   - Foreign key constraints
   - Transaction handling

2. **API Layer Testing**:
   - Endpoint functionality
   - Request/response validation
   - Error handling
   - Authentication/authorization

3. **Client Library Testing**:
   - API interaction methods
   - Data processing functions
   - Visualization tools
   - Error handling

4. **Integration Testing**:
   - End-to-end workflows
   - Component interactions
   - Data consistency across layers

#### Mock Data and Fixtures
Test data is provided through fixtures:
```python
MOCK_SPECIES_DATA = pd.DataFrame({
    'species_id': ['SP001', 'SP002'],
    'common_name': ['Test Species 1', 'Test Species 2'],
    # ... other fields
})

@patch('pandas.read_csv')
def test_init_db_populates_data(mock_read_csv, db, session):
    def side_effect_read_csv(file_path):
        if 'species.csv' in file_path:
            return MOCK_SPECIES_DATA.copy()
        # ... handle other CSV files
    mock_read_csv.side_effect = side_effect_read_csv
```

#### Test Isolation
Tests are kept isolated through:
- Separate test database for each test session
- Database cleanup after tests complete
- Mock objects for external dependencies
- Test fixtures with appropriate scoping

#### Current Test Coverage
The test suite includes:
- 67 backend/API tests
- 13 client library tests
- Model validation tests
- Integration tests
Total: 80 tests

Test coverage spans:
- All API endpoints
- Database models and relationships
- Client library functions
- Data validation and error handling
- Integration scenarios

#### Test Results and Monitoring
Test results provide:
- Detailed error messages
- Test execution times
- Coverage reports
- Warning messages for deprecated features

Current test status:
- All 80 tests passing
- Non-critical warnings:
  - SQLAlchemy Query.get() deprecation
  - Flask-RestX jsonschema deprecation

#### Phase 8: Documentation and Deployment

Documentation was maintained throughout development:

1. **API Documentation**:
   ```python
   @api.doc('get_species',
           params={'species_id': 'The species identifier'},
           responses={
               200: 'Success',
               404: 'Species not found'
           })
   def get(self, species_id):
       """Retrieve a species by ID"""
       return Species.query.get_or_404(species_id)
   ```

2. **Usage Examples**:
   ```python
   # Example: Analyzing behavior patterns
   client = ACDBClient()
   behaviors = client.get_behaviors_by_species('Pan_troglodytes')
   patterns = client.analyze_patterns(behaviors)
   client.plot_patterns(patterns)
   ```

### 4.2 Component Integration

The system components were integrated through the following connections:

1. **Data Flow**
```
[CSV Files] → [init_db.py] → [SQLite Database] → [Flask Backend] → [API Endpoints]
                                                                 ↓
[Client Library] ← [API Calls] ← [Frontend/External Applications]
```

2. **Component Communication**
- Frontend → Backend: REST API calls using AJAX
- Client Library → Backend: HTTP requests to API endpoints
- Backend → Database: SQLAlchemy ORM queries
- Database → File System: SQLite database file

3. **Data Processing Pipeline**
```
Raw Data (CSV) → Data Cleaning → Database Import → API Processing → Client Processing → Visualization
```

### 4.3 Technical Decisions and Rationale

1. **Technology Stack Selection**
   - **Flask**: Chosen for its lightweight nature and flexibility
   - **SQLite**: Selected for simplicity and portability
   - **SQLAlchemy**: Used for robust ORM capabilities
   - **Bootstrap**: Chosen for rapid UI development
   - **Chart.js**: Selected for interactive visualizations

2. **Architecture Decisions**
   - **RESTful API**: Enables loose coupling and scalability
   - **ORM Pattern**: Provides database abstraction and type safety
   - **MVC Pattern**: Separates concerns in the backend
   - **Factory Pattern**: Used in client library for flexibility

3. **Data Management**
   - **CSV Import**: Enables easy data updates and modifications
   - **Data Validation**: Ensures data integrity
   - **Error Handling**: Robust error management throughout the stack

4. **Security Considerations**
   - Input validation on all endpoints
   - SQL injection prevention through ORM
   - CORS configuration for API access
   - Error message sanitization

### 4.4 Development Challenges and Solutions

1. **Data Import Challenges**
   - **Challenge**: Inconsistent data formats in CSV files
   - **Solution**: Implemented robust data cleaning in init_db.py with safe_int_convert function
   
2. **Database Relations**
   - **Challenge**: Complex relationships between entities
   - **Solution**: Carefully designed foreign key relationships and junction tables

3. **API Performance**
   - **Challenge**: Large dataset query performance
   - **Solution**: Implemented pagination and optimized database queries

4. **Frontend Responsiveness**
   - **Challenge**: Dynamic data updates and visualization
   - **Solution**: Implemented efficient AJAX calls and data caching

### 4.5 Quality Assurance

1. **Code Quality**
   - Type hints throughout the codebase
   - Comprehensive docstrings
   - Consistent code style (PEP 8)
   - Regular code reviews

2. **Testing Strategy**
   - Unit tests for core functionality
   - Integration tests for API endpoints
   - End-to-end tests for critical flows
   - Continuous testing during development

3. **Documentation**
   - API documentation with Swagger
   - Comprehensive README
   - Code comments and docstrings
   - Usage examples and tutorials

## 5. Results
The project has successfully delivered:

1. Backend Achievements:
   - Fully functional REST API with 20+ endpoints
   - Robust data model supporting complex relationships
   - Enhanced error handling and validation, including:
     - Proper foreign key constraint violation handling
     - Improved database initialization sequence
     - Better empty query handling in behavior search
   - Efficient database operations with proper transaction management

2. Frontend Achievements:
   - Intuitive web interface
   - Interactive data visualizations
   - Responsive design
   - Search and filtering capabilities

3. Client Library Achievements:
   - Complete API coverage
   - Visualization tools
   - Analysis capabilities
   - Comprehensive documentation

4. Testing Results:
   - 80 tests now passing (67 backend + 13 client tests)
   - Enhanced test suite with proper dependency setup
   - Robust integration tests for database operations
   - Performance testing results within targets
   - Improved error handling validation in tests
   - Fixed foreign key constraint handling
   - Added setup_test_dependencies function
   - Modified error response format for consistency
   - Updated test assertions to match actual error messages
   - Improved validation error messages
   - Fixed test expectations for foreign key violations
   - 12 remaining non-critical warnings:
     - 10 SQLAlchemy legacy Query.get() method warnings
     - 2 Flask-RestX jsonschema deprecation warnings

Key Improvements from Recent Updates:
- Fixed database initialization sequence to handle foreign key constraints properly
- Enhanced behavior search endpoint to handle empty queries correctly
- Improved error messages for foreign key violations
- Added proper test dependencies setup for more reliable testing
- Fixed test expectations for error responses
- Removed session management in client library in favor of direct requests
- Fixed behavior group endpoint path consistency
- Updated error handling in get_species_by_canonical_id
- Changed from raising ValueError to returning None for not found cases
- Fixed test assertions to match actual API endpoints
- All client tests now passing

Limitations:
- Currently limited to pre-loaded datasets
- No real-time data updates
- Limited to specific behavior categories
- Some non-critical warnings remain (SQLAlchemy legacy methods, Flask-RestX deprecations)

## 6. Conclusion
The ACDB project successfully addresses the need for a comprehensive animal cultural behavior database system. The implementation provides:

### Mapping Requirements to Implementation
| Requirement                                   | Implementation Reference                                  |
|-----------------------------------------------|----------------------------------------------------------|
| Database-backed web service                   | Flask + SQLAlchemy backend, SQLite database               |
| CRUD operations                              | REST API endpoints for all entities                       |
| Advanced operations (stats, queries)          | Aggregation, search, and statistics endpoints             |
| Flask framework                              | All backend logic implemented in Flask                    |
| Client library for API interaction            | acdb_client Python package                               |
| Diagram/plot generation                      | Client library visualization methods (matplotlib, seaborn)|
| GIT version management                       | All code versioned in GIT, with workflow as described     |
| Object-oriented design                        | Classes for models, API, client, analysis, visualization  |
| Dependency management                        | Pipenv, Pipfile, wheel packaging for client               |
| Unit testing                                 | Pytest, 80+ tests, backend and client coverage            |

### Software Engineering Best Practices
The project demonstrates:
- Robust OOP design (encapsulation, inheritance, abstraction, polymorphism)
- Modular, maintainable codebase
- Automated testing and CI practices
- Clear documentation and API specification
- Reproducible environments and dependency management
- Effective use of version control and collaborative workflow

### Dataset and Scientific Impact
By leveraging the ACDB dataset (Basava et al., 2025), this project provides a unique platform for research, education, and conservation, enabling new insights into animal cultural behaviors and their ecological significance.

## Technical Documentation

### System Architecture

The system is implemented using a modular architecture with clear separation of concerns:

#### Directory Structure
```
project_root/
│
├── acdb/                # Main source code
│   ├── backend/        # Backend API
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

#### Component Overview
- **Backend:** Flask-based REST API, SQLite database, ORM models
- **Frontend:** HTML/CSS/JS (Bootstrap, Chart.js), dynamic data visualization
- **Client Library:** Python package for API access, analysis, and visualization
- **Data:** CSV files for initial import, SQLite for persistent storage

### Data Model & Database Schema

#### Entity-Relationship Diagram
```
[Species] 1---* [Groups] 1---* [Behaviors]
   |            |
   |            *---* [GroupInteractions]
   |            |
   |            *---* [Sources]
   *---* [Sources]
```

#### Models Implementation
Each model is implemented in its own file under `acdb/backend/app/models/`:

##### Species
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

##### Groups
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

##### Behaviors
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

##### Sources
- `source_id` (str, PK)
- `title` (str)
- `year` (int)
- `authors` (str)
- `doi` (str)
- `methods` (str)

### Backend Implementation

#### Frameworks & Libraries
- **Flask**: Web server and REST API
- **Flask-RESTx**: API documentation (Swagger UI)
- **SQLAlchemy**: ORM for database models
- **Pandas**: Data import and manipulation (init_db.py)
- **pytest**: Testing

#### API Endpoints

##### Species
- `GET /api/species/` – List all species
- `POST /api/species/` – Create a new species
- `GET /api/species/<species_id>` – Get species by numeric ID
- `PUT /api/species/<species_id>` – Update species
- `DELETE /api/species/<species_id>` – Delete species
- `GET /api/species/canonical/<canonical_id>` – Get by canonical ID
- `GET /api/species/class/<class_name>` – Get by class
- `GET /api/species/stats/class` – Class distribution stats

##### Groups
- `GET /api/groups/` – List all groups
- `POST /api/groups/` – Create a new group
- `GET /api/groups/<group_id>` – Get group by ID
- `PUT /api/groups/<group_id>` – Update group
- `DELETE /api/groups/<group_id>` – Delete group
- `GET /api/groups/species/<species_id>` – Get groups by species
- `GET /api/groups/stats/size` – Group size stats

##### Behaviors
- `GET /api/behaviors/` – List all behaviors (pagination/filtering)
- `POST /api/behaviors/` – Create a new behavior
- `GET /api/behaviors/<behavior_id>` – Get behavior by ID
- `PUT /api/behaviors/<behavior_id>` – Update behavior
- `DELETE /api/behaviors/<behavior_id>` – Delete behavior
- `GET /api/behaviors/group/<group_id>` – Get behaviors by group
- `GET /api/behaviors/stats/transmission` – Transmission stats
- `GET /api/behaviors/search?q=<query>` – Search behaviors
- `GET /api/behaviors/timeline` – Behavior timeline

##### Sources
- `GET /api/sources/` – List all sources
- `POST /api/sources/` – Create a new source
- `GET /api/sources/<source_id>` – Get source by ID
- `PUT /api/sources/<source_id>` – Update source
- `DELETE /api/sources/<source_id>` – Delete source
- `GET /api/sources/year/<year>` – Get sources by year

**Advanced Endpoints:**
- Full-text search, statistics, and timeline endpoints for advanced queries and visualizations.

#### Error Handling & Validation
- Custom error classes for 404, validation, and database errors
- Input validation for all POST/PUT endpoints
- Consistent error responses for API consumers

#### Database Initialization
- `init_db.py` loads CSVs into the database, mapping old IDs to new ones
- Uses pandas for robust CSV parsing and cleaning
- Handles edge cases (e.g., missing values, non-numeric fields)

### Frontend Implementation

#### Technologies
- **HTML5/CSS3**: Structure and styling (Bootstrap for layout)
- **JavaScript/jQuery**: Dynamic content and AJAX
- **Chart.js**: Data visualization (pie charts, bar charts, etc.)

#### Features & UI Flow
- **Search Behaviors:** Live search with pagination
- **Data Visualizations:**
  - Behaviors by domain (pie chart)
  - Species distribution (bar chart)
- **Statistics Panel:** Key stats on behaviors, species, and groups
- **Quick Links:** API docs, raw data endpoints
- **Responsive Design:** Mobile-friendly layout

### Python Client Library

#### Features
- **API Access:** Direct HTTP requests to all CRUD and query endpoints
- **Data Analysis:** Fetch, filter, and aggregate data
- **Visualization:** Matplotlib/Seaborn/Chart.js plots
- **Advanced Analysis:** Behavior pattern analysis, taxonomic distributions
- **Type Hints:** For better IDE support
- **Error Handling:** Consistent error handling with None returns for not found cases
- **Pagination Support:** Automatic handling of paginated responses

#### Example Usage
```python
from acdb_client.client import ACDBClient

client = ACDBClient()

# Basic CRUD operations
species = client.get_all_species()
behaviors = client.get_behaviors_by_group(group_id=1)

# Get species by canonical ID (returns None if not found)
species = client.get_species_by_canonical_id('Pan_troglodytes')

# Visualization methods
client.plot_class_distribution()
client.plot_species_by_class_pie()
client.plot_behavior_heatmap()
client.plot_behavior_timeline()
client.plot_taxonomic_distributions()
client.plot_geographic_distribution()

# Analysis and reporting
client.generate_summary_report()
client.analyze_behavior_patterns()
client.show_behavior_catalog()
```

#### Visualization Methods
- `plot_class_distribution()` – Bar plot of species by class
- `plot_species_by_class_pie()` – Pie chart of species distribution
- `plot_behavior_heatmap()` – Heatmap of behaviors and transmission types
- `plot_behavior_timeline()` – Timeline of behavior observations
- `plot_behavior_network()` – Network visualization of species-behavior relationships
- `plot_behavior_analysis()` – Comprehensive behavior pattern analysis
- `plot_taxonomic_distributions()` – Multi-faceted taxonomic analysis
- `plot_geographic_distribution()` – World map of behavior locations
- `plot_transmission_distribution()` – Distribution of transmission types
- `plot_species_behavior_counts()` – Behavior counts by species

#### Analysis Methods
- `analyze_behavior_patterns()` – Statistical analysis of behavior data
- `generate_summary_report()` – Comprehensive database summary
- `show_behavior_catalog()` – Detailed behavior catalog with search
- `show_behavior_details()` – In-depth behavior information display
- `search_behavior_catalog()` – Full-text search in behavior data
- `list_behavior_ids()` – List all available behavior IDs
- `list_species_ids()` – List all available species IDs

### Testing

#### Backend Tests
- Located in `acdb/backend/tests/`
- Unit tests for models, validation, and utilities
- API tests for endpoints and error handling
- Improved test dependency setup with `setup_test_dependencies` function
- Enhanced error response validation
- Run with: `PYTHONPATH=. pytest acdb/backend/tests/`

Key Test Improvements:
1. **Test Dependencies**:
   ```python
   def setup_test_dependencies(client):
       """Create required species and sources for testing behaviors"""
       # Create test species
       species = {
           "canonical_id": "TEST001",
           "common_name": "Test Species",
           "canonicalName": "Testus speciesus"
       }
       response = client.post('/api/species/',
                          data=json.dumps(species),
                          content_type='application/json')
       assert response.status_code == 201
       species_data = json.loads(response.data)
       species_id = species_data['id']

       # Create test source
       source = {
           "source_id": "test_source",
           "title": "Test Source",
           "year": 2025,
           "authors": "Test Author"
       }
       response = client.post('/api/sources/',
                          data=json.dumps(source),
                          content_type='application/json')
       assert response.status_code == 201

       # Create test group
       group = {
           "group_id": 1,
           "group_name": "Test Group",
           "species_id": species_id,
           "canonical_species_id": "TEST001"
       }
       response = client.post('/api/groups/',
                          data=json.dumps(group),
                          content_type='application/json')
       assert response.status_code == 201

       return species_id
   ```

2. **Error Handling Tests**:
   ```python
   def test_behavior_relationships(client):
       """Test behavior relationships with groups and sources"""
       setup_test_dependencies(client)
       
       # Test creating behavior with non-existent group
       test_behavior = {
           "behavior_id": 301,
           "behavior": "Test behavior",
           "group_id": 99999,  # Non-existent group
           "behavior_description": "Test description",
           "behavior_source": "test_source"
       }
       response = client.post('/api/behaviors/',
                          data=json.dumps(test_behavior),
                          content_type='application/json')
       assert response.status_code == 400
       data = json.loads(response.data)
       assert "foreign key constraint violation" in data['message'].lower()
   ```

3. **Search Functionality Tests**:
   ```python
   def test_behavior_search(client):
       """Test behavior search functionality"""
       setup_test_dependencies(client)

       # Create test behaviors
       behaviors = [
           {
               "behavior_id": 201,
               "behavior": "Foraging behavior",
               "group_id": 1,
               "behavior_description": "Complex foraging techniques",
               "behavior_source": "test_source",
               "domains": "foraging"
           }
       ]
       
       for behavior in behaviors:
           response = client.post('/api/behaviors/',
                              data=json.dumps(behavior),
                              content_type='application/json')
           assert response.status_code == 201

       # Test empty search query
       response = client.get('/api/behaviors/search?q=')
       assert response.status_code == 200
       data = json.loads(response.data)
       assert len(data) == 0
   ```

4. **Database Error Tests**:
   ```python
   def test_behavior_database_error(client, monkeypatch):
       """Test behavior endpoints handle database errors gracefully"""
       def mock_db_error(*args, **kwargs):
           raise Exception("Database connection error")

       monkeypatch.setattr("sqlalchemy.orm.session.Session.execute", mock_db_error)

       response = client.get('/api/behaviors/')
       assert response.status_code == 500
       data = json.loads(response.data)
       assert 'message' in data
       assert data['status'] == 500
   ```

Current Test Status:
- Total Tests: 80+
- All tests passing
- Remaining Warnings:
  - SQLAlchemy legacy Query.get() method usage (non-critical)
  - pytest warning about return values in test functions (non-critical)

#### Client Library Tests
- Located in `acdb/client/tests/`
- Test all client methods and analysis tools
- Run with: `PYTHONPATH=. pytest acdb/client/tests/`

### Data Sources
- CSV files for initial data import
- SQLite database for persistent storage
- Original dataset from research repository

### Development Process & Rationale
- Requirements gathering and planning
- Data model design
- Backend development with Flask
- Frontend development with Bootstrap
- Client library implementation
- Comprehensive testing
- Documentation

### Glossary & Definitions
- **CRUD:** Create, Read, Update, Delete operations
- **RESTful API:** Web API following REST principles
- **ORM:** Object-Relational Mapping
- **Behavioral Transmission:** Vertical (parent-offspring), horizontal (peer-to-peer), oblique (non-parent adult to young)

## References
https://datadiversitylab.github.io/ACDB/ by Kiran Chetana Basava, Md Nafis Ul Alam, Kristen Martinet, Liam Roberts, Paige Cherry, Hector Garcia-Verdugo, and Cristian Roman Palacios. 