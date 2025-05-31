import pytest
import pandas as pd
import sys
import os

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../../')))
from init_db import safe_int_convert, init_db # Now importing from the root directory
from unittest.mock import patch, MagicMock

# Tests for safe_int_convert
@pytest.mark.parametrize(
    "input_value, expected_output",
    [
        (5, 5),
        (0, 0),
        (-10, -10),
        (50.0, 50),
        (0.0, 0),
        (50.5, 50), # Float truncation
        ("5", 5),
        ("0", 0),
        ("-10", -10),
        ("50.0", 50),
        (None, None),
        (float('nan'), None),
        (pd.NA, None),
        ("not searched", None),
        ("unknown", None),
        ("n/a", None),
        ("", None),
        ("abc", None),
        ("12a", None),
        ([1,2], None) # Test with a list, should be None
    ]
)
def test_safe_int_convert(input_value, expected_output):
    assert safe_int_convert(input_value) == expected_output

# Test with pd.Series element, which might be the actual input type from iterrows
def test_safe_int_convert_pandas_series_nan():
    series_nan = pd.Series([float('nan')])
    assert safe_int_convert(series_nan[0]) is None

def test_safe_int_convert_pandas_series_valid_float_str():
    series_float_str = pd.Series(["123.0"])
    assert safe_int_convert(series_float_str[0]) == 123

def test_safe_int_convert_pandas_series_text():
    series_text = pd.Series(["text_val"])
    assert safe_int_convert(series_text[0]) is None 

# Mock data for CSV files
# These need to be carefully crafted to match expected columns and relationships.
# For simplicity, using minimal columns here. Add more as needed for thorough testing.

MOCK_SOURCES_DATA = pd.DataFrame({
    'source_id': ['SRC001', 'SRC002'],
    'title': ['Test Source 1', 'Test Source 2'],
    'year': [2020, 2021],
    'authors': ['Author 1', 'Author 2'],
    'doi': ['10.1234/test1', '10.1234/test2']
})

MOCK_SPECIES_DATA = pd.DataFrame({
    'canonical_id': ['SP001', 'SP002'],
    'common_name': ['Test Species 1', 'Test Species 2'],
    'GBIF': [1, 2],
    'canonicalName': ['Testus speciesus 1', 'Testus speciesus 2'],
    'Genus': ['Testus', 'Testus'],
    'Family': ['Testidae', 'Testidae'],
    'Ordr': ['Testiformes', 'Testiformes'],
    'Class': ['Testia', 'Testia'],
    'Phylum': ['Testizoa', 'Testizoa'],
    'primary_social_unit': ['group', 'group'],
    'unit_evidence': ['evidence1', 'evidence2'],
    'unit_source': ['SRC001', 'SRC002'],
    'IUCN': ['LC', 'LC']
})

MOCK_GROUPS_DATA = pd.DataFrame({
    'group_id': [1, 2],
    'canonical_species_id': ['SP001', 'SP002'],
    'group_name': ['Test Group 1', 'Test Group 2'],
    'group_level': [1, 1],
    'group_above': [None, None],
    'size': [10, 15],
    'size_evidence': ['evidence1', 'evidence2'],
    'size_date': [2020, 2021],
    'size_source': ['SRC001', 'SRC002'],
    'location_evidence': ['evidence1', 'evidence2'],
    'location_source': ['SRC001', 'SRC002'],
    'lat': [0.0, 1.0],
    'long': [0.0, 1.0]
})

MOCK_BEHAVIORS_DATA = pd.DataFrame({
    'behavior_id': [1, 2],
    'group_id': [1, 2],
    'behavior': ['Test Behavior 1', 'Test Behavior 2'],
    'behavior_description': ['Description 1', 'Description 2'],
    'behavior_source': ['SRC001', 'SRC002'],
    'start_date': [2020, 2021],
    'end_date': [2021, 2022],
    'vertical': ['yes', 'no'],
    'vertical_evidence': ['evidence1', None],
    'vertical_source': ['SRC001', None],
    'horizontal': ['no', 'yes'],
    'horizontal_evidence': [None, 'evidence2'],
    'horizontal_source': [None, 'SRC002'],
    'oblique': [None, None],
    'oblique_evidence': [None, None],
    'oblique_source': [None, None],
    'domains': ['foraging', 'social'],
    'domains_evidence': ['evidence1', 'evidence2'],
    'domains_source': ['SRC001', 'SRC002'],
    'anth_effects': [None, None],
    'anth_source': [None, None]
})

# This import needs to be here or structured differently if init_db.py is not in root
# For now, assume PYTHONPATH is set correctly or init_db.py is in a discoverable path.
from init_db import init_db
# If acdb is a package and init_db is part of it, direct import might fail without proper path setup
# For testing, it might be better to refactor init_db to be callable from elsewhere
# or ensure the test runner sets up PYTHONPATH for init_db.py to be found as a top-level module.

# To use the db fixture, we need access to the models from the app
from acdb.backend.app.models import Source, Species, Group, Behavior

@patch('pandas.read_csv')
def test_init_db_populates_data(mock_read_csv, db, session): # db fixture for setup/teardown
    """Test that init_db correctly populates the database using mocked CSV data."""
    
    # Configure the mock to return different DataFrames for different CSV files
    def side_effect_read_csv(file_path):
        if 'sources.csv' in file_path:
            return MOCK_SOURCES_DATA.copy()
        elif 'species.csv' in file_path:
            return MOCK_SPECIES_DATA.copy()
        elif 'groups.csv' in file_path:
            return MOCK_GROUPS_DATA.copy()
        elif 'behaviors.csv' in file_path:
            return MOCK_BEHAVIORS_DATA.copy()
        return pd.DataFrame() # Default empty DataFrame

    mock_read_csv.side_effect = side_effect_read_csv

    # Call init_db (it uses the app_context from the db fixture implicitly via app import)
    # Make sure init_db.py can find 'app' and 'db' from acdb.backend.app
    init_db() 

    # Assertions
    assert session.query(Source).count() == 2
    assert session.query(Species).count() == 2
    assert session.query(Group).count() == 2
    assert session.query(Behavior).count() == 2

    # Sample data verification
    source1 = session.get(Source, 'SRC001')
    assert source1 is not None
    assert source1.title == 'Test Source 1'

    # Verify species_id mapping and data conversion for groups
    # Species SP_CANONICAL_1 should get a new numeric ID (e.g., 1 if it's the first)
    # Species SP_CANONICAL_2 should get a new numeric ID (e.g., 2)
    species_alpha = session.query(Species).filter_by(canonical_id='SP001').first()
    species_beta = session.query(Species).filter_by(canonical_id='SP002').first()
    assert species_alpha is not None
    assert species_beta is not None

    group_alpha_one = session.query(Group).filter_by(group_id=1).first()
    assert group_alpha_one is not None
    assert group_alpha_one.canonical_species_id == 'SP001'
    assert group_alpha_one.group_level == 1 # Test safe_int_convert
    assert group_alpha_one.size == 10

    group_beta_one = session.query(Group).filter_by(group_id=2).first()
    assert group_beta_one is not None
    assert group_beta_one.canonical_species_id == 'SP002'
    assert group_beta_one.group_level == 1 # Test safe_int_convert from "2.0"
    assert group_beta_one.size == 15 

    behavior1 = session.get(Behavior, 1)
    assert behavior1 is not None
    assert behavior1.behavior == 'Test Behavior 1'
    assert behavior1.group_id == 1

    # Test that 'Order' from CSV was mapped to 'Ordr' in Species model
    assert species_alpha.Ordr == 'Testiformes'

    # Check if the print statement was called (optional, might require more mock setup for stdout)
    # For now, primary focus is data integrity. 