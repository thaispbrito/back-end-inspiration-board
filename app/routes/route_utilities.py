from flask import abort, make_response
from ..db import db

def validate_model(cls, id):
    try:
        id = int(id)
    except (ValueError, TypeError):
        abort(make_response({"message": f"{cls.__name__} {id} invalid"}, 400))

    primary_key = f"{cls.__name__.lower()}_id"

    query = db.select(cls).where(getattr(cls, primary_key) == id)
    model = db.session.scalar(query)

    if not model:
        abort(make_response({"message": f"{cls.__name__} {id} not found"}, 404))

    return model


def create_model(cls, model_data):
    try:
        new_model = cls.from_dict(model_data)
    except (KeyError, ValueError) as e:
        # str() of a KeyError adds quotes: "'Message is required'"
        # e.args[0] is the original message without them
        message = e.args[0] if e.args else "Invalid data"
        abort(make_response({"details": message}, 400))

    db.session.add(new_model)
    db.session.commit()

    return new_model.to_dict(), 201


def get_models(cls):
    primary_key = f"{cls.__name__.lower()}_id"

    query = db.select(cls).order_by(getattr(cls, primary_key))
    models = db.session.scalars(query)
    models_response = [model.to_dict() for model in models]

    return models_response


def validate_int_field(data, field):
    value = data.get(field)

    if value is None:
        abort(make_response({"message": f"Missing '{field}' in request body"}, 400))
    if not isinstance(value, int) or isinstance(value, bool):
        abort(make_response({"message": f"'{field}' must be an integer"}, 400))

    return value
