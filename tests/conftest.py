import pytest
from app import create_app
from app.db import db
from dotenv import load_dotenv
import os

from app.models.board import Board
from app.models.card import Card

load_dotenv()


@pytest.fixture
def app():
    # Create the Flask application with a test configuration
    test_config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": os.environ.get(
            "SQLALCHEMY_TEST_DATABASE_URI"
        )
    }

    app = create_app(test_config)

    with app.app_context():
        db.create_all()
        yield app

        # Clean up the database after each test
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


# Creates one Board for Card tests
@pytest.fixture
def one_board(app):
    new_board = Board(
        title="Weekend Plans",
        owner="Thais"
    )

    db.session.add(new_board)
    db.session.commit()

    return new_board