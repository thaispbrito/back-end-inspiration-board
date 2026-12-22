import pytest

from app.models.card import Card


def test_card_to_dict():
    # Arrange
    new_card = Card(card_id=1, message="Go backpacking next weekend", 
                    likes_count=0, board_id=2,
                    image_url="https://example.com/image.jpg")
    
    # Act
    card_dict = new_card.to_dict()

    # Assert
    assert len(card_dict) == 5
    assert card_dict["card_id"] == 1
    assert card_dict["message"] == "Go backpacking next weekend"
    assert card_dict["likes_count"] == 0
    assert card_dict["board_id"] == 2
    assert card_dict["image_url"] == "https://example.com/image.jpg"


def test_card_to_dict_missing_card_id():
    # Arrange
    new_card = Card(message="Go backpacking next weekend", 
                    likes_count=0, board_id=2)
    
    # Act
    card_dict = new_card.to_dict()

    # Assert
    assert len(card_dict) == 5
    assert card_dict["card_id"] is None
    assert card_dict["message"] == "Go backpacking next weekend"
    assert card_dict["likes_count"] == 0
    assert card_dict["board_id"] == 2
    assert card_dict["image_url"] is None


def test_card_to_dict_missing_message():
    # Arrange
    new_card = Card(card_id=1,
                    likes_count=0,
                    board_id=2)
    
    # Act
    card_dict = new_card.to_dict()

    # Assert
    assert len(card_dict) == 5
    assert card_dict["card_id"] == 1
    assert card_dict["message"] is None
    assert card_dict["likes_count"] == 0
    assert card_dict["board_id"] == 2
    assert card_dict["image_url"] is None


def test_card_from_dict():
    # Arrange
    card_dict =  {
        "message": "Go backpacking next weekend",
        "board_id": 2
    }

    # Act
    card_obj = Card.from_dict(card_dict)

    # Assert
    assert card_obj.message == "Go backpacking next weekend"
    assert card_obj.likes_count == 0
    assert card_obj.board_id == 2
    assert card_obj.image_url is None


def test_card_from_dict_with_image_url():
    # Arrange
    image_url = "https://example.com/image.jpg"
    card_dict = {
        "message": "Go backpacking next weekend",
        "board_id": 2,
        "image_url": image_url,
    }

    # Act
    card_obj = Card.from_dict(card_dict)

    # Assert
    assert card_obj.image_url == image_url


def test_card_from_dict_strips_image_url_whitespace():
    # Arrange
    card_dict = {
        "message": "Go backpacking next weekend",
        "board_id": 2,
        "image_url": "  https://example.com/image.jpg  ",
    }

    # Act
    card_obj = Card.from_dict(card_dict)

    # Assert
    assert card_obj.image_url == "https://example.com/image.jpg"


def test_card_from_dict_rejects_non_string_image_url():
    # Arrange
    card_dict = {
        "message": "Go backpacking next weekend",
        "board_id": 2,
        "image_url": 123,
    }

    # Act & Assert
    with pytest.raises(ValueError, match="Image URL must be a non-empty string"):
        Card.from_dict(card_dict)


def test_card_from_dict_rejects_blank_image_url():
    # Arrange
    card_dict = {
        "message": "Go backpacking next weekend",
        "board_id": 2,
        "image_url": "   ",
    }

    # Act & Assert
    with pytest.raises(ValueError, match="Image URL must be a non-empty string"):
        Card.from_dict(card_dict)


def test_card_from_dict_no_message():
    # Arrange
    card_dict =  {
        "board_id": 2
    }

    # Act & Assert
    with pytest.raises(KeyError, match='Message is required'):
        Card.from_dict(card_dict)

