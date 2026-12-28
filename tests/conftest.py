import os
import pytest
from dotenv import load_dotenv
from app import create_app
from app.db import db


load_dotenv()

class FakeS3:
    def __init__(self):
        self.files = {}

    def put_object(self, Bucket, Key, Body, ContentType):
        self.files[Key] = Body

    def delete_object(self, Bucket, Key):
        del self.files[Key]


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

@pytest.fixture
def fake_s3(monkeypatch):
    s3 = FakeS3()
    monkeypatch.setattr("app.utilities.s3_utilities.boto3.client", lambda name: s3)
    monkeypatch.setenv("S3_BUCKET_NAME", "test-bucket")
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-west-2")
    return s3
