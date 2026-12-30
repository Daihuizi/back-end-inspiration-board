from flask import Flask
from flask_cors import CORS
import os
from app.db import db, migrate
from app.models.board import Board
from app.models.card import Card
from app.routes.board_routes import board_bp
from app.routes.card_routes import card_bp
# Import models, blueprints, and anything else needed to set up the app or database


def create_app(config=None):
    app = Flask(__name__)

    app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    app.config['SQLALCHEMY_DATABASE_URI'] = os.environ.get('SQLALCHEMY_DATABASE_URI')
    app.config["MAX_CONTENT_LENGTH"] = 5 * 1024 * 1024 

    if config:
        app.config.update(config)

    # Initialize app with SQLAlchemy db and Migrate
    db.init_app(app)
    migrate.init_app(app, db)
    # Register Blueprints 
    app.register_blueprint(board_bp)
    app.register_blueprint(card_bp)


    @app.errorhandler(413)
    def file_too_large(error):
        return {"message": "image must be 5 MB or smaller"}, 413
    
    CORS(app)
    return app
