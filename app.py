from flask import Flask, request, redirect, render_template, jsonify, send_from_directory, url_for
from flask_cors import CORS
import os
import requests
from PIL import Image
from openai import AzureOpenAI
import json
import urllib.request


app = Flask(__name__)
CORS(app)  # Enable CORS for all routes
client = AzureOpenAI(
    api_version="2024-02-01",
    api_key="f8ab62a88be842d3ac2a60ebea21fd8d",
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
    prompt = request.data.decode('utf-8')
    url = 'https://liang-public-project1-tonfh.eastus.inference.ml.azure.com/score'
    # Replace this with the primary/secondary key, AMLToken, or Microsoft Entra ID token for the endpoint
    api_key = 'Z2zDIu5oshUjshgRvyhxCPtxLAwvXBJK'

    # The azureml-model-deployment header will force the request to go to a specific deployment.
    # Remove this header to have the request observe the endpoint traffic rules
    headers = {'Content-Type':'text/plain', 'Authorization':('Bearer '+ api_key), 'azureml-model-deployment': 'liang-public-project1-imageflow' }
    data ={}
    data['topic'] = prompt
    body = str.encode(json.dumps(data))
    req = urllib.request.Request(url, body, headers)


    try:
        response = urllib.request.urlopen(req)
        result = response.read()
        
        json_str = result.decode('utf-8')
        urldata = json.loads(json_str)
        image_url = urldata.get('joke')
        print(image_url)
        return jsonify({"image_url": image_url})
    except urllib.error.HTTPError as error:
        print("The request failed with status code: " + str(error.code))

        # Print the headers - they include the requert ID and the timestamp, which are useful for debugging the failure
        print(error.info())
        print(error.read().decode("utf8", 'ignore'))
        return "mission failed."


@app.route('/static/<filename>')
def get_image(filename):
    print('liang  : get_image ', filename)
    return send_from_directory('static', filename)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0')  # Ensure the server is accessible
#    app.run(debug=True, host='0.0.0.0')  # Ensure the server is accessible

