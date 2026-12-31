import os
import sqlite3
import tempfile
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

SITE_URL = "https://wine.example.test"
DATA_DIR = Path(tempfile.mkdtemp())
os.environ |= {"DATA_DIR": str(DATA_DIR), "SITE_URL": SITE_URL}

import app as wine  # noqa: E402


@pytest.fixture(scope="session", autouse=True)
def data():
    with sqlite3.connect(DATA_DIR / "wine_data.db") as conn:
        conn.execute("CREATE TABLE wine_descriptions (name TEXT, category_2 TEXT, origin TEXT, description TEXT)")
        conn.execute(
            "INSERT INTO wine_descriptions VALUES ('Chateau <b>Test</b>', 'Merlot', 'Nowhere', 'Notes of test')"
        )
    (DATA_DIR / "bottles").mkdir()
    (DATA_DIR / "bottles" / "cat_4_1.png").write_bytes(b"\x89PNG\r\n\x1a\nfake")


@pytest.fixture
def client():
    with TestClient(wine.app) as test_client:
        yield test_client


def test_startup_loads_bottles_and_health_passes(client):
    assert wine.BOTTLE_LIST == [(4, "cat_4_1.png")]
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"database": "healthy", "bottles": "healthy"}


@pytest.mark.parametrize("path", ["/", "/wine"])
def test_wine_page_renders_and_escapes(client, path):
    response = client.get(path)
    assert response.status_code == 200
    assert "Chateau &lt;b&gt;Test&lt;/b&gt;" in response.text
    assert 'src="/bottles/cat_4_1.png"' in response.text
    assert f'href="{SITE_URL}/"' in response.text


def test_bottle_image_served_with_cache_header(client):
    response = client.get("/bottles/cat_4_1.png")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "public, max-age=31536000, immutable"
    assert response.content == b"\x89PNG\r\n\x1a\nfake"


def test_only_bottles_are_served(client):
    assert client.get("/bottles/nope.png").status_code == 404
    assert client.get("/bottles/%2e%2e/wine_data.db").status_code == 404


@pytest.mark.parametrize("name", ["DB_PATH", "BOTTLES_DIR"])
def test_startup_fails_when_data_is_missing(monkeypatch, tmp_path, name):
    monkeypatch.setattr(wine, name, tmp_path / "missing")
    with pytest.raises(RuntimeError, match="point DATA_DIR at the folder"), TestClient(wine.app):
        pass


def test_every_sitemap_page_renders(client):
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
