import pandas as pd
from acdb.backend.app import app, db
from acdb.backend.app.models import Species, Group, Behavior, Source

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

        # Insert species
        for _, row in species_df.iterrows():
            species = Species(
                species_id=row['species_id'],
                common_name=row['common_name'],
                GBIF=row['GBIF'],
                canonicalName=row['canonicalName'],
                Genus=row['Genus'],
                Family=row['Family'],
                Ordr=row['Ordr'],
                Class=row['Class'],
                Phylum=row['Phylum'],
                primary_social_unit=row['primary_social_unit'],
                unit_evidence=row['unit_evidence'],
                unit_source=row['unit_source'],
                IUCN=row['IUCN']
            )
            db.session.add(species)

        # Insert groups
        for _, row in groups_df.iterrows():
            group = Group(
                group_id=row['group_id'],
                species_id=row['species_id'],
                group_name=row['group_name'],
                group_level=row['group_level'],
                group_above=row['group_above'],
                size=row['size'],
                size_evidence=row['size_evidence'],
                size_date=row['size_date'],
                size_source=row['size_source'],
                location_evidence=row['location_evidence'],
                location_source=row['location_source'],
                lat=row['lat'],
                long=row['long']
            )
            db.session.add(group)

        # Insert behaviors
        for _, row in behaviors_df.iterrows():
            behavior = Behavior(
                behavior_id=row['behavior_id'],
                behavior=row['behavior'],
                group_id=row['group_id'],
                behavior_description=row['behavior_description'],
                behavior_source=row['behavior_source'],
                start_date=row['start_date'],
                end_date=row['end_date'],
                vertical=row['vertical'],
                vertical_evidence=row['vertical_evidence'],
                vertical_source=row['vertical_source'],
                horizontal=row['horizontal'],
                horizontal_evidence=row['horizontal_evidence'],
                horizontal_source=row['horizontal_source'],
                oblique=row['oblique'],
                oblique_evidence=row['oblique_evidence'],
                oblique_source=row['oblique_source'],
                domains=row['domains'],
                domains_evidence=row['domains_evidence'],
                domains_source=row['domains_source'],
                anth_effects=row['anth_effects'],
                anth_source=row['anth_source']
            )
            db.session.add(behavior)

        # Commit all changes
        db.session.commit()

if __name__ == '__main__':
    init_db()
    print("Database initialized successfully!") 