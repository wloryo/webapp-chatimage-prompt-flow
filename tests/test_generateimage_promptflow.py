"""Unit tests for generateimage-promptflow.py (generate_image tool function).

Note: The source file contains a likely bug on line 16 where it accesses
``requests.request.data`` (the ``requests.request`` function has no ``.data``
attribute).  The local variable ``prompt`` assigned on that line is never used
— the function relies on the ``myfinalprompt`` parameter instead.  Tests mock
``requests.request`` with a fake ``.data`` attribute so that the line does not
raise an ``AttributeError``.
"""

import importlib
import json
from unittest.mock import patch, MagicMock


def _load_module():
    """Load the hyphen-named module via importlib with mocked externals."""
    spec = importlib.util.spec_from_file_location(
        "generateimage_promptflow",
        "generateimage-promptflow.py",
    )
    mod = importlib.util.module_from_spec(spec)
    return mod, spec


def _make_mock_client(image_url="https://example.com/img.png"):
    """Return a mock AzureOpenAI client whose images.generate returns *image_url*."""
    mock_client = MagicMock()
    mock_result = MagicMock()
    mock_result.model_dump_json.return_value = json.dumps(
        {"data": [{"url": image_url}]}
    )
    mock_client.images.generate.return_value = mock_result
    return mock_client


def _fake_request_attr():
    """Return a mock that satisfies ``requests.request.data.decode(...)``."""
    mock_req = MagicMock()
    mock_req.data.decode.return_value = "mocked prompt"
    return mock_req


class TestGenerateImagePromptFlow:
    """Tests for the generate_image promptflow tool."""

    @patch("requests.get", return_value=MagicMock(content=b"img-bytes"))
    @patch("openai.AzureOpenAI")
    def test_returns_image_url(self, mock_openai_cls, mock_requests_get):
        url = "https://example.com/generated.png"
        mock_openai_cls.return_value = _make_mock_client(url)

        mod, spec = _load_module()
        spec.loader.exec_module(mod)

        with patch("requests.request", _fake_request_attr()):
            result = mod.generate_image("a sunset over the ocean")

        assert result == url

    @patch("requests.get", return_value=MagicMock(content=b"img-bytes"))
    @patch("openai.AzureOpenAI")
    def test_empty_prompt_uses_default(self, mock_openai_cls, mock_requests_get):
        client = _make_mock_client("https://example.com/bear.png")
        mock_openai_cls.return_value = client

        mod, spec = _load_module()
        spec.loader.exec_module(mod)

        with patch("requests.request", _fake_request_attr()):
            result = mod.generate_image("")

        assert result == "https://example.com/bear.png"
        call_kwargs = client.images.generate.call_args[1]
        assert call_kwargs["prompt"] == "a close-up of a bear walking through the forest"

    @patch("requests.get", return_value=MagicMock(content=b"img-bytes"))
    @patch("openai.AzureOpenAI")
    def test_uses_dalle3_with_n_equals_1(self, mock_openai_cls, mock_requests_get):
        client = _make_mock_client()
        mock_openai_cls.return_value = client

        mod, spec = _load_module()
        spec.loader.exec_module(mod)

        with patch("requests.request", _fake_request_attr()):
            mod.generate_image("hello world")

        call_kwargs = client.images.generate.call_args[1]
        assert call_kwargs["model"] == "dall-e-3"
        assert call_kwargs["n"] == 1

    @patch("requests.get", return_value=MagicMock(content=b"image-data"))
    @patch("openai.AzureOpenAI")
    def test_downloads_generated_image(self, mock_openai_cls, mock_requests_get):
        image_url = "https://example.com/download-me.png"
        mock_openai_cls.return_value = _make_mock_client(image_url)

        mod, spec = _load_module()
        spec.loader.exec_module(mod)

        with patch("requests.request", _fake_request_attr()):
            mod.generate_image("test prompt")

        mock_requests_get.assert_called_with(image_url)

    @patch("requests.get", return_value=MagicMock(content=b"img"))
    @patch("openai.AzureOpenAI")
    def test_preserves_provided_prompt(self, mock_openai_cls, mock_requests_get):
        client = _make_mock_client("https://example.com/cat.png")
        mock_openai_cls.return_value = client

        mod, spec = _load_module()
        spec.loader.exec_module(mod)

        with patch("requests.request", _fake_request_attr()):
            mod.generate_image("two cats playing")

        call_kwargs = client.images.generate.call_args[1]
        assert call_kwargs["prompt"] == "two cats playing"
