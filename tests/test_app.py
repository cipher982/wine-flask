import sqlite3

import pytest
from fastapi.testclient import TestClient


@pytest.fixture
def client(monkeypatch, tmp_path):
    monkeypatch.setenv("MINIO_ENDPOINT", "files.example.test")
    monkeypatch.setenv("MINIO_ACCESS_KEY", "test")
    monkeypatch.setenv("MINIO_SECRET_KEY", "test")
    monkeypatch.setenv("SITE_URL", "https://wine.example.test")

    import app as wine

    db_path = tmp_path / "wine.db"
    conn = sqlite3.connect(db_path)
    conn.execute("CREATE TABLE wine_descriptions (name TEXT, category_2 TEXT, origin TEXT, description TEXT)")
    conn.execute("INSERT INTO wine_descriptions VALUES ('Chateau <b>Test</b>', 'Merlot', 'Nowhere', 'Notes of test')")
    conn.commit()
    conn.close()

    monkeypatch.setattr(wine, "DB_PATH", db_path)
    monkeypatch.setattr(wine, "get_bottle_list", lambda: [(4, "cat_4_1.png")])
    with TestClient(wine.app) as test_client:
        yield test_client


def test_startup_loads_bottles_and_health_passes(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"database": "healthy", "bottles": "healthy"}


@pytest.mark.parametrize("path", ["/", "/wine"])
def test_wine_page_renders_and_escapes(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert "Chateau &lt;b&gt;Test&lt;/b&gt;" in response.text
    assert "cat_4_1.png" in response.text


def test_every_sitemap_page_renders(client):
    import app as wine

    sitemap = client.get("/sitemap.xml")
    assert sitemap.status_code == 200
    for path in wine.SITEMAP_PATHS:
        assert path in sitemap.text
        assert client.get(path).status_code == 200


def test_misc_routes(client):
    assert client.get("/robots.txt").status_code == 200
    assert client.get("/image").status_code == 200
    assert client.head("/").status_code == 200
    assert client.get("/docs").status_code == 404
