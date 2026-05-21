from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from model import recommend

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
        return jsonify(result), 200
    except Exception as e:
        return jsonify({"error": str(e)}), 500

@app.route("/api/history", methods=["GET"])
def history():
    return jsonify([]), 200

if __name__ == "__main__":
    app.run(debug=True)