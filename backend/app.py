from flask import Flask, jsonify
from flask_sqlalchemy import SQLAlchemy
import os

# Initialize Flask app
app = Flask(__name__)

# Configure SQLAlchemy
# Construct the absolute path to the database file
# The database is in the data/ directory, which is a sibling to the backend/ directory
# So, from app.py (in backend/), we go one level up (../) and then into data/
current_dir = os.path.dirname(os.path.abspath(__file__))
db_path = os.path.join(current_dir, '..', 'data', 'acdb.sqlite')
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# Initialize SQLAlchemy with the Flask app
db = SQLAlchemy(app)

# Import models after db is initialized to avoid circular imports with models.py needing db
# However, our models.py defines Base, not using db directly for model definitions.
# So, we can import them here.
from backend.models import Base, Source, Species, Group, Behavior # Base might not be needed here directly

# A simple test route
@app.route('/')
def home():
    return jsonify({"message": "Welcome to the Animal Culture Database API!"})

if __name__ == '__main__':
    # Ensure the database file exists. If not, prompt to run database_setup.py.
    if not os.path.exists(db_path):
        print(f"Database not found at {db_path}.")
        print("Please run backend/database_setup.py first to initialize the database.")
    else:
        app.run(debug=True) 