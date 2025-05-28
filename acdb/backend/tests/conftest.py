import pytest
import os
import sys

# Add the project root to the Python path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '../../../')))
from acdb.backend.app import app as flask_app, db as sqlalchemy_db

@pytest.fixture(scope='session')
def app():
    """Session-wide test Flask application."""
    # Configure test database
    # It's important to use a separate test database and not the production one
    # Using an in-memory SQLite database for tests is common and fast
    basedir = os.path.abspath(os.path.dirname(os.path.dirname(os.path.dirname(__file__)))) # acdb/
    test_db_path = os.path.join(basedir, "data", "test_unit_acdb.sqlite")
    
    # Ensure the data directory exists
    data_dir = os.path.dirname(test_db_path)
    if not os.path.exists(data_dir):
        os.makedirs(data_dir)

    flask_app.config['TESTING'] = True
    flask_app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{test_db_path}'
    # Suppress track modifications warning
    flask_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    # Establish an application context before running the tests.
    with flask_app.app_context():
        yield flask_app 
    
    # Clean up database file after all tests in the session
    if os.path.exists(test_db_path):
        os.remove(test_db_path)

@pytest.fixture(scope='function')
def db(app):
    """Function-scoped database fixture. Creates tables and cleans up."""
    with app.app_context():
        sqlalchemy_db.create_all()
        yield sqlalchemy_db
        sqlalchemy_db.session.remove()
        sqlalchemy_db.drop_all()

@pytest.fixture(scope='function')
def session(db):
    """Function-scoped database session."""
    return db.session 