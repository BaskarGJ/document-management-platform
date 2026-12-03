
import pytest
import app as app_module
import io

app = app_module.app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.json == {"status": "healthy"}


def test_home_page(client, monkeypatch):
    monkeypatch.setattr(
        app_module.s3,
        "list_objects_v2",
        lambda **kwargs: {"Contents": []}
    )

    response = client.get("/")

    assert response.status_code == 200


def test_missing_file_upload(client):
    response = client.post("/upload", data={})

    assert response.status_code == 400


def test_invalid_file_upload(client):
    response = client.post(
        "/upload",
        data={
            "document": (
                io.BytesIO(b"This is a test file"),
                "test.txt",
                "text/plain"
            )
        },
        content_type="multipart/form-data"
    )

    assert response.status_code == 400
