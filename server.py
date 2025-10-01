from flask import Flask, request, jsonify, render_template
import requests
import uuid
from flask_cors import CORS
import logging

app = Flask(__name__)
CORS(app) 

# Your n8n webhook URLs
WEBHOOK_URL = "https://ectodermic-wettish-brody.ngrok-free.dev/webhook/85a71e9f-4d2f-481d-8aa3-f46b9c4adebe"
LOGIN_WEBHOOK_URL = "https://ectodermic-wettish-brody.ngrok-free.dev/webhook/538eace6-d6fe-408b-8b83-e279ba8d48de"

logging.basicConfig(
    filename='logs/app.log',          # Log file path
    level=logging.INFO,          # Log messages at INFO level and above
    format='%(asctime)s %(levelname)s: %(message)s',  # Log message format including timestamp
    datefmt='%Y-%m-%d %H:%M:%S'
)

@app.route("/send", methods=["POST"])
def send_message():
    try:
        data = request.json
        username = data.get("username")
        text = data.get("text")

        if not username or not text:
            return jsonify({"error": "username and text are required"}), 400

        # Generate UUID
        message_id = str(uuid.uuid4())

        payload = {
            "username": username,
            "text": text,
            "id": message_id
        }

        # Send POST request to n8n webhook
        response = requests.post(WEBHOOK_URL, json=payload)

        return jsonify({
            "status": "sent",
            "payload": payload,
            "n8n_response": response.text
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/webhook/538eace6-d6fe-408b-8b83-e279ba8d48de", methods=["POST"])
def login_webhook():
    try:
        logging.info('login started')
        data = request.json
        username = data.get("username")
        password = data.get("password")

        if not username or not password:
            return jsonify({"error": "username and password are required"}), 400

        payload = {
            "username": username,
            "password": password
        }

        # Forward to n8n webhook
        response = requests.post(LOGIN_WEBHOOK_URL, json=payload)

        # Parse n8n response
        try:
            n8n_data = response.json()
        except:
            n8n_data = {"status": "error"}

        # Check n8n response status
        if response.status_code == 200 and n8n_data.get("status") == "success":
            return jsonify({
                "status": "success",
                "message": "Login successful"
            }), 200
        else:
            return jsonify({
                "status": "error",
                "message": "Credentials do not match"
            }), 401

    except Exception as e:
        return jsonify({
            "status": "error", 
            "message": "Credentials do not match"
        }), 401


@app.route('/')
def home():
    return render_template('login.html')

@app.route('/chat')
def chat():
    return render_template('index2.html')


if __name__ == "__main__":
    app.run(debug=True)