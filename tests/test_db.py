from app.db import get_database_uri


def test_get_database_uri_uses_env_url(monkeypatch):
    monkeypatch.delenv("DB_HOST", raising=False)
    monkeypatch.setenv("SQLALCHEMY_DATABASE_URI", "postgresql+psycopg2://localhost/test")

    assert get_database_uri() == "postgresql+psycopg2://localhost/test"


def test_get_database_uri_builds_url_from_rds_secret(monkeypatch):
    monkeypatch.setenv("DB_USER", "postgres")
    monkeypatch.setenv("DB_PASSWORD", "p@ss/w:rd%1")
    monkeypatch.setenv("DB_HOST", "db.example.com")
    monkeypatch.setenv("DB_NAME", "inspiration_board")

    url = get_database_uri()

    assert url.username == "postgres"
    assert url.password == "p@ss/w:rd%1"
    assert url.host == "db.example.com"
    assert url.port == 5432
    assert url.database == "inspiration_board"
