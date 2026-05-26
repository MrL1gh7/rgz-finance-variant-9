from flask import Flask, jsonify, request

from finance_app.config import FLASK_HOST, RATE_SERVICE_PORT


app = Flask(__name__)

RATES = {
    "USD": 92.50,
    "EUR": 100.10,
}


@app.get("/rate")
def rate():
    try:
        currency = request.args.get("currency", "").upper()
        if currency not in RATES:
            return jsonify({"message": "UNKNOWN CURRENCY"}), 400
        return jsonify({"rate": RATES[currency]}), 200
    except Exception:
        return jsonify({"message": "UNEXPECTED ERROR"}), 500


if __name__ == "__main__":
    app.run(host=FLASK_HOST, port=RATE_SERVICE_PORT, debug=True)

