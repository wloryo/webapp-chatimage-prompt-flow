import os
import requests
from PIL import Image
from openai import AzureOpenAI
import json
import logging
from promptflow import tool

logger = logging.getLogger(__name__)

client = AzureOpenAI(
    api_version="2024-02-01",
    api_key="xxxxx",
    azure_endpoint="https://yosemite-openai.openai.azure.com"
)

@tool
def generate_image(myfinalprompt : str):
    if not myfinalprompt:
        myfinalprompt = 'a close-up of a bear walking through the forest'

    result = client.images.generate(
        model="dall-e-3",
        prompt=myfinalprompt,
        n=1
    )

    json_response = json.loads(result.model_dump_json())

    try:
        image_url = json_response["data"][0]["url"]
    except (KeyError, IndexError, TypeError) as error:
        logger.error("Unexpected image generation response: %s", json_response)
        raise ValueError("Image generation response did not contain an image URL.") from error

    logger.info("Generated image URL: %s", image_url)
    return image_url

