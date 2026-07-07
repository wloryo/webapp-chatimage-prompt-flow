"""Unit tests for app.py Flask routes."""

import json
from unittest.mock import patch, MagicMock

import pytest


class TestIndexRoute:
    """Tests for the GET / route."""

    def test_index_returns_200(self, client):
        response = client.get("/")
        assert response.status_code == 200

    def test_index_renders_chatboxui(self, client):
        response = client.get("/")
        assert b"Chatbox with Image Generation" in response.data

    def test_index_contains_send_button(self, client):
        response = client.get("/")
        assert b"send-btn" in response.data


class TestGotemplateRoute:
    """Tests for the GET /templates/<filename> route."""

    def test_gotemplate_renders_a_html(self, client):
        response = client.get("/templates/a.html")
        assert response.status_code == 200
        assert b"aaaaaaaaaaaaaaaaaa" in response.data

    def test_gotemplate_renders_chatboxui(self, client):
        response = client.get("/templates/chatboxui.html")
        assert response.status_code == 200
        assert b"Chatbox with Image Generation" in response.data

    def test_gotemplate_missing_template_raises(self, client):
        import jinja2

        with pytest.raises(jinja2.exceptions.TemplateNotFound):
            client.get("/templates/nonexistent.html")


class TestGenerateImageRoute:
    """Tests for the POST /generate_image route."""

    @patch("app.urllib.request.urlopen")
    def test_generate_image_success(self, mock_urlopen, client):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"imageurl": "https://example.com/image.png"}
        ).encode("utf-8")
        mock_urlopen.return_value = mock_response

        response = client.post(
            "/generate_image",
            data="a cat on a sofa",
            content_type="text/plain",
        )

        assert response.status_code == 200
        data = response.get_json()
        assert data["image_url"] == "https://example.com/image.png"

    @patch("app.urllib.request.urlopen")
    def test_generate_image_sends_prompt_in_body(self, mock_urlopen, client):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"imageurl": "https://example.com/img.png"}
        ).encode("utf-8")
        mock_urlopen.return_value = mock_response

        client.post(
            "/generate_image",
            data="blue sky with clouds",
            content_type="text/plain",
        )

        call_args = mock_urlopen.call_args[0][0]
        body = json.loads(call_args.data.decode("utf-8"))
        assert body["topic"] == "blue sky with clouds"

    @patch("app.urllib.request.urlopen")
    def test_generate_image_sets_correct_headers(self, mock_urlopen, client):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"imageurl": "https://example.com/img.png"}
        ).encode("utf-8")
        mock_urlopen.return_value = mock_response

        client.post(
            "/generate_image",
            data="test prompt",
            content_type="text/plain",
        )

        call_args = mock_urlopen.call_args[0][0]
        assert "Bearer " in call_args.get_header("Authorization")
        assert call_args.get_header("Content-type") == "text/plain"

    @patch("app.urllib.request.urlopen")
    def test_generate_image_http_error(self, mock_urlopen, client):
        import urllib.error

        mock_urlopen.side_effect = urllib.error.HTTPError(
            url="https://example.com",
            code=500,
            msg="Internal Server Error",
            hdrs=MagicMock(),
            fp=MagicMock(read=MagicMock(return_value=b"server error")),
        )

        response = client.post(
            "/generate_image",
            data="bad prompt",
            content_type="text/plain",
        )

        assert response.status_code == 200
        assert b"mission failed" in response.data

    @patch("app.urllib.request.urlopen")
    def test_generate_image_empty_prompt(self, mock_urlopen, client):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"imageurl": "https://example.com/empty.png"}
        ).encode("utf-8")
        mock_urlopen.return_value = mock_response

        response = client.post(
            "/generate_image",
            data="",
            content_type="text/plain",
        )

        assert response.status_code == 200
        call_args = mock_urlopen.call_args[0][0]
        body = json.loads(call_args.data.decode("utf-8"))
        assert body["topic"] == ""

    @patch("app.urllib.request.urlopen")
    def test_generate_image_returns_json_content_type(self, mock_urlopen, client):
        mock_response = MagicMock()
        mock_response.read.return_value = json.dumps(
            {"imageurl": "https://example.com/image.png"}
        ).encode("utf-8")
        mock_urlopen.return_value = mock_response

        response = client.post(
            "/generate_image",
            data="test",
            content_type="text/plain",
        )

        assert response.content_type == "application/json"


class TestGetImageRoute:
    """Tests for the GET /static/<filename> route."""

    def test_get_image_existing_file(self, client):
        response = client.get("/static/teamicon.jpg")
        assert response.status_code == 200

    def test_get_image_nonexistent_file(self, client):
        response = client.get("/static/nonexistent.png")
        assert response.status_code == 404

    def test_get_image_content_type_jpg(self, client):
        response = client.get("/static/teamicon.jpg")
        assert "image/jpeg" in response.content_type

    def test_get_image_content_type_png(self, client):
        response = client.get("/static/topimage.png")
        assert "image/png" in response.content_type
