from promptflow import tool

from azure_image import download_image, generate_image_url


@tool
def generate_image(myfinalprompt: str):
    print('liang : generate_image POST')

    image_url = generate_image_url(myfinalprompt)
    print('liang image_url : ', image_url)

    download_image(image_url)

    return image_url
