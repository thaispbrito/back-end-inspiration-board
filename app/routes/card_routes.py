from flask import Blueprint, Response, request

from app import db

from ..models.card import Card
from .route_utilities import validate_model, create_model


bp = Blueprint("cards_bp", __name__, url_prefix="/cards")


def get_card_by_id(card_id):
    """Retrieve a card by ID. Returns 400 if the ID isn't a number, 404 if the card doesn't exist."""
    return validate_model(Card, card_id)


@bp.put("/<card_id>/like")
def update_card_likes_count(card_id):
    """Update a card's like count using the request body's delta. The card ID comes from the URL, not the request body."""
    card = get_card_by_id(card_id)
    data = request.get_json()

    delta = data.get("delta")
    if delta is None:
        return {"message": "Missing 'delta' in request body"}, 400

    new_likes_count = max(card.likes_count + delta, 0)
    card.likes_count = new_likes_count
    db.session.commit()

    return Response(status=204, mimetype="application/json")


@bp.delete("/<card_id>")
def delete_card(card_id):
    """Delete a card by ID. The card ID comes from the URL, not the request body."""
    card = get_card_by_id(card_id)
    db.session.delete(card)
    db.session.commit()

    return Response(status=204, mimetype="application/json")