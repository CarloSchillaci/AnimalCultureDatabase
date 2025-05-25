#Flask application

from flask import Flask
from .db import db
#from .routes import species_routes, groups_routes, behaviors_routes, sources_routes

def create_app():
    app = Flask(__name__)
    app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///acdb.sqlite3'
    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

    db.init_app(app)

    with app.app_context():
        db.create_all()

    # Register routes
    #app.register_blueprint(species_routes.bp)
    #app.register_blueprint(groups_routes.bp)
    #app.register_blueprint(behaviors_routes.bp)
    #app.register_blueprint(sources_routes.bp)

    return app
