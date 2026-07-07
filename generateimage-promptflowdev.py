from azure_image import download_image, generate_image_url

myfinalprompt = "2 cats with 2 dogs"
print('liang : generate_image POST')

image_url = generate_image_url(myfinalprompt)
print('liang image_url : ', image_url)

download_image(image_url)
