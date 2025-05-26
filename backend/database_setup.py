import os
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
# from sqlalchemy.exc import IntegrityError # No longer directly used here, session handles it

# Import Base and models from backend.models
from backend.models import Base, Source, Species, Group, Behavior

# Database path (SQLite file will be in the data directory)
# DATABASE_URL = "sqlite:///../data/acdb.sqlite" # Defined in models.py or app config
DATA_DIR = os.path.join(os.path.dirname(__file__), '../data')

# Define SQLAlchemy Models - REMOVED, imported from backend.models

# engine = create_engine(DATABASE_URL) # Engine will be created in init_db or passed
# SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine) # Session will be created in load_data or passed

def init_db():
    # Create an absolute path for the database file
    # The database file will be named acdb.sqlite in the data directory (sibling to backend)
    db_file_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '../data/acdb.sqlite'))
    
    # Create the data directory if it doesn't exist
    data_dir_abs = os.path.dirname(db_file_path)
    if not os.path.exists(data_dir_abs):
        os.makedirs(data_dir_abs)
        print(f"Created directory: {data_dir_abs}")

    # Adjust engine URL to use the absolute path
    local_engine = create_engine(f"sqlite:///{db_file_path}")
    
    Base.metadata.drop_all(bind=local_engine) # Drop all tables first
    Base.metadata.create_all(bind=local_engine)
    print(f"Database initialized at {db_file_path}")
    return local_engine

def load_data_from_csv(engine_to_use):
    # Create a new session for data loading
    Session = sessionmaker(autocommit=False, autoflush=False, bind=engine_to_use)
    session = Session()

    # Order of loading: sources, species, groups, behaviors

    # 1. Load Sources
    try:
        sources_df = pd.read_csv(os.path.join(DATA_DIR, 'sources.csv'))
        # No major renaming needed if model attributes match CSV or are handled by `name` in Column
        for index, row in sources_df.iterrows():
            source_data = row.to_dict()
            # Handle potential NaN for integer year, though not explicitly an issue here
            if 'year' in source_data and pd.isna(source_data['year']):
                source_data['year'] = None 
            source = Source(**source_data)
            session.add(source)
        session.commit()
        print("Sources data loaded.")
    except Exception as e:
        session.rollback()
        print(f"Error loading sources: {e}")
        raise # Re-raise after rollback to stop execution if sources fail

    # 2. Load Species
    try:
        species_df = pd.read_csv(os.path.join(DATA_DIR, 'species.csv'))
        species_df.rename(columns={
            'GBIF': 'gbif',
            'canonicalName': 'canonical_name',
            'Genus': 'genus',
            'Family': 'family',
            'Ordr': 'order',
            'Class': 'class_',
            'Phylum': 'phylum',
            'unit_source': 'unit_source_id',
            'IUCN': 'iucn_status'
        }, inplace=True)
        for index, row in species_df.iterrows():
            species_data = row.to_dict()
            if pd.isna(species_data.get('unit_source_id')):
                species_data['unit_source_id'] = None
            # Handle potential NaN for integer gbif
            if 'gbif' in species_data and pd.isna(species_data['gbif']):
                species_data['gbif'] = None 
            species_entry = Species(**species_data)
            session.add(species_entry)
        session.commit()
        print("Species data loaded.")
    except Exception as e:
        session.rollback()
        print(f"Error loading species: {e}")
        raise

    existing_species_ids = {s.species_id for s in session.query(Species.species_id).all()}
    existing_source_ids = {s.source_id for s in session.query(Source.source_id).all()}

    # 3. Load Groups
    try:
        groups_df = pd.read_csv(os.path.join(DATA_DIR, 'groups.csv'))
        groups_df.rename(columns={
            'size_source': 'size_source_id',
            'location_source': 'location_source_id',
            'lat': 'latitude',
            'long': 'longitude'
        }, inplace=True)
        
        if 'group_id' not in groups_df.columns:
            groups_df.insert(0, 'group_id', range(1, 1 + len(groups_df)))

        for index, row in groups_df.iterrows():
            group_data = row.to_dict()
            if group_data['species_id'] not in existing_species_ids:
                print(f"Skipping group row {index+2} due to invalid species_id: {group_data['species_id']}")
                continue
            
            fks_to_check = ['size_source_id', 'location_source_id']
            for fk_col in fks_to_check:
                if pd.notna(group_data.get(fk_col)) and group_data[fk_col] not in existing_source_ids:
                    print(f"Skipping group row {index+2} for group_id {group_data.get('group_id')} due to invalid {fk_col}: {group_data[fk_col]}")
                    group_data[fk_col] = None
                elif pd.isna(group_data.get(fk_col)):
                    group_data[fk_col] = None
            
            # Handle potential NaNs for integer/float columns
            for col in ['group_level', 'size', 'size_date', 'latitude', 'longitude']:
                if col in group_data and pd.isna(group_data[col]):
                    group_data[col] = None

            group = Group(**group_data)
            session.add(group)
        session.commit()
        print("Groups data loaded.")
    except Exception as e:
        session.rollback()
        print(f"Error loading groups: {e}")
        raise

    existing_group_ids_db = {g.group_id for g in session.query(Group.group_id).all()}

    # 4. Load Behaviors
    try:
        behaviors_df = pd.read_csv(os.path.join(DATA_DIR, 'behaviors.csv'))
        behaviors_df.rename(columns={
            'behavior': 'behavior_name',
            'behavior_source': 'behavior_source_id',
            'vertical': 'vertical_transmission',
            'vertical_source': 'vertical_source_id',
            'horizontal': 'horizontal_transmission',
            'horizontal_source': 'horizontal_source_id',
            'oblique': 'oblique_transmission',
            'oblique_source': 'oblique_source_id',
            'domains_source': 'domains_source_id',
            'anth_effects': 'anthropic_effects',
            'anth_source': 'anthropic_source_id'
        }, inplace=True)

        for index, row in behaviors_df.iterrows():
            behavior_data = row.to_dict()
            if pd.isna(behavior_data.get('group_id')) or behavior_data['group_id'] not in existing_group_ids_db:
                print(f"Skipping behavior row {index+2} due to missing or invalid group_id: {behavior_data.get('group_id')}")
                continue
            
            fk_columns = ['behavior_source_id', 'vertical_source_id', 'horizontal_source_id', 
                          'oblique_source_id', 'domains_source_id', 'anthropic_source_id']
            for fk_col in fk_columns:
                if pd.notna(behavior_data.get(fk_col)) and behavior_data[fk_col] not in existing_source_ids:
                    print(f"Warning: Behavior ID {behavior_data.get('behavior_id')} has invalid source ID {behavior_data[fk_col]} for column {fk_col}. Setting to None.")
                    behavior_data[fk_col] = None
                elif pd.isna(behavior_data.get(fk_col)):
                     behavior_data[fk_col] = None
            
            # Handle potential NaNs for integer columns
            for col in ['start_date', 'end_date']:
                 if col in behavior_data and pd.isna(behavior_data[col]):
                    behavior_data[col] = None

            behavior = Behavior(**behavior_data)
            session.add(behavior)
        session.commit()
        print("Behaviors data loaded.")
    except Exception as e:
        session.rollback()
        print(f"Error loading behaviors: {e}")
        raise
    finally:
        session.close()

if __name__ == "__main__":
    print("Initializing database and loading data...")
    # Ensure the data directory exists relative to this script
    if not os.path.exists(DATA_DIR):
        os.makedirs(DATA_DIR)
        print(f"Created data directory: {DATA_DIR}")

    db_engine = init_db()
    try:
        load_data_from_csv(db_engine)
        print("Database setup complete.")
        print(f"Database file should be at: {os.path.abspath(os.path.join(DATA_DIR, '../data/acdb.sqlite'))}") 
    except Exception as e:
        print(f"Data loading failed: {e}")
        print("Database schema was created, but data loading encountered an error.") 