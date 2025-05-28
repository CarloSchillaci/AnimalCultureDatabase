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
    'source_id': ['S1', 'S2'],
    'title': ['Source One', 'Source Two'],
    'year': [2020, 2021],
    'authors': ['Author A', 'Author B'],
    'doi': ['doi1', 'doi2'],
    'methods': ['Method X', 'Method Y']
})

MOCK_SPECIES_DATA = pd.DataFrame({
    'species_id': ['SP_CANONICAL_1', 'SP_CANONICAL_2'], # This is the old ID, now canonical_id
    'common_name': ['Species Alpha', 'Species Beta'],
    'GBIF': [123, 456],
    'canonicalName': ['Specia alpha canon', 'Specia beta canon'],
    'Genus': ['GenusA', 'GenusB'],
    'Family': ['FamilyA', 'FamilyB'],
    'Order': ['OrderA', 'OrderB'], # CSV has 'Order', model has 'Ordr'
    'Class': ['ClassA', 'ClassB'],
    'Phylum': ['PhylumA', 'PhylumB'],
    'primary_social_unit': ['Solitary', 'Pair'],
    'unit_evidence': ['Observed', 'Reported'],
    'unit_source': ['S1', 'S2'],
    'IUCN': ['LC', 'NT']
})

MOCK_GROUPS_DATA = pd.DataFrame({
    'group_id': [1001, 1002, 1003],
    'species_id': ['SP_CANONICAL_1', 'SP_CANONICAL_2', 'SP_CANONICAL_1'], # Old string ID
    'group_name': ['Group Alpha One', 'Group Beta One', 'Group Alpha Two'],
    'group_level': [1, '2.0', 'n/a'], # Test safe_int_convert
    'group_above': [None, 'ParentGroup', None],
    'size': [10, '20', 'unknown'], # Test safe_int_convert
    'size_evidence': ['Count', 'Estimate', None],
    'size_date': [20220101, '20220102.0', None], # Test safe_int_convert
    'size_source': ['S1', 'S2', 'S1'],
    'location_evidence': [None, 'GPS', None],
    'location_source': [None, 'S2', None],
    'lat': [10.1, 11.2, 12.3],
    'long': [-10.1, -11.2, -12.3]
})

MOCK_BEHAVIORS_DATA = pd.DataFrame({
    'behavior_id': [2001, 2002],
    'group_id': [1001, 1002],
    'behavior': ['Eating', 'Sleeping'],
    'behavior_description': ['Consuming food', 'Resting state'],
    'behavior_source': ['S1', 'S2'],
    'start_date': [20230101, 20230102],
    'end_date': [20230101, None],
    'vertical': ['yes', None],
    'vertical_evidence': ['Direct obs', None],
    'horizontal': [None, 'no'],
    'horizontal_evidence': [None, 'Indirect obs'],
    'oblique': ['maybe', None],
    'oblique_evidence': ['Hearsay', None],
    'domains': ['Foraging', 'Resting'],
    'domains_evidence': ['Field notes', None]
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
    assert session.query(Group).count() == 3
    assert session.query(Behavior).count() == 2

    # Sample data verification
    source1 = session.get(Source, 'S1')
    assert source1 is not None
    assert source1.title == 'Source One'

    # Verify species_id mapping and data conversion for groups
    # Species SP_CANONICAL_1 should get a new numeric ID (e.g., 1 if it's the first)
    # Species SP_CANONICAL_2 should get a new numeric ID (e.g., 2)
    species_alpha = session.query(Species).filter_by(canonical_id='SP_CANONICAL_1').first()
    species_beta = session.query(Species).filter_by(canonical_id='SP_CANONICAL_2').first()
    assert species_alpha is not None
    assert species_beta is not None

    group_alpha_one = session.query(Group).filter_by(group_id=1001).first()
    assert group_alpha_one is not None
    assert group_alpha_one.species_id == species_alpha.id
    assert group_alpha_one.canonical_species_id == 'SP_CANONICAL_1'
    assert group_alpha_one.group_level == 1 # Test safe_int_convert
    assert group_alpha_one.size == 10

    group_beta_one = session.query(Group).filter_by(group_id=1002).first()
    assert group_beta_one is not None
    assert group_beta_one.species_id == species_beta.id
    assert group_beta_one.canonical_species_id == 'SP_CANONICAL_2'
    assert group_beta_one.group_level == 2 # Test safe_int_convert from "2.0"
    assert group_beta_one.size == 20 

    group_alpha_two = session.query(Group).filter_by(group_id=1003).first()
    assert group_alpha_two is not None
    assert group_alpha_two.species_id == species_alpha.id
    assert group_alpha_two.group_level is None # Test safe_int_convert from "n/a"
    assert group_alpha_two.size is None # Test safe_int_convert from "unknown"

    behavior1 = session.get(Behavior, 2001)
    assert behavior1 is not None
    assert behavior1.behavior == 'Eating'
    assert behavior1.group_id == 1001

    # Test that 'Order' from CSV was mapped to 'Ordr' in Species model
    assert species_alpha.Ordr == 'OrderA'

    # Check if the print statement was called (optional, might require more mock setup for stdout)
    # For now, primary focus is data integrity. 