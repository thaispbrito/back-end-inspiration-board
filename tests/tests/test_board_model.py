from app.models.board import Board


# Tests that to_dict() returns the board ID, title, and owner.
def test_to_dict():
    board = Board(
        board_id=1,
        title="Weekend Plans",
        owner="Maria"
    )

    assert board.to_dict() == {
        "board_id": 1,
        "title": "Weekend Plans",
        "owner": "Maria"
    }


# Tests that from_dict() creates a Board from valid dictionary data.
def test_from_dict():
    board_data = {
        "title": "Weekend Plans",
        "owner": "Maria"
    }

    board = Board.from_dict(board_data)

    assert board.title == "Weekend Plans"
    assert board.owner == "Maria"


# Tests that from_dict() strips leading and trailing whitespace from the title and owner.
def test_from_dict_strips_whitespace():
    board_data = {
        "title": "  Weekend Plans  ",
        "owner": "  Maria  "
    }

    board = Board.from_dict(board_data)

    assert board.title == "Weekend Plans"
    assert board.owner == "Maria"


# Tests that from_dict() raises a ValueError when the title key is missing.
def test_from_dict_missing_title():
    board_data = {
        "owner": "Maria"
    }

    try:
        Board.from_dict(board_data)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Title is required"


# Tests that from_dict() raises a ValueError when the owner key is missing.
def test_from_dict_missing_owner():
    board_data = {
        "title": "Weekend Plans"
    }

    try:
        Board.from_dict(board_data)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Owner is required"


# Tests that from_dict() rejects a title that is empty or contains only whitespace.
def test_from_dict_empty_title():
    board_data = {
        "title": "   ",
        "owner": "Maria"
    }

    try:
        Board.from_dict(board_data)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Title cannot be empty"


# Tests that from_dict() rejects an owner that is empty or contains only whitespace.
def test_from_dict_empty_owner():
    board_data = {
        "title": "Weekend Plans",
        "owner": "   "
    }

    try:
        Board.from_dict(board_data)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Owner cannot be empty"


# Tests that from_dict() rejects a title that is not a string.
def test_from_dict_title_must_be_string():
    board_data = {
        "title": 123,
        "owner": "Maria"
    }

    try:
        Board.from_dict(board_data)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Title cannot be empty"


# Tests that from_dict() rejects an owner that is not a string.
def test_from_dict_owner_must_be_string():
    board_data = {
        "title": "Weekend Plans",
        "owner": 123
    }

    try:
        Board.from_dict(board_data)
        assert False, "Expected ValueError"
    except ValueError as error:
        assert str(error) == "Owner cannot be empty"
