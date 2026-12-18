from app.db import db
from app.models.card import Card


### Tests for Creating a Card on a Board ###

# Successfully create a Card
def test_create_card(client, one_board):
    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
        json={"message": "Amazing idea!"}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 201
    assert response_body["message"] == "Amazing idea!"
    assert response_body["likes_count"] == 0


# Card must contain a message
def test_create_card_must_contain_message(client, one_board):
    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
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
def test_create_card_message_cannot_be_empty(client, one_board):
    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
        json={"message": ""}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 400
    assert response_body == {
        "details": "Message cannot be empty"
    }

    assert db.session.scalars(db.select(Card)).all() == []


# Card message cannot contain only whitespace
def test_create_card_message_cannot_be_whitespace(client, one_board):
    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
        json={"message": "    "}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 400
    assert response_body == {
        "details": "Please enter a valid message"
    }

    assert db.session.scalars(db.select(Card)).all() == []


# Card message cannot exceed 40 characters
def test_create_card_message_cannot_exceed_40_characters(client, one_board):
    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
        json={"message": "A" * 41}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 400
    assert response_body == {
        "details": "Message cannot contain more than 40 characters"
    }

    assert db.session.scalars(db.select(Card)).all() == []


# Card message can contain exactly 40 characters
def test_create_card_message_can_contain_40_characters(client, one_board):
    # Arrange
    message = "A" * 40

    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
        json={"message": message}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 201
    assert response_body["message"] == message