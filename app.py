from flask import Flask, request, redirect, render_template, jsonify, send_from_directory, url_for
from flask_cors import CORS
import logging
import os
import requests
from PIL import Image
from openai import AzureOpenAI
import json
import urllib.request
import urllib.error

logging.basicConfig(level=logging.INFO)

app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
client = AzureOpenAI(
    api_version="2024-02-01",
    api_key="xxxxxxx",
    azure_endpoint="https://yosemite-openai.openai.azure.com"
)

@app.route('/')
def index():
   print('Request for index page received')
   return render_template('chatboxui.html')

@app.route('/templates/<filename>')
def gotemplate(filename):
    print('Request for templates page received')
    return render_template(filename)


@app.route('/generate_image', methods=['POST'])
def generate_image():
    prompt = request.data.decode('utf-8').strip()
    if not prompt:
        app.logger.warning('generate_image called with an empty prompt')
        return jsonify({"error": "Prompt must not be empty."}), 400

    url = 'https://yosemite-project-1-cgmpy.eastus.inference.ml.azure.com/score'
    # Replace this with the primary/secondary key, AMLToken, or Microsoft Entra ID token for the endpoint
    api_key = os.environ.get('AZURE_ML_ENDPOINT_KEY', 'vtzUydu5yy5M5KCDVNXSarM2qOxWWlYX')

    # The azureml-model-deployment header will force the request to go to a specific deployment.
    # Remove this header to have the request observe the endpoint traffic rules
    headers = {'Content-Type':'text/plain', 'Authorization':('Bearer '+ api_key), 'azureml-model-deployment': 'yosemite-project-1-cgmpy-1' }
    data = {'topic': prompt}
    body = str.encode(json.dumps(data))
    req = urllib.request.Request(url, body, headers)

    try:
        response = urllib.request.urlopen(req, timeout=60)
        result = response.read()
    except urllib.error.HTTPError as error:
        # The headers include the request ID and timestamp, which are useful for debugging the failure.
        details = error.read().decode("utf8", 'ignore')
        app.logger.error(
            "Image endpoint returned status %s: %s\n%s", error.code, error.info(), details
        )
        return jsonify({"error": "Image generation service returned an error."}), 502
    except urllib.error.URLError as error:
        app.logger.error("Could not reach image endpoint: %s", error.reason)
        return jsonify({"error": "Could not reach the image generation service."}), 502

    try:
        urldata = json.loads(result.decode('utf-8'))
    except (ValueError, UnicodeDecodeError) as error:
        app.logger.error("Image endpoint returned an unparsable response: %s", error)
        return jsonify({"error": "Received an invalid response from the image generation service."}), 502

    image_url = urldata.get('imageurl')
    if not image_url:
        app.logger.error("Image endpoint response did not contain an image URL: %s", urldata)
        return jsonify({"error": "The image generation service did not return an image."}), 502

    app.logger.info("Generated image URL: %s", image_url)
    return jsonify({"image_url": image_url})


@app.route('/static/<filename>')
def get_image(filename):
    print('liang  : get_image ', filename)
    return send_from_directory('static', filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')  # Ensure the server is accessible
#    app.run(debug=True, host='0.0.0.0')  # Ensure the server is accessible

