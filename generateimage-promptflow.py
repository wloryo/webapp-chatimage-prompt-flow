import os
import requests
from PIL import Image
from openai import AzureOpenAI
import json
from promptflow import tool

client = AzureOpenAI(
    api_version="2024-02-01",
    api_key="f8ab62a88be842d3ac2a60ebea21fd8d",
    azure_endpoint="https://yosemite-openai.openai.azure.com"
)

@tool
def generate_image(myfinalprompt : str):
    prompt = requests.request.data.decode('utf-8')  # Expecting the data as plain text
    print('liang : generate_image POST')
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

    print('liang image_url : ', image_url)

    generated_image = requests.get(image_url).content

    return image_url

