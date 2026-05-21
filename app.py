from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from model import recommend
from database import save_recommendation, get_all_recommendations
# Ensure mysql.connector import resolution for linters/environments where it's optional
try:
    import mysql.connector  # type: ignore
except Exception:
    # mysql.connector may not be installed in all environments (e.g., during linting).
    # Provide a noop fallback to avoid import errors while keeping runtime behavior
    # unchanged in environments where the real package is installed.
    mysql = None

app = Flask(__name__)
CORS(app)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/result")
def result():
    return render_template("result.html")

@app.route("/api/recommend", methods=["POST"])
def get_recommendation():
    data = request.get_json()

    required_fields = ["name", "age", "weight", "height", "gender", "activity", "goal"]
    for field in required_fields:
        if field not in data:
            return jsonify({"error": f"Missing field: {field}"}), 400

    try:
        result = recommend(data)
        save_recommendation(data, result)
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/history", methods=["GET"])
def history():
    records = get_all_recommendations()
    return jsonify(records), 200

if __name__ == "__main__":
    app.run(debug=True)
