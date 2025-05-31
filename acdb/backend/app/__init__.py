from flask import Flask, render_template
from flask_sqlalchemy import SQLAlchemy
from flask_cors import CORS
import logging
import os

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Get the absolute path to the project root
project_root = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))

# Initialize Flask app with absolute paths
app = Flask(__name__)

# Set template and static folders
app.template_folder = os.path.join(project_root, 'acdb', 'frontend', 'templates')
app.static_folder = os.path.join(project_root, 'acdb', 'frontend', 'static')

# Print template folder for debugging
print(f"Template folder: {app.template_folder}")
print(f"Static folder: {app.static_folder}")

# Configure SQLAlchemy
db_path = os.path.join(project_root, "data", "acdb.sqlite")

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
from acdb.backend.app.custom_swagger_ui import custom_ui_for_api

# Enable SQLite foreign key constraints
with app.app_context():
    def _fk_pragma_on_connect(dbapi_con, con_record):
        dbapi_con.execute('pragma foreign_keys=ON')

    from sqlalchemy import event
    event.listen(db.engine, 'connect', _fk_pragma_on_connect)

# Register the custom Swagger UI view
@api.documentation
def custom_docs_view():
    return custom_ui_for_api(api)

api.init_app(app)

# Import routes after models and API
from acdb.backend.app.routes import species_routes, groups_routes, behaviors_routes, sources_routes, main_routes

# Register error handlers
from acdb.backend.app.errors import register_error_handlers
register_error_handlers(app)

# Register blueprints
app.register_blueprint(main_routes.bp)
app.register_blueprint(behaviors_routes.bp)
app.register_blueprint(groups_routes.bp)
app.register_blueprint(sources_routes.bp)
app.register_blueprint(species_routes.bp)

if __name__ == '__main__':
    app.run(debug=True) 