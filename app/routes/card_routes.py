from flask import Blueprint, Response, request

from app import db

from ..models.card import Card
from .route_utilities import validate_model, validate_int_field


bp = Blueprint("cards_bp", __name__, url_prefix="/cards")


# Retrieve a card by ID, returning 400 for an invalid ID or 404 if not found.
def get_card_by_id(card_id):
    return validate_model(Card, card_id)


# Update a card's like count using the request body's delta.
@bp.put("/<card_id>/like")
def update_card_likes_count(card_id):
    card = get_card_by_id(card_id)
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return {"message": "Request body must be a JSON object"}, 400

    delta = validate_int_field(data, "delta")
    new_likes_count = max(card.likes_count + delta, 0)
    card.likes_count = new_likes_count
    db.session.commit()

    return Response(status=204, mimetype="application/json")


# Delete a card by ID.
@bp.delete("/<card_id>")
def delete_card(card_id):
    card = get_card_by_id(card_id)
    db.session.delete(card)
    db.session.commit()

    return Response(status=204, mimetype="application/json")