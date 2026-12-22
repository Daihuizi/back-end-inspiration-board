import os
import pytest
from dotenv import load_dotenv
from app import create_app
from app.db import db


load_dotenv()


@pytest.fixture
def app():
    test_db_uri = os.environ["SQLALCHEMY_TEST_DATABASE_URI"]

    assert test_db_uri.endswith("/inspiration_board_test")

    test_app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": test_db_uri
    })

    with test_app.app_context():
        db.create_all()

        yield test_app

        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()