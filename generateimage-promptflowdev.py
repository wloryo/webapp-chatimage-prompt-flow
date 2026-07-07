import os
import requests
from PIL import Image
from openai import AzureOpenAI
import json

client = AzureOpenAI(
    api_version="2024-02-01",
    api_key="xxxx",
    azure_endpoint="https://yosemite-openai.openai.azure.com"
)

myfinalprompt = "2 cats with 2 dogs"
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

try:
    image_url = json_response["data"][0]["url"]
except (KeyError, IndexError, TypeError) as error:
    raise ValueError(f"Unexpected image generation response: {json_response}") from error

print('liang image_url : ', image_url)

image_response = requests.get(image_url)
image_response.raise_for_status()
generated_image = image_response.content

