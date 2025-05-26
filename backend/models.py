from sqlalchemy import Column, Integer, String, Float, ForeignKey, Text
from sqlalchemy.orm import relationship, declarative_base

Base = declarative_base()

DATABASE_URL = "sqlite:///../data/acdb.sqlite" # Relative to this file's eventual location in app.py context

class Source(Base):
    __tablename__ = "sources"
    source_id = Column(String, primary_key=True)
    title = Column(Text)
    year = Column(Integer)
    authors = Column(Text)
    doi = Column(String)
    methods = Column(Text)

    # Relationships
    species_unit_source = relationship("Species", foreign_keys="[Species.unit_source_id]", back_populates="unit_source_ref")
    group_size_source = relationship("Group", foreign_keys="[Group.size_source_id]", back_populates="size_source_ref")
    group_location_source = relationship("Group", foreign_keys="[Group.location_source_id]", back_populates="location_source_ref")
    behavior_source = relationship("Behavior", foreign_keys="[Behavior.behavior_source_id]", back_populates="behavior_source_ref")
    behavior_vertical_source = relationship("Behavior", foreign_keys="[Behavior.vertical_source_id]", back_populates="vertical_source_ref")
    behavior_horizontal_source = relationship("Behavior", foreign_keys="[Behavior.horizontal_source_id]", back_populates="horizontal_source_ref")
    behavior_oblique_source = relationship("Behavior", foreign_keys="[Behavior.oblique_source_id]", back_populates="oblique_source_ref")
    behavior_domains_source = relationship("Behavior", foreign_keys="[Behavior.domains_source_id]", back_populates="domains_source_ref")
    behavior_anth_source = relationship("Behavior", foreign_keys="[Behavior.anthropic_source_id]", back_populates="anth_source_ref")

class Species(Base):
    __tablename__ = "species"
    species_id = Column(String, primary_key=True)
    common_name = Column(String)
    gbif = Column(Integer, name="GBIF")
    canonical_name = Column(String, name="canonicalName")
    genus = Column(String, name="Genus")
    family = Column(String, name="Family")
    order = Column(String, name="Ordr")
    class_ = Column(String, name="Class")
    phylum = Column(String, name="Phylum")
    primary_social_unit = Column(String)
    unit_evidence = Column(String)
    unit_source_id = Column(String, ForeignKey("sources.source_id"), name="unit_source")
    iucn_status = Column(String, name="IUCN")

    unit_source_ref = relationship("Source", foreign_keys=[unit_source_id], back_populates="species_unit_source")
    groups = relationship("Group", back_populates="species")

class Group(Base):
    __tablename__ = "groups"
    group_id = Column(Integer, primary_key=True)
    species_id = Column(String, ForeignKey("species.species_id"))
    group_name = Column(String)
    group_level = Column(Integer)
    group_above = Column(String)
    size = Column(Integer)
    size_evidence = Column(String)
    size_date = Column(Integer)
    size_source_id = Column(String, ForeignKey("sources.source_id"), name="size_source")
    location_evidence = Column(String)
    location_source_id = Column(String, ForeignKey("sources.source_id"), name="location_source")
    latitude = Column(Float, name="lat")
    longitude = Column(Float, name="long")

    species = relationship("Species", back_populates="groups")
    size_source_ref = relationship("Source", foreign_keys=[size_source_id], back_populates="group_size_source")
    location_source_ref = relationship("Source", foreign_keys=[location_source_id], back_populates="group_location_source")
    behaviors = relationship("Behavior", back_populates="group")

class Behavior(Base):
    __tablename__ = "behaviors"
    behavior_id = Column(Integer, primary_key=True)
    behavior_name = Column(String, name="behavior")
    group_id = Column(Integer, ForeignKey("groups.group_id"))
    behavior_description = Column(Text)
    behavior_source_id = Column(String, ForeignKey("sources.source_id"), name="behavior_source")
    start_date = Column(Integer)
    end_date = Column(Integer)
    vertical_transmission = Column(String, name="vertical")
    vertical_evidence = Column(String)
    vertical_source_id = Column(String, ForeignKey("sources.source_id"), name="vertical_source")
    horizontal_transmission = Column(String, name="horizontal")
    horizontal_evidence = Column(String)
    horizontal_source_id = Column(String, ForeignKey("sources.source_id"), name="horizontal_source")
    oblique_transmission = Column(String, name="oblique")
    oblique_evidence = Column(String)
    oblique_source_id = Column(String, ForeignKey("sources.source_id"), name="oblique_source")
    domains = Column(String)
    domains_evidence = Column(String)
    domains_source_id = Column(String, ForeignKey("sources.source_id"), name="domains_source")
    anthropic_effects = Column(String, name="anth_effects")
    anthropic_source_id = Column(String, ForeignKey("sources.source_id"), name="anth_source")

    group = relationship("Group", back_populates="behaviors")
    behavior_source_ref = relationship("Source", foreign_keys=[behavior_source_id], back_populates="behavior_source")
    vertical_source_ref = relationship("Source", foreign_keys=[vertical_source_id], back_populates="behavior_vertical_source")
    horizontal_source_ref = relationship("Source", foreign_keys=[horizontal_source_id], back_populates="behavior_horizontal_source")
    oblique_source_ref = relationship("Source", foreign_keys=[oblique_source_id], back_populates="behavior_oblique_source")
    domains_source_ref = relationship("Source", foreign_keys=[domains_source_id], back_populates="behavior_domains_source")
    anth_source_ref = relationship("Source", foreign_keys=[anthropic_source_id], back_populates="behavior_anth_source") 