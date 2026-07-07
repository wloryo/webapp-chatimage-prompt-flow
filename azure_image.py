"""Shared helpers for the Azure OpenAI image-generation flow.

These utilities centralize logic that was previously duplicated across
``app.py``, ``generateimage-promptflow.py`` and
``generateimage-promptflowdev.py``: building the ``AzureOpenAI`` client,
generating an image with DALL-E 3 and downloading the resulting image.

Configuration is read from environment variables with fallbacks that
preserve the original hard-coded defaults, so behaviour is unchanged when
the variables are not set.
"""

import json
import os

import requests
from openai import AzureOpenAI

DEFAULT_PROMPT = "a close-up of a bear walking through the forest"
DEFAULT_IMAGE_MODEL = "dall-e-3"

API_VERSION = os.getenv("AZURE_OPENAI_API_VERSION", "2024-02-01")
API_KEY = os.getenv("AZURE_OPENAI_API_KEY", "xxxxx")
AZURE_ENDPOINT = os.getenv(
    "AZURE_OPENAI_ENDPOINT", "https://yosemite-openai.openai.azure.com"
)


def create_client():
    """Return an ``AzureOpenAI`` client configured from the environment."""
    return AzureOpenAI(
        api_version=API_VERSION,
        api_key=API_KEY,
        azure_endpoint=AZURE_ENDPOINT,
    )


def generate_image_url(prompt=None, client=None, model=DEFAULT_IMAGE_MODEL):
    """Generate an image for ``prompt`` and return its URL.

    Falls back to ``DEFAULT_PROMPT`` when ``prompt`` is empty. A client is
    created on demand when one is not supplied.
    """
    if not prompt:
        prompt = DEFAULT_PROMPT
    if client is None:
        client = create_client()

    result = client.images.generate(model=model, prompt=prompt, n=1)
    json_response = json.loads(result.model_dump_json())
    return json_response["data"][0]["url"]


def download_image(image_url):
    """Download and return the raw bytes of the image at ``image_url``."""
    return requests.get(image_url).content
