from pathlib import Path

from query_assistant.artifacts.config_utils import build_db_url, load_dotenv_file


def test_load_dotenv_file_keeps_existing_values_by_default(tmp_path, monkeypatch):
    env_file = tmp_path / ".env"
    env_file.write_text("DEMO_KEY=from_file\nQUOTED='hello world'\n", encoding="utf-8")
    monkeypatch.setenv("DEMO_KEY", "existing")

    load_dotenv_file(str(env_file))

    assert Path(env_file).exists()
    assert __import__("os").environ["DEMO_KEY"] == "existing"
    assert __import__("os").environ["QUOTED"] == "hello world"


def test_build_db_url_uses_full_url(monkeypatch):
    monkeypatch.setenv("DB_URL", "mysql+pymysql://user:pass@host:3306/db")

    assert build_db_url() == "mysql+pymysql://user:pass@host:3306/db"


def test_build_db_url_encodes_parts(monkeypatch):
    monkeypatch.delenv("DB_URL", raising=False)
    monkeypatch.setenv("DB_DIALECT", "mysql+pymysql")
    monkeypatch.setenv("DB_HOST", "localhost")
    monkeypatch.setenv("DB_PORT", "3306")
    monkeypatch.setenv("DB_USER", "read only")
    monkeypatch.setenv("DB_PASSWORD", "p@ss word")
    monkeypatch.setenv("DB_NAME", "analytics")

    assert build_db_url() == "mysql+pymysql://read+only:p%40ss+word@localhost:3306/analytics"


def test_build_db_url_returns_none_when_required_parts_missing(monkeypatch):
    monkeypatch.delenv("DB_URL", raising=False)
    monkeypatch.setenv("DB_DIALECT", "mysql+pymysql")
    monkeypatch.delenv("DB_HOST", raising=False)
    monkeypatch.setenv("DB_USER", "user")
    monkeypatch.setenv("DB_NAME", "db")

    assert build_db_url() is None
