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

# Esto garantiza la ruta absoluta correcta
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
        "X-Api-Signature": signature,
        "Content-Type": "application/json"
    }

@app.route('/api/changelly/countries')
def countries():
    url = f"{API_URL}/v1/available-countries"
    headers = fiat_headers(url)
    r = requests.get(url, headers=headers)
    return jsonify(r.json())

@app.route('/api/changelly/currencies')
def currencies():
    url = f"{API_URL}/v1/currencies?type=crypto"
    headers = fiat_headers(url)
    r = requests.get(url, headers=headers)
    return jsonify(r.json())

@app.route('/api/changelly/quote', methods=['POST'])
def quote():
    data = request.json
    url = f"{API_URL}/v1/quote"
    payload = {
        "fromCurrency": data["fromCurrency"],
        "toCurrency": data["toCurrency"],
        "amount": data["amount"],
        "country": data["country"]
    }
    body_json = json.dumps(payload)
    headers = fiat_headers(url, body_json)
    r = requests.post(url, headers=headers, data=body_json)
    q = r.json()
    price = float(q.get('result', {}).get('price', 0))
    markup = 0.02  # Comisión 2%
    user_price = price * (1 + markup)
    if 'result' in q:
        q['result']['userPrice'] = user_price
    return jsonify(q)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
