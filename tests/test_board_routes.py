from app.db import db
from app.models.board import Board
from app.models.card import Card


# Tests that a board can be created and returns its saved information.
def test_create_board(client):
    response = client.post(
        "/boards",
        json={
            "title": "Weekend Plans",
            "owner": "Maria"
        }
    )

    assert response.status_code == 201
    assert response.json["title"] == "Weekend Plans"
    assert response.json["owner"] == "Maria"
    assert response.json["board_id"] is not None


# Tests that creating a board without a title returns a validation error.
def test_create_board_missing_title(client):
    response = client.post(
        "/boards",
        json={
            "owner": "Maria"
        }
    )

    assert response.status_code == 400
    assert response.json["details"] == "Title is required"


# Tests that creating a board without an owner returns a validation error.
def test_create_board_missing_owner(client):
    response = client.post(
        "/boards",
        json={
            "title": "Weekend Plans"
        }
    )

    assert response.status_code == 400
    assert response.json["details"] == "Owner is required"


# Tests that creating a board with a whitespace-only title returns a validation error.
def test_create_board_empty_title(client):
    response = client.post(
        "/boards",
        json={
            "title": "   ",
            "owner": "Maria"
        }
    )

    assert response.status_code == 400
    assert response.json["details"] == "Title cannot be empty"


# Tests that creating a board with a whitespace-only owner returns a validation error.
def test_create_board_empty_owner(client):
    response = client.post(
        "/boards",
        json={
            "title": "Weekend Plans",
            "owner": "   "
        }
    )

    assert response.status_code == 400
    assert response.json["details"] == "Owner cannot be empty"


# Tests that GET /boards returns all boards saved in the database.
def test_get_all_boards(client, app):
    with app.app_context():
        board_one = Board(
            title="Weekend Plans",
            owner="Maria"
        )
        board_two = Board(
            title="Travel Ideas",
            owner="Alex"
        )

        db.session.add_all([board_one, board_two])
        db.session.commit()

    response = client.get("/boards")

    assert response.status_code == 200
    assert len(response.json) == 2
    assert response.json[0]["title"] == "Weekend Plans"
    assert response.json[1]["title"] == "Travel Ideas"


# Tests that GET /boards returns an empty list when no boards exist.
def test_get_all_boards_empty(client):
    response = client.get("/boards")

    assert response.status_code == 200
    assert response.json == []


# Tests that GET /boards/<board_id> returns the requested board.
def test_get_board_by_id(client, one_board):
    response = client.get(f"/boards/{one_board.board_id}")

    assert response.status_code == 200
    assert response.json["board_id"] == one_board.board_id
    assert response.json["title"] == "Weekend Plans"
    assert response.json["owner"] == "Maria"


# Tests that requesting a board with a non-integer ID returns a validation error.
def test_get_board_invalid_id(client):
    response = client.get("/boards/invalid")

    assert response.status_code == 400
    assert response.json["message"] == "Board invalid invalid"


# Tests that requesting a board ID that does not exist returns a not-found response.
def test_get_board_not_found(client):
    response = client.get("/boards/999")

    assert response.status_code == 404
    assert response.json["message"] == "Board 999 not found"

# Tests that updating a board with an empty JSON object leaves it unchanged.
def test_update_board_empty_object(client, one_board):
    response = client.put(
        f"/boards/{one_board.board_id}",
        json={}
    )

    assert response.status_code == 204

    get_response = client.get(f"/boards/{one_board.board_id}")

    assert get_response.json["title"] == "Weekend Plans"
    assert get_response.json["owner"] == "Maria"


# Tests that deleting a board also deletes its associated cards.
def test_delete_board_deletes_cards(client, app, one_board):
    with app.app_context():
        card = Card(
            message="Visit the beach",
            board_id=one_board.board_id
        )
        db.session.add(card)
        db.session.commit()

        card_id = card.card_id

    response = client.delete(f"/boards/{one_board.board_id}")

    assert response.status_code == 204

    with app.app_context():
        assert db.session.get(Board, one_board.board_id) is None
        assert db.session.get(Card, card_id) is None
