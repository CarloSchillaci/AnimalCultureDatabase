from flask import jsonify
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

class APIError(Exception):
    """Base exception for API errors."""
    def __init__(self, message, status_code=400, payload=None):
        super().__init__()
        self.message = message
        self.status_code = status_code
        self.payload = payload

    def to_dict(self):
        rv = dict(self.payload or ())
        rv['message'] = self.message
        rv['status'] = self.status_code
        return rv

class ValidationError(APIError):
    """Raised when input validation fails."""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=400, payload=payload)

class NotFoundError(APIError):
    """Raised when a resource is not found."""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=404, payload=payload)

class DatabaseError(APIError):
    """Raised when a database operation fails."""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=500, payload=payload)

class ConflictError(APIError):
    """Raised when there is a conflict, e.g., duplicate resource."""
    def __init__(self, message, payload=None):
        super().__init__(message, status_code=409, payload=payload)

def register_error_handlers(app):
    """Register error handlers with the Flask app."""
    
    @app.errorhandler(APIError)
    def handle_api_error(error):
        response = jsonify(error.to_dict())
        response.status_code = error.status_code
        return response

    @app.errorhandler(SQLAlchemyError)
    def handle_db_error(error):
        if isinstance(error, IntegrityError):
            response = jsonify({
                'message': 'Database integrity error. This might be due to duplicate data or invalid relationships.',
                'status': 400
            })
            response.status_code = 400
        else:
            response = jsonify({
                'message': 'An unexpected database error occurred.',
                'status': 500
            })
            response.status_code = 500
        return response

    @app.errorhandler(404)
    def not_found_error(error):
        response = jsonify({
            'message': 'Resource not found.',
            'status': 404
        })
        response.status_code = 404
        return response

    @app.errorhandler(400)
    def bad_request_error(error):
        response = jsonify({
            'message': 'Bad request. Please check your input data.',
            'status': 400
        })
        response.status_code = 400
        return response

    @app.errorhandler(500)
    def internal_error(error):
        response = jsonify({
            'message': 'An internal server error occurred.',
            'status': 500
        })
        response.status_code = 500
        return response 