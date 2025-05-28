import pandas as pd
from acdb.backend.app import app, db
from acdb.backend.app.models import Species, Group, Behavior, Source

def safe_int_convert(value):
    # Check for list/array types early to prevent pd.isna error on them
    if isinstance(value, (list, tuple, pd.Series, pd.DataFrame)):
        return None
    if pd.isna(value):
        return None
    if isinstance(value, str):
        # Handle common non-numeric strings explicitly
        if value.lower() in ['not searched', 'unknown', 'n/a', '']:
            return None
        try:
            # Attempt to convert float strings then to int (e.g., "50.0")
            return int(float(value))
        except ValueError:
            # If direct int or float conversion fails, it's likely not a number
            return None
    # For actual numbers (int, float)
    try:
        return int(value)
    except (ValueError, TypeError):
        return None

def init_db():
    with app.app_context():
        # Drop all tables and recreate them
        db.drop_all()
        db.create_all()

        # Load data from CSV files
        sources_df = pd.read_csv('data/sources.csv')
        species_df = pd.read_csv('data/species.csv')
        groups_df = pd.read_csv('data/groups.csv')
        behaviors_df = pd.read_csv('data/behaviors.csv')

        # Insert sources
        for _, row in sources_df.iterrows():
            source = Source(
                source_id=row['source_id'],
                title=row['title'],
                year=row['year'],
                authors=row['authors'],
                doi=row['doi'],
                methods=row['methods']
            )
            db.session.add(source)
        db.session.commit()

        # Create a mapping from old species_id (canonical name) to new numeric id
        species_id_map = {}
        for _, row in species_df.iterrows():
            species = Species(
                # id is autoincremented
                canonical_id=row['species_id'], # Old 'species_id' is now 'canonical_id'
                common_name=row['common_name'],
                GBIF=row.get('GBIF'),
                canonicalName=row['canonicalName'],
                Genus=row.get('Genus'),
                Family=row.get('Family'),
                Ordr=row.get('Order'), # Ordr in model, Order in CSV
                Class=row.get('Class'),
                Phylum=row.get('Phylum'),
                primary_social_unit=row.get('primary_social_unit'),
                unit_evidence=row.get('unit_evidence'),
                unit_source=row.get('unit_source'),
                IUCN=row.get('IUCN')
            )
            db.session.add(species)
            db.session.flush() # Flush to get the new autoincremented id
            species_id_map[row['species_id']] = species.id # Map old ID to new numeric ID

        db.session.commit()

        for _, row in groups_df.iterrows():
            # Get the new numeric species_id using the map
            numeric_species_id = species_id_map.get(row['species_id'])
            if numeric_species_id: # Only add group if species mapping exists
                group = Group(
                    group_id=row['group_id'],
                    species_id=numeric_species_id, # Use the new numeric ID
                    canonical_species_id=row['species_id'], # Store the original canonical ID
                    group_name=row['group_name'],
                    group_level=safe_int_convert(row.get('group_level')),
                    group_above=row.get('group_above'),
                    size=safe_int_convert(row.get('size')),
                    size_evidence=row.get('size_evidence'),
                    size_date=safe_int_convert(row.get('size_date')),
                    size_source=row.get('size_source'),
                    location_evidence=row.get('location_evidence'),
                    location_source=row.get('location_source'),
                    lat=row.get('lat'),
                    long=row.get('long')
                )
                db.session.add(group)
        db.session.commit()

        # Insert behaviors with proper error handling
        for _, row in behaviors_df.iterrows():
            try:
                behavior = Behavior(
                    behavior_id=safe_int_convert(row['behavior_id']),
                    group_id=safe_int_convert(row['group_id']),
                    behavior=row.get('behavior'),
                    behavior_description=row.get('behavior_description'),
                    behavior_source=row.get('behavior_source'),
                    start_date=safe_int_convert(row.get('start_date')),
                    end_date=safe_int_convert(row.get('end_date')),
                    vertical=row.get('vertical'),
                    vertical_evidence=row.get('vertical_evidence'),
                    vertical_source=row.get('vertical_source'),
                    horizontal=row.get('horizontal'),
                    horizontal_evidence=row.get('horizontal_evidence'),
                    horizontal_source=row.get('horizontal_source'),
                    oblique=row.get('oblique'),
                    oblique_evidence=row.get('oblique_evidence'),
                    oblique_source=row.get('oblique_source'),
                    domains=row.get('domains'),
                    domains_evidence=row.get('domains_evidence'),
                    domains_source=row.get('domains_source'),
                    anth_effects=row.get('anth_effects'),
                    anth_source=row.get('anth_source')
                )
                db.session.add(behavior)
            except Exception as e:
                print(f"Error loading behavior: {e}")
                continue
        db.session.commit()

        print("Database initialized successfully!")

if __name__ == '__main__':
    init_db() 