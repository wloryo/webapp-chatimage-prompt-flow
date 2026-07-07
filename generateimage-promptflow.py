import os
import requests
from openai import AzureOpenAI
import json
from promptflow import tool

client = AzureOpenAI(
    api_version="2024-02-01",
    api_key=os.environ.get("AZURE_OPENAI_API_KEY", ""),
    azure_endpoint=os.environ.get("AZURE_OPENAI_ENDPOINT", "")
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

    # print('liang json_response : ', json_response)

    image_url = json_response["data"][0]["url"]

    return image_url

