import os
import requests
import base64
import json
from flask import Flask, request, jsonify
from flask_cors import CORS
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import padding

API_KEY = "cf78349b4c615368149cb03f46c7b79b54e3ef1174f8170c7e89061bccaedba2"
API_URL = "https://fiat-api.changelly.com"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PRIVATE_KEY_PATH = os.path.join(BASE_DIR, "models", "private_key.pem")

app = Flask(__name__)
CORS(app)

def sign_payload(url, body):
    payload = url + body
    with open(PRIVATE_KEY_PATH, "rb") as key_file:
        private_key = serialization.load_pem_private_key(
            key_file.read(),
            password=None,
        )
    signature = private_key.sign(
        payload.encode(),
        padding.PKCS1v15(),
        hashes.SHA256()
    )
    return base64.b64encode(signature).decode()

def fiat_headers(url, body="{}"):
    signature = sign_payload(url, body)
    return {
        "X-Api-Key": API_KEY,
        "X-Request-Sign": signature,
        "Content-Type": "application/json"
    }

@app.route("/api/changelly/currencies", methods=["GET"])
def changelly_currencies():
    url = "/v1/currencies"
    try:
        response = requests.get(
            API_URL + url,
            headers=fiat_headers(url)
        )
        return jsonify(response.json()), response.status_code
    except Exception as e:
        return jsonify({"error": str(e)}), 500

# Puedes añadir aquí otros endpoints Changelly similares

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
