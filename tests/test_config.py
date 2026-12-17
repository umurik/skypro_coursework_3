from src.config import DBConfig


def test_from_env_reads_file(tmp_path, monkeypatch):
    for name in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD", "DB_ADMIN_USER", "DB_ADMIN_PASSWORD"):
        monkeypatch.delenv(name, raising=False)
    env_file = tmp_path / ".env"
    env_file.write_text(
        "DB_HOST=db.local\nDB_PORT=5433\nDB_NAME=planes\nDB_USER=app\nDB_PASSWORD=secret\n"
        "DB_ADMIN_USER=root\nDB_ADMIN_PASSWORD=admin\n",
        encoding="utf-8",
    )

    config = DBConfig.from_env(str(env_file))

    assert config.host == "db.local"
    assert config.port == 5433
    assert config.name == "planes"
    assert config.user == "app"
    assert config.admin_user == "root"
    assert config.connect_kwargs()["dbname"] == "planes"
    assert config.admin_connect_kwargs()["dbname"] == "postgres"


def test_from_env_uses_defaults(tmp_path, monkeypatch):
    for name in ("DB_HOST", "DB_PORT", "DB_NAME", "DB_USER", "DB_PASSWORD", "DB_ADMIN_USER", "DB_ADMIN_PASSWORD"):
        monkeypatch.delenv(name, raising=False)

    config = DBConfig.from_env(str(tmp_path / "missing.env"))

    assert config.host == "localhost"
    assert config.port == 5432
    assert config.name == "aeroplanes"
    assert config.admin_user == "postgres"
