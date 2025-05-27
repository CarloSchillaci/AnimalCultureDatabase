import pytest
from sqlalchemy.exc import IntegrityError
from acdb.backend.app.models.behaviors import Behavior
from acdb.backend.app.models.sources import Source
from acdb.backend.app.models.groups import Group, GroupInteraction
from acdb.backend.app.models.species import Species

# === Behavior Model Tests ===
def test_create_behavior(session):
    group = Group(group_id=1, group_name="Test Group")
    source = Source(source_id="test_source_b1", title="Test Source B1")
    session.add_all([group, source])
    session.commit()

    behavior_data = {
        "behavior_id": 101,
        "behavior": "Test Behavior",
        "group_id": group.group_id,
        "behavior_description": "A description for behavior 101",
        "behavior_source": source.source_id,
        "start_date": 2020,
        "end_date": 2021,
        "vertical": "yes"
    }
    behavior = Behavior(**behavior_data)
    session.add(behavior)
    session.commit()

    retrieved_behavior = session.get(Behavior, 101)
    assert retrieved_behavior is not None
    assert retrieved_behavior.behavior == "Test Behavior"
    assert retrieved_behavior.behavior_description == "A description for behavior 101"
    assert retrieved_behavior.start_date == 2020

def test_behavior_to_dict(session):
    behavior_data = {
        "behavior_id": 102,
        "behavior": "Dict Test Behavior",
        "group_id": 1, # Assuming group 1 might exist from other tests or setup
        "behavior_description": "Testing to_dict for behavior",
        "start_date": 2022,
        "end_date": 2023,
        "vertical": "no",
        "horizontal": "yes"
    }
    # Ensure related group exists or is created if necessary for the test context
    group = session.get(Group, 1) 
    if not group:
        group = Group(group_id=1, group_name="Fallback Group")
        session.add(group)
        session.commit()

    behavior = Behavior(**behavior_data)
    # session.add(behavior) # Not strictly needed to add to session if only testing to_dict on transient obj
    # session.commit()

    behavior_dict = behavior.to_dict()
    assert behavior_dict['behavior_id'] == 102
    assert behavior_dict['behavior'] == "Dict Test Behavior"
    assert behavior_dict['start_date'] == 2022
    assert behavior_dict['horizontal'] == "yes"

def test_behavior_group_relationship(session):
    group = Group(group_id=10, group_name="Primates")
    session.add(group)
    session.commit()

    behavior = Behavior(behavior_id=103, behavior="Foraging", group_id=group.group_id)
    session.add(behavior)
    session.commit()

    retrieved_behavior = session.get(Behavior, 103)
    assert retrieved_behavior.group is not None
    assert retrieved_behavior.group.group_name == "Primates"
    # Test backref (ensure Behavior.group relationship has backref='behaviors')
    assert len(group.behaviors) == 1
    assert group.behaviors[0].behavior == "Foraging"

# === Source Model Tests ===
def test_create_source(session):
    source_data = {
        "source_id": "Smith2023Genetics",
        "title": "A Study of Animal Sources",
        "year": 2023,
        "authors": "Smith, J. et al.",
        "doi": "10.1000/xyz12345",
        "methods": "Genetic analysis"
    }
    source = Source(**source_data)
    session.add(source)
    session.commit()

    retrieved_source = session.get(Source, "Smith2023Genetics")
    assert retrieved_source is not None
    assert retrieved_source.title == "A Study of Animal Sources"
    assert retrieved_source.year == 2023

def test_source_to_dict(): # No session needed if not persisting
    source_data = {
        "source_id": "Doe2024Review",
        "title": "Source Dictionary Test Review",
        "year": 2024,
        "authors": "Doe, A.",
        "doi": "10.1000/abc78901",
        "methods": "Literature Review"
    }
    source = Source(**source_data)
    source_dict = source.to_dict()
    assert source_dict['source_id'] == "Doe2024Review"
    assert source_dict['title'] == "Source Dictionary Test Review"
    assert source_dict['year'] == 2024

# === Group Model Tests ===
def test_create_group(session):
    species = Species(id=1, canonical_id="SPEC001", common_name="Test Lion")
    source = Source(source_id="Ref2023Size", title="Sizing Leopards")
    session.add_all([species, source])
    session.commit()

    group_data = {
        "group_id": 201,
        "species_id": species.id,
        "group_name": "Savannah Pride",
        "lat": 12.5,
        "long": -12.5,
        "size_source": source.source_id
    }
    group = Group(**group_data)
    session.add(group)
    session.commit()

    retrieved_group = session.get(Group, 201)
    assert retrieved_group is not None
    assert retrieved_group.group_name == "Savannah Pride"
    assert retrieved_group.lat == 12.5
    assert retrieved_group.size_source == "Ref2023Size"

def test_group_to_dict(): # No session needed if not persisting
    group_data = {
        "group_id": 202, "species_id": 1, "group_name": "Dict Group Test", "lat": 1.0, "long": 1.0
    }
    group = Group(**group_data)
    group_dict = group.to_dict()
    assert group_dict['group_id'] == 202
    assert group_dict['group_name'] == "Dict Group Test"
    assert group_dict['lat'] == 1.0

# === GroupInteraction Model Tests ===
def test_create_group_interaction(session):
    group = Group(group_id=301, group_name="Interacting Apes")
    source = Source(source_id="EventSrcAPE", title="Ape Interaction Record")
    session.add_all([group, source])
    session.commit()
    
    interaction_data = {
        "interaction_id": 401,
        "group_id": group.group_id,
        "interaction_type": "Playing",
        "interaction_date": 20231027,
        "interaction_source": source.source_id
    }
    interaction = GroupInteraction(**interaction_data)
    session.add(interaction)
    session.commit()

    retrieved_interaction = session.get(GroupInteraction, 401)
    assert retrieved_interaction is not None
    assert retrieved_interaction.interaction_type == "Playing"
    assert retrieved_interaction.interaction_date == 20231027

def test_group_interaction_to_dict(): # No session needed
    interaction_data = {
        "interaction_id": 402, "group_id": 3, "interaction_type": "Fighting", "interaction_date": 20231028
    }
    interaction = GroupInteraction(**interaction_data)
    interaction_dict = interaction.to_dict()
    assert interaction_dict['interaction_id'] == 402
    assert interaction_dict['interaction_type'] == "Fighting"

# === Species Model Tests ===
def test_create_species(session):
    source = Source(source_id="IUCN2023RedList", title="IUCN Red List Data")
    session.add(source)
    session.commit()

    species_data = {
        "canonical_id": "PANTR002",
        "common_name": "Bonobo",
        "GBIF": 12346,
        "canonicalName": "Pan paniscus",
        "Genus": "Pan",
        "Family": "Hominidae",
        "unit_source": source.source_id,
        "IUCN": "Endangered"
    }
    species = Species(**species_data)
    session.add(species)
    session.commit() 

    retrieved_species = Species.query.filter_by(canonical_id="PANTR002").first()
    assert retrieved_species is not None
    assert retrieved_species.common_name == "Bonobo"
    assert retrieved_species.Genus == "Pan"
    assert retrieved_species.id is not None

def test_species_to_dict(session): # Session needed for auto-ID
    species_data = {
        "canonical_id": "GORGO002", "common_name": "Western Gorilla", "Genus": "Gorilla"
    }
    species = Species(**species_data)
    session.add(species)
    session.commit()
    
    species_dict = species.to_dict()
    assert species_dict['canonical_id'] == "GORGO002"
    assert species_dict['common_name'] == "Western Gorilla"
    assert species_dict['id'] == species.id 

def test_species_canonical_id_unique(session):
    species1_data = {"canonical_id": "UNIQSP001", "common_name": "Unique Species One"}
    species1 = Species(**species1_data)
    session.add(species1)
    session.commit()

    species2_data = {"canonical_id": "UNIQSP001", "common_name": "Duplicate Canonical ID"}
    species2 = Species(**species2_data)
    session.add(species2)
    
    with pytest.raises(IntegrityError):
        session.commit()

def test_species_source_relationship(session):
    source = Source(source_id="UnitStudyXYZ", title="Social Units in XYZ")
    session.add(source)
    session.commit()

    species_data = {
        "canonical_id": "RELTESTSP01",
        "common_name": "Relation Test Species XYZ",
        "unit_source": source.source_id
    }
    species = Species(**species_data)
    session.add(species)
    session.commit()

    retrieved_species = Species.query.filter_by(canonical_id="RELTESTSP01").first()
    assert retrieved_species.unit_source == "UnitStudyXYZ"
    # To test the actual object, a relationship would be needed on Species model:
    # E.g., unit_source_obj = db.relationship("Source", foreign_keys=[unit_source])
    # Then: assert retrieved_species.unit_source_obj.title == "Social Units in XYZ" 