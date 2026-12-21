from flask import abort, make_response
from app.db import db


def validate_model(cls, model_id):
    """Return the record, or stop with 400 (bad id) / 404 (not found)."""
    try:
        model_id = int(model_id)
    except ValueError:
        abort(make_response(
            {"message": f"{cls.__name__} {model_id} invalid"}, 400))

    model = db.session.get(cls, model_id)

    if not model:
        abort(make_response(
            {"message": f"{cls.__name__} {model_id} not found"}, 404))

    return model


def create_model(cls, model_data):
    """Build a record from a dict, save it, return it.
    Stops with 400 if from_dict raises (missing or invalid fields)."""
    try:
        new_model = cls.from_dict(model_data)
    except (KeyError, ValueError) as error:
        abort(make_response({"message": f"Invalid request: {error}"}, 400))

    db.session.add(new_model)
    db.session.commit()
    return new_model

def get_models(cls, filters=None, order_by=None):
    """Return a list of dicts for all records of cls.
    filters: dict like {"board_id": 1}
    order_by: column name like "card_id" (defaults to the primary key)"""
    query = db.select(cls)

    if filters:
        for attribute, value in filters.items():
            query = query.where(getattr(cls, attribute) == value)

    if order_by:
        query = query.order_by(getattr(cls, order_by))
    else:
        query = query.order_by(*cls.__table__.primary_key.columns)

    models = db.session.scalars(query)
    return [model.to_dict() for model in models]


def delete_model(cls, model_id):
    """Find the record (400/404 if bad), delete it, return nothing."""
    model = validate_model(cls, model_id)
    db.session.delete(model)
    db.session.commit()