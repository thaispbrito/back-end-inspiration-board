from app.db import db
from app.models.card import Card


### Tests for Creating a Card on a Board ###

# Successfully create a Card
def test_create_card(client, one_board):
    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
        json={"message": "Go skiing this weekend!"}
    )

    response_body = response.get_json()

    # Assert
    assert response.status_code == 201
    assert response_body["message"] == "Go skiing this weekend!"
    assert response_body["likes_count"] == 0
    assert response_body["image_url"] is None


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


# Card message must be text
def test_create_card_message_must_be_text(client, one_board):
    # Act
    response = client.post(
        f"/boards/{one_board.board_id}/cards",
        json={"message": 123},
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "details": "Message must be text"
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


### Tests for Reading all Cards on a Board ###

def test_get_cards_for_board_no_cards(client, one_board):
    response = client.get(f"/boards/{one_board.board_id}/cards")

    assert response.status_code == 200
    assert response.get_json() == {
        "board_id": one_board.board_id,
        "title": "Weekend Plans",
        "owner": "Maria",
        "cards": [],
    }


def test_get_cards_for_board_with_cards(client, board_with_cards):
    response = client.get(f"/boards/{board_with_cards.board_id}/cards")
    response_body = response.get_json()

    assert response.status_code == 200
    assert response_body["board_id"] == board_with_cards.board_id
    assert [card["message"] for card in response_body["cards"]] == [
        "First card",
        "Second card",
    ]
    assert all(card["image_url"] is None for card in response_body["cards"])


def test_get_cards_for_board_not_found(client):
    response = client.get("/boards/1000/cards")

    assert response.status_code == 404
    assert response.get_json() == {"message": "Board 1000 not found"}


### Tests for Updating a Like Count for a Card ###

def test_like_card_increases_likes_count(client, board_with_cards):
    # Arrange
    card = board_with_cards.cards[0]
    original_likes_count = card.likes_count

    # Act
    response = client.put(
        f"/cards/{card.card_id}/like",
        json={"delta": 1},
    )

    # Assert
    assert response.status_code == 204

    updated_card = db.session.get(Card, card.card_id)
    assert updated_card.likes_count == original_likes_count + 1


def test_unlike_card_decreases_likes_count(client, board_with_cards):
    # Arrange
    card = board_with_cards.cards[0]
    card.likes_count = 1
    db.session.commit()

    # Act
    response = client.put(
        f"/cards/{card.card_id}/like",
        json={"delta": -1},
    )

    # Assert
    assert response.status_code == 204

    updated_card = db.session.get(Card, card.card_id)
    assert updated_card.likes_count == 0


def test_unlike_card_does_not_decrease_likes_below_zero(
    client, board_with_cards
):
    # Arrange
    card = board_with_cards.cards[0]
    assert card.likes_count == 0

    # Act
    response = client.put(
        f"/cards/{card.card_id}/like",
        json={"delta": -1},
    )

    # Assert
    assert response.status_code == 204

    updated_card = db.session.get(Card, card.card_id)
    assert updated_card.likes_count == 0


def test_like_card_must_contain_delta(client, board_with_cards):
    # Arrange
    card = board_with_cards.cards[0]
    original_likes_count = card.likes_count

    # Act
    response = client.put(
        f"/cards/{card.card_id}/like",
        json={},
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Missing 'delta' in request body"
    }

    unchanged_card = db.session.get(Card, card.card_id)
    assert unchanged_card.likes_count == original_likes_count    


def test_like_card_not_found(client):
    # Act
    response = client.put(
        "/cards/1000/like",
        json={"delta": 1},
    )

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {"message": "Card 1000 not found"}


def test_like_card_invalid_id(client):
    # Act
    response = client.put(
        "/cards/not-a-number/like",
        json={"delta": 1},
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Card not-a-number invalid"
    }


def test_like_card_with_string_delta_returns_400(client, board_with_cards):
    # Arrange
    card = board_with_cards.cards[0]

    # Act
    response = client.put(
        f"/cards/{card.card_id}/like",
        json={"delta": "not-an-integer"},
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "'delta' must be an integer"
    }


def test_like_card_with_float_delta_returns_400(client, board_with_cards):
    # Arrange
    card = board_with_cards.cards[0]

    # Act
    response = client.put(
        f"/cards/{card.card_id}/like",
        json={"delta": 1.5},
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "'delta' must be an integer"
    }

    
def test_like_card_with_boolean_delta_returns_400(client, board_with_cards):
    # Arrange
    card = board_with_cards.cards[0]

    # Act
    response = client.put(
        f"/cards/{card.card_id}/like",
        json={"delta": True},
    )

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "'delta' must be an integer"
    }    


### Tests for Deleting a Card ###

def test_delete_card(client, board_with_cards):
    # Arrange
    card = board_with_cards.cards[0]
    card_id = card.card_id

    # Act
    response = client.delete(f"/cards/{card_id}")

    # Assert
    assert response.status_code == 204
    assert db.session.get(Card, card_id) is None


def test_delete_card_not_found(client):
    # Act
    response = client.delete("/cards/1000")

    # Assert
    assert response.status_code == 404
    assert response.get_json() == {"message": "Card 1000 not found"}


def test_delete_card_invalid_id(client):
    # Act
    response = client.delete("/cards/not-a-number")

    # Assert
    assert response.status_code == 400
    assert response.get_json() == {
        "message": "Card not-a-number invalid"
    }