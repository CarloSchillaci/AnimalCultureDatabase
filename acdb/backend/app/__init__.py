from flask import Flask
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Initialize Flask app
app = Flask(__name__)

# Configure SQLAlchemy
basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
db_path = os.path.join(basedir, "data", "acdb.sqlite")

# Ensure the data directory exists
os.makedirs(os.path.dirname(db_path), exist_ok=True)

app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

print(f"Using database at: {db_path}")

# Initialize extensions
db = SQLAlchemy(app)
CORS(app)

# Import models first
from acdb.backend.app.models import Species, Group, Behavior, Source

# Import API and register with app
from acdb.backend.app.api import api
api.init_app(app)

# Import routes after models and API
from acdb.backend.app.routes import species_routes, groups_routes, behaviors_routes, sources_routes

# Register error handlers
from acdb.backend.app.errors import register_error_handlers
register_error_handlers(app)

# Register blueprints
app.register_blueprint(behaviors_routes.bp)
app.register_blueprint(groups_routes.bp)
app.register_blueprint(sources_routes.bp)

if __name__ == '__main__':
    app.run(debug=True) 