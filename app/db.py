from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from sqlalchemy import URL
import os

db = SQLAlchemy()
migrate = Migrate()


def get_database_uri():
    """On AWS, build the database URL from the DB_ settings.
    The user and password come from the RDS secret.
    Without DB_HOST, use the full URL from .env."""
    if not os.environ.get("DB_HOST"):
        return os.environ.get("SQLALCHEMY_DATABASE_URI")

    return URL.create(
        "postgresql+psycopg2",
        username=os.environ["DB_USER"],
        password=os.environ["DB_PASSWORD"],
        host=os.environ["DB_HOST"],
        port=5432,
        database=os.environ["DB_NAME"],
    )
