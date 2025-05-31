import pandas as pd
from acdb.backend.app import app, db
from acdb.backend.app.models import Species, Group, Behavior, Source

# Database initialization script for ACDB
# Handles data import from CSV files and proper relationship setup

def safe_int_convert(value):
    """Safely convert value to integer, return None if invalid."""
    # Check for list/array types early to prevent pd.isna error on them
    if isinstance(value, (list, tuple, pd.Series, pd.DataFrame)):
        return None
    if pd.isna(value):
        return None
    try:
        return int(float(value))
    except (ValueError, TypeError):
        return None

def safe_float_convert(value):
    """Safely convert value to float, return None if invalid."""
    if pd.isna(value):
        return None
    try:
        return float(value)
    except (ValueError, TypeError):
        return None

def init_db():
    with app.app_context():
        # Reset database
        db.drop_all()
        db.create_all()

        # Load data from CSVs with proper error handling
        try:
            # Load sources first (no dependencies)
            sources_df = pd.read_csv('data/sources.csv')
            for _, row in sources_df.iterrows():
                source = Source(
                    source_id=row['source_id'],
                    title=row.get('title'),
                    year=safe_int_convert(row.get('year')),
                    authors=row.get('authors'),
                    doi=row.get('doi')
                )
                db.session.add(source)
            db.session.flush()  # Ensure sources are available for foreign keys

            # Load species (depends on sources)
            species_df = pd.read_csv('data/species.csv')
            species_id_map = {}  # Track old ID to new ID mapping
            for _, row in species_df.iterrows():
                species = Species(
                    canonical_id=row['canonical_id'],
                    common_name=row.get('common_name'),
                    GBIF=safe_int_convert(row.get('GBIF')),
                    canonicalName=row.get('canonicalName'),
                    Genus=row.get('Genus'),
                    Family=row.get('Family'),
                    Ordr=row.get('Ordr'),
                    Class=row.get('Class'),
                    Phylum=row.get('Phylum'),
                    primary_social_unit=row.get('primary_social_unit'),
                    unit_evidence=row.get('unit_evidence'),
                    unit_source=row.get('unit_source'),
                    IUCN=row.get('IUCN')
                )
                db.session.add(species)
                db.session.flush()  # Get new ID
                species_id_map[row['canonical_id']] = species.id
            db.session.flush()  # Ensure species are available for groups

            # Load groups (depends on species)
            groups_df = pd.read_csv('data/groups.csv')
            for _, row in groups_df.iterrows():
                group = Group(
                    group_id=safe_int_convert(row['group_id']),
                    species_id=species_id_map.get(row['canonical_species_id']),
                    canonical_species_id=row['canonical_species_id'],
                    group_name=row.get('group_name'),
                    group_level=safe_int_convert(row.get('group_level')),
                    group_above=row.get('group_above'),
                    size=safe_int_convert(row.get('size')),
                    size_evidence=row.get('size_evidence'),
                    size_date=safe_int_convert(row.get('size_date')),
                    size_source=row.get('size_source'),
                    location_evidence=row.get('location_evidence'),
                    location_source=row.get('location_source'),
                    lat=safe_float_convert(row.get('lat')),
                    long=safe_float_convert(row.get('long'))
                )
                db.session.add(group)
            db.session.flush()  # Ensure groups are available for behaviors

            # Load behaviors (depends on groups and sources)
            behaviors_df = pd.read_csv('data/behaviors.csv')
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

            # Commit all changes
            db.session.commit()
            print("Database initialized successfully!")

        except Exception as e:
            db.session.rollback()
            print(f"Error initializing database: {e}")
            raise

if __name__ == '__main__':
    init_db() 