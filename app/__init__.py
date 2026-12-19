import os

from flask import Flask
from flask_cors import CORS

from .db import db, migrate
from .models import board, card
from .routes.board_routes import bp as boards_bp
from .routes.card_routes import bp as cards_bp


def create_app(config=None):
    app = Flask(__name__)

    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
    app.config["SQLALCHEMY_DATABASE_URI"] = os.environ.get(
        "SQLALCHEMY_DATABASE_URI",
        "postgresql://postgres:postgres@localhost:5433/inspiration_board_dev",
    )

    if config:
        app.config.update(config)

    # Initialize database and migrations
    db.init_app(app)
    migrate.init_app(app, db)

    # Register Blueprints
    app.register_blueprint(boards_bp)
    app.register_blueprint(cards_bp)

    CORS(app)

    return app

