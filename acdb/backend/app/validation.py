from typing import Dict, Any, List
from .errors import ValidationError

def validate_species_data(data: Dict[str, Any]) -> None:
    """Validate species data."""
    required_fields = ['species_id', 'common_name', 'canonicalName']
    validate_required_fields(data, required_fields)
    
    # Validate data types
    if not isinstance(data.get('GBIF'), (int, type(None))):
        raise ValidationError("GBIF must be an integer or null")
    
    if not isinstance(data.get('species_id'), str):
        raise ValidationError("species_id must be a string")

def validate_group_data(data: Dict[str, Any]) -> None:
    """Validate group data."""
    required_fields = ['species_id', 'group_name']
    validate_required_fields(data, required_fields)
    
    # Validate data types
    if not isinstance(data.get('size'), (int, type(None))):
        raise ValidationError("size must be an integer or null")
    
    if not isinstance(data.get('lat'), (float, type(None))):
        raise ValidationError("latitude must be a float or null")
    
    if not isinstance(data.get('long'), (float, type(None))):
        raise ValidationError("longitude must be a float or null")

def validate_behavior_data(data: Dict[str, Any]) -> None:
    """Validate behavior data."""
    required_fields = ['group_id', 'behavior']
    validate_required_fields(data, required_fields)
    
    # Validate data types
    if not isinstance(data.get('start_date'), (int, type(None))):
        raise ValidationError("start_date must be an integer or null")
    
    if not isinstance(data.get('end_date'), (int, type(None))):
        raise ValidationError("end_date must be an integer or null")

def validate_source_data(data: Dict[str, Any]) -> None:
    """Validate source data."""
    required_fields = ['source_id', 'title']
    validate_required_fields(data, required_fields)
    
    # Validate data types
    if not isinstance(data.get('year'), (int, type(None))):
        raise ValidationError("year must be an integer or null")

def validate_required_fields(data: Dict[str, Any], required_fields: List[str]) -> None:
    """Validate that all required fields are present in the data."""
    missing_fields = [field for field in required_fields if field not in data]
    if missing_fields:
        raise ValidationError(
            f"Missing required fields: {', '.join(missing_fields)}",
            payload={'missing_fields': missing_fields}
        ) 