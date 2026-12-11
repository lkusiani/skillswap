from flask import Flask, jsonify, send_from_directory
import json
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "profiles_store.json")


def read_profiles():
    if not os.path.exists(DATA_FILE):
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


@app.route("/profile")
@app.route("/profile/<int:profile_id>")
def detail_page(profile_id=None):
    return send_from_directory(BASE_DIR, "profile_detail.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE_DIR, filename)


@app.route("/api/profile-detail/<int:profile_id>", methods=["GET"])
def get_profile_detail(profile_id):
    profiles = read_profiles()
    profile = next((p for p in profiles if p.get("id") == profile_id), None)
    if not profile:
        return jsonify({"error": "პროფილი ვერ მოიძებნა"}), 404
    return jsonify(profile), 200


if __name__ == "__main__":
    app.run(debug=True, port=5003)