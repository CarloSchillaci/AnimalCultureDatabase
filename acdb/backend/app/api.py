from flask_restx import Api, Resource, fields
from flask import url_for
from acdb.backend.app.errors import APIError, ValidationError, NotFoundError, DatabaseError, ConflictError

# Initialize API with Swagger documentation
authorizations = {
    'apikey': {
        'type': 'apiKey',
        'in': 'header',
        'name': 'X-API-KEY',
        'description': 'API Key for authentication'
    }
}

api = Api(
    title='Animal Culture Database API',
    version='1.0',
    description='A RESTful API for accessing and managing animal culture data. This API provides endpoints to manage species, behaviors, groups, and sources.',
    doc='/docs',
    authorizations=authorizations,
    prefix='/api'
)

# Register error handlers
@api.errorhandler(APIError)
def handle_api_error(error):
    return error.to_dict(), error.status_code

@api.errorhandler(ValidationError)
def handle_validation_error(error):
    return error.to_dict(), error.status_code

@api.errorhandler(NotFoundError)
def handle_not_found_error(error):
    return error.to_dict(), error.status_code

@api.errorhandler(DatabaseError)
def handle_database_error(error):
    return error.to_dict(), error.status_code

@api.errorhandler(ConflictError)
def handle_conflict_error(error):
    return error.to_dict(), error.status_code

# Define models for Swagger documentation
species_model = api.model('Species', {
    'id': fields.Integer(
        read_only=True,
        description='Numeric identifier for the species',
        example=1
    ),
    'canonical_id': fields.String(
        required=True, 
        description='Canonical identifier for the species (typically genus_species format)',
        example='Pan_troglodytes'
    ),
    'common_name': fields.String(
        required=True, 
        description='Common name(s) for the species',
        example='chimpanzee'
    ),
    'canonicalName': fields.String(
        required=True, 
        description='Scientific name of the species',
        example='Pan troglodytes'
    ),
    'Class': fields.String(
        required=False, 
        description='Taxonomic class',
        example='Mammalia'
    ),
    'Family': fields.String(
        required=False, 
        description='Taxonomic family',
        example='Hominidae'
    ),
    'Genus': fields.String(
        required=False, 
        description='Taxonomic genus',
        example='Pan'
    ),
    'GBIF': fields.Integer(
        required=False, 
        description='Global Biodiversity Information Facility identifier',
        example=5219534
    ),
    'IUCN': fields.String(
        required=False, 
        description='IUCN Red List conservation status',
        example='EN',
        enum=['LC', 'NT', 'VU', 'EN', 'CR', 'EW', 'EX', 'DD', 'NE']
    ),
    'Ordr': fields.String(
        required=False, 
        description='Taxonomic order',
        example='Primates'
    ),
    'Phylum': fields.String(
        required=False, 
        description='Taxonomic phylum',
        example='Chordata'
    ),
    'primary_social_unit': fields.String(
        required=False, 
        description='Primary social organization unit',
        example='group',
        enum=['individual', 'pair', 'family', 'group']
    ),
    'unit_evidence': fields.String(
        required=False, 
        description='Evidence supporting the primary social unit classification',
        example='multimale - multifemale, fission-fusion communities'
    ),
    'unit_source': fields.String(
        required=False, 
        description='Source reference for the social unit information',
        example='GBIF'
    )
})

behavior_model = api.model('Behavior', {
    'behavior_id': fields.Integer(
        required=True,
        description='Unique identifier for the behavior',
        example=1
    ),
    'behavior': fields.String(
        required=True,
        description='Brief description of the behavior',
        example='Tool use - termite fishing'
    ),
    'group_id': fields.Integer(
        required=True,
        description='ID of the group showing this behavior',
        example=1
    ),
    'behavior_description': fields.String(
        required=False,
        description='Detailed description of the behavior',
        example='Using modified twigs to fish for termites in mounds'
    ),
    'behavior_source': fields.String(
        required=False,
        description='Source reference for the behavior observation',
        example='goodall1964'
    ),
    'start_date': fields.Raw(
        required=False,
        description='Year when the behavior was first observed (or "not searched" if unknown)',
        example=1964
    ),
    'end_date': fields.Raw(
        required=False,
        description='Year when the behavior observation ended (or "not searched" if unknown)',
        example=2024
    ),
    'vertical': fields.String(
        required=False,
        description='Vertical transmission information',
        example='mother to offspring'
    ),
    'vertical_evidence': fields.String(
        required=False,
        description='Evidence for vertical transmission',
        example='Direct observation of mothers teaching offspring'
    ),
    'vertical_source': fields.String(
        required=False,
        description='Source for vertical transmission information',
        example='lonsdorf2006'
    ),
    'horizontal': fields.String(
        required=False,
        description='Horizontal transmission information',
        example='between unrelated adults'
    ),
    'horizontal_evidence': fields.String(
        required=False,
        description='Evidence for horizontal transmission',
        example='Spread of behavior through adult population'
    ),
    'horizontal_source': fields.String(
        required=False,
        description='Source for horizontal transmission information',
        example='whiten2005'
    ),
    'oblique': fields.String(
        required=False,
        description='Oblique transmission information',
        example='from older to younger generation'
    ),
    'oblique_evidence': fields.String(
        required=False,
        description='Evidence for oblique transmission',
        example='Learning from non-parent adults'
    ),
    'oblique_source': fields.String(
        required=False,
        description='Source for oblique transmission information',
        example='matsuzawa2020'
    ),
    'domains': fields.String(
        required=False,
        description='Behavioral domains',
        example='foraging,tool-use'
    ),
    'domains_evidence': fields.String(
        required=False,
        description='Evidence for behavioral domains',
        example='Multiple observations across study sites'
    ),
    'domains_source': fields.String(
        required=False,
        description='Source for behavioral domains information',
        example='whiten2001'
    ),
    'anth_effects': fields.String(
        required=False,
        description='Anthropogenic effects on the behavior',
        example='human presence increases frequency'
    ),
    'anth_source': fields.String(
        required=False,
        description='Source for anthropogenic effects information',
        example='hockings2015'
    )
})

source_model = api.model('Source', {
    'source_id': fields.String(
        required=True,
        description='Unique identifier for the source',
        example='whiten2001'
    ),
    'title': fields.String(
        required=True,
        description='Title of the source',
        example='Charting Cultural Variation in Chimpanzees'
    ),
    'authors': fields.String(
        required=True,
        description='Authors of the source',
        example='Whiten, A., Goodall, J., McGrew, W.C.'
    ),
    'year': fields.Integer(
        required=True,
        description='Publication year',
        example=2001
    ),
    'doi': fields.String(
        required=False,
        description='Digital Object Identifier',
        example='10.1234/example.doi'
    )
})

error_model = api.model('Error', {
    'message': fields.String(required=True, description='Error message'),
    'status': fields.Integer(required=True, description='HTTP status code')
})

# Group model
group_model = api.model('Group', {
    'group_id': fields.Integer(
        required=True,
        description='Unique identifier for the group',
        example=1
    ),
    'species_id': fields.Integer(
        required=True,
        description='Numeric Species ID this group belongs to (FK to species.id)',
        example=1
    ),
    'canonical_species_id': fields.String(
        required=True, 
        description='Canonical species identifier (e.g. Pan_troglodytes)',
        example='Pan_troglodytes'
    ),
    'group_name': fields.String(
        required=False,
        description='Name of the group',
        example='Kasekela Community'
    ),
    'group_level': fields.Integer(
        required=False,
        description='Level of the group in a hierarchy',
        example=1
    ),
    'group_above': fields.String(
        required=False,
        description='ID of the parent group in a hierarchy',
        example='Gombe_Main'
    ),
    'size': fields.Integer(
        required=False,
        description='Size of the group (number of individuals)',
        example=50
    ),
    'size_evidence': fields.String(
        required=False,
        description='Evidence for group size',
        example='Direct observation'
    ),
    'size_date': fields.Integer(
        required=False,
        description='Date when group size was recorded (year)',
        example=2020
    ),
    'size_source': fields.String(
        required=False,
        description='Source for group size information',
        example='goodall2020'
    ),
    'location_evidence': fields.String(
        required=False,
        description='Evidence for group location',
        example='GPS tracking'
    ),
    'location_source': fields.String(
        required=False,
        description='Source for group location information',
        example='wilson2021'
    ),
    'lat': fields.Float(
        required=False,
        description='Latitude of the group location',
        example=-4.6669
    ),
    'long': fields.Float(
        required=False,
        description='Longitude of the group location',
        example=29.6299
    )
}) 