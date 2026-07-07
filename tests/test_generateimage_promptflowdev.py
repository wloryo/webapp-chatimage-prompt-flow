"""Unit tests for generateimage-promptflowdev.py (dev/standalone image generation script).

This file is a top-level script (no functions), so we test it by importing
as a module with mocked externals and asserting on the side-effects.
"""

import importlib
import json
from unittest.mock import patch, MagicMock


def _load_dev_module():
    """Return (module, spec) for the hyphen-named dev script."""
    spec = importlib.util.spec_from_file_location(
        "generateimage_promptflowdev",
        "generateimage-promptflowdev.py",
    )
    mod = importlib.util.module_from_spec(spec)
    return mod, spec


class TestGenerateImagePromptFlowDev:
    """Tests for the dev script's top-level logic."""

    @patch("requests.get", return_value=MagicMock(content=b"img"))
    @patch("openai.AzureOpenAI")
    def test_script_generates_image_with_hardcoded_prompt(
        self, mock_openai_cls, mock_requests_get
    ):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        mock_result = MagicMock()
        mock_result.model_dump_json.return_value = json.dumps(
            {"data": [{"url": "https://example.com/cats-dogs.png"}]}
        )
        mock_client.images.generate.return_value = mock_result

        mod, spec = _load_dev_module()
        spec.loader.exec_module(mod)

        call_kwargs = mock_client.images.generate.call_args[1]
        assert call_kwargs["prompt"] == "2 cats with 2 dogs"
        assert call_kwargs["model"] == "dall-e-3"
        assert call_kwargs["n"] == 1

    @patch("requests.get", return_value=MagicMock(content=b"img"))
    @patch("openai.AzureOpenAI")
    def test_script_downloads_generated_image(
        self, mock_openai_cls, mock_requests_get
    ):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        image_url = "https://example.com/downloaded.png"
        mock_result = MagicMock()
        mock_result.model_dump_json.return_value = json.dumps(
            {"data": [{"url": image_url}]}
        )
        mock_client.images.generate.return_value = mock_result

        mod, spec = _load_dev_module()
        spec.loader.exec_module(mod)

        mock_requests_get.assert_called_with(image_url)

    @patch("requests.get", return_value=MagicMock(content=b"img"))
    @patch("openai.AzureOpenAI")
    def test_script_sets_image_url_from_response(
        self, mock_openai_cls, mock_requests_get
    ):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        expected_url = "https://example.com/result.png"
        mock_result = MagicMock()
        mock_result.model_dump_json.return_value = json.dumps(
            {"data": [{"url": expected_url}]}
        )
        mock_client.images.generate.return_value = mock_result

        mod, spec = _load_dev_module()
        spec.loader.exec_module(mod)

        assert mod.image_url == expected_url

    @patch("requests.get", return_value=MagicMock(content=b"binary-data"))
    @patch("openai.AzureOpenAI")
    def test_script_stores_generated_image_content(
        self, mock_openai_cls, mock_requests_get
    ):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        mock_result = MagicMock()
        mock_result.model_dump_json.return_value = json.dumps(
            {"data": [{"url": "https://example.com/x.png"}]}
        )
        mock_client.images.generate.return_value = mock_result

        mod, spec = _load_dev_module()
        spec.loader.exec_module(mod)

        assert mod.generated_image == b"binary-data"

    @patch("requests.get", return_value=MagicMock(content=b"img"))
    @patch("openai.AzureOpenAI")
    def test_script_creates_azure_client_with_expected_params(
        self, mock_openai_cls, mock_requests_get
    ):
        mock_client = MagicMock()
        mock_openai_cls.return_value = mock_client

        mock_result = MagicMock()
        mock_result.model_dump_json.return_value = json.dumps(
            {"data": [{"url": "https://example.com/z.png"}]}
        )
        mock_client.images.generate.return_value = mock_result

        mod, spec = _load_dev_module()
        spec.loader.exec_module(mod)

        mock_openai_cls.assert_called_once_with(
            api_version="2024-02-01",
            api_key="xxxx",
            azure_endpoint="https://yosemite-openai.openai.azure.com",
        )
