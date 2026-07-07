from flask import Flask, request, render_template, jsonify, send_from_directory, abort
from flask_cors import CORS
import os
import json
import urllib.request

ALLOWED_ORIGINS = os.environ.get("ALLOWED_ORIGINS", "").split(",")
ALLOWED_ORIGINS = [o.strip() for o in ALLOWED_ORIGINS if o.strip()]

ALLOWED_TEMPLATES = {"chatboxui.html", "a.html"}

MAX_PROMPT_LENGTH = 1000

app = Flask(__name__)
if ALLOWED_ORIGINS:
    CORS(app, origins=ALLOWED_ORIGINS)
else:
    CORS(app, origins=[])

@app.route('/')
def index():
   print('Request for index page received')
   return render_template('chatboxui.html')

@app.route('/templates/<filename>')
def gotemplate(filename):
    if filename not in ALLOWED_TEMPLATES:
        abort(404)
    return render_template(filename)


@app.route('/generate_image', methods=['POST'])
def generate_image():
    prompt = request.data.decode('utf-8').strip()

    if not prompt:
        return jsonify({"error": "Prompt is required."}), 400
    if len(prompt) > MAX_PROMPT_LENGTH:
        return jsonify({"error": f"Prompt exceeds maximum length of {MAX_PROMPT_LENGTH} characters."}), 400

    scoring_url = os.environ.get("AZURE_ML_SCORING_URL")
    scoring_key = os.environ.get("AZURE_ML_SCORING_KEY")
    model_deployment = os.environ.get("AZURE_ML_MODEL_DEPLOYMENT", "")

    if not scoring_url or not scoring_key:
        return jsonify({"error": "Server is not configured."}), 500

    headers = {
        "Content-Type": "text/plain",
        "Authorization": "Bearer " + scoring_key,
    }
    if model_deployment:
        headers["azureml-model-deployment"] = model_deployment

    data = {"topic": prompt}
    body = str.encode(json.dumps(data))
    req = urllib.request.Request(scoring_url, body, headers)

    try:
        response = urllib.request.urlopen(req)
        result = response.read()
        urldata = json.loads(result.decode('utf-8'))
        image_url = urldata.get('imageurl')
        return jsonify({"image_url": image_url})
    except urllib.error.HTTPError:
        return jsonify({"error": "Image generation failed."}), 502


@app.route('/static/<filename>')
def get_image(filename):
    return send_from_directory('static', filename)

if __name__ == '__main__':
    app.run(debug=os.environ.get("FLASK_DEBUG", "false").lower() == "true", host='0.0.0.0')

