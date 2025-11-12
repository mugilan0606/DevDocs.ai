from flask import Flask
from flask_pymongo import PyMongo
from .config import Config

mongo = PyMongo()  # Declare MongoDB globally

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)  # Load configurations

    # Initialize MongoDB
    mongo.init_app(app)

    # Import and register blueprints after initializing Mongo
    from .routes import main
    app.register_blueprint(main)

    return app
