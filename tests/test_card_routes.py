from app.db import db
from app.models.board import Board
from app.models.card import Card

# Temporary helpers
def create_board():
    new_board = Board(
        title="Weekend Plans",
        owner="Thais"
    )

    db.session.add(new_board)
    db.session.commit()

    return new_board

def clean_cards():
    db.session.query(Card).delete()
    db.session.commit()


# Successfully create a Card
def test_create_card(client):
    # Arrange
    clean_cards()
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


# Card must contain a message
def test_create_card_must_contain_message(client):
    # Arrange
    clean_cards()
    board = create_board()

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards",
        json={}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 400
    assert response_body == {
        "details": "Message is required"
    }

    assert db.session.scalars(db.select(Card)).all() == []


# Card message cannot be empty
def test_create_card_message_cannot_be_empty(client):
    # Arrange
    clean_cards()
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
    clean_cards()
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


# Card message cannot exceed 40 characters
def test_create_card_message_cannot_exceed_40_characters(client):
    # Arrange
    clean_cards()
    board = create_board()

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards",
        json={"message": "A" * 41}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 400
    assert response_body == {"details": "Message cannot contain more than 40 characters"}

    assert db.session.scalars(db.select(Card)).all() == []


# Card message can contain exactly 40 characters
def test_create_card_message_can_contain_40_characters(client):
    # Arrange
    clean_cards()
    board = create_board()
    message = "A" * 40

    # Act
    response = client.post(
        f"/boards/{board.board_id}/cards",
        json={"message": message}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 201
    assert response_body["message"] == message