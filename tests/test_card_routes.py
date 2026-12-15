from app.db import db
from app.models.board import Board
from app.models.card import Card

# Temporary helper for the tests while waiting for the one_board fixture to be implemented
def create_board():
    new_board = Board(
        title="Weekend Plans",
        owner="Thais"
    )

    db.session.add(new_board)
    db.session.commit()

    return new_board

