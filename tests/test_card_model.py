from app.models.card import Card
import pytest


def test_card_to_dict():
    #Arrange
    new_card = Card(card_id=1, message="Go backpacking next weekend", 
                    likes_count=0, board_id=2)
    
    #Act
    card_dict = new_card.to_dict()

    #Assert
    assert len(card_dict) == 4
    assert card_dict["card_id"] == 1
    assert card_dict["message"] == "Go backpacking next weekend"
    assert card_dict["likes_count"] == 0
    assert card_dict["board_id"] == 2


def test_card_to_dict_missing_card_id():
    #Arrange
    new_card = Card(message="Go backpacking next weekend", 
                    likes_count=0, board_id=2)
    
    #Act
    card_dict = new_card.to_dict()

    #Assert
    assert len(card_dict) == 4
    assert card_dict["card_id"] is None
    assert card_dict["message"] == "Go backpacking next weekend"
    assert card_dict["likes_count"] == 0
    assert card_dict["board_id"] == 2


def test_card_to_dict_missing_message():
    #Arrange
    new_card = Card(card_id=1,
                    likes_count=0,
                    board_id=2)
    
    #Act
    card_dict = new_card.to_dict()

    #Assert
    assert len(card_dict) == 4
    assert card_dict["card_id"] == 1
    assert card_dict["message"] is None
    assert card_dict["likes_count"] == 0
    assert card_dict["board_id"] == 2


def test_card_from_dict():
    #Arrange
    card_dict =  {
        "message": "Go backpacking next weekend",
        "board_id": 2
    }

    #Act
    card_obj =  Card.from_dict(card_dict)

    #Assert
    assert card_obj.message == "Go backpacking next weekend"
    assert card_obj.likes_count == 0
    assert card_obj.board_id == 2


def test_card_from_dict_no_message():
    #Arrange
    card_dict =  {
        "board_id": 2
    }

    #Act & Assert
    with pytest.raises(KeyError, match='Message is required'):
        Card.from_dict(card_dict)

