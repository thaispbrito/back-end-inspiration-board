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

# Successfully create a Card
def test_create_card(client):
    # Arrange
    board = create_board()

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards",
        json={"message": "Amazing idea!"}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 201
    assert response_body["message"] == "Amazing idea!"

# Card message cannot be empty
def test_create_card_message_cannot_be_empty(client):
    # Arrange
    board = create_board()

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards",
        json={"message": ""}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 400
    assert response_body == {"details": "Message cannot be empty"}

    assert db.session.scalars(db.select(Card)).all() == []


# Card message cannot contain only whitespace
def test_create_card_message_cannot_be_whitespace(client):
    # Arrange
    board = create_board()

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards",
        json={"message": "    "}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 400
    assert response_body == {"details": "Please enter a valid message"}

    assert db.session.scalars(db.select(Card)).all() == []

