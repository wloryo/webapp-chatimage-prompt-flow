import pytest
from unittest.mock import patch, MagicMock

# Patch AzureOpenAI before importing app so the module-level client
# is created with a mock instead of requiring real credentials.
with patch("openai.AzureOpenAI", return_value=MagicMock()):
    from app import app as flask_app


@pytest.fixture()
def app():
    flask_app.config.update({"TESTING": True})
    yield flask_app


@pytest.fixture()
def client(app):
    return app.test_client()
