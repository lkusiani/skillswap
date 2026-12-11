from flask import Flask, request, jsonify, send_from_directory
import json
import os

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATA_FILE = os.path.join(BASE_DIR, "profiles_store.json")


def load_profiles():
    if not os.path.exists(DATA_FILE):
        with open(DATA_FILE, "w", encoding="utf-8") as f:
            json.dump([], f, indent=4, ensure_ascii=False)
        return []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_profiles(profiles):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=4, ensure_ascii=False)


# მხოლოდ ეს ერთი გვერდი
@app.route("/")
@app.route("/create-profile")
def create_profile_page():
    return send_from_directory(BASE_DIR, "create_profile.html")


# CSS და JS ფაილების მიწოდება იმავე საქაღალდიდან
@app.route("/<path:filename>")
def assets(filename):
    return send_from_directory(BASE_DIR, filename)


# შენახული პროფილების წაკითხვა (ჰოუმ ფეიჯის ფილტრაციისთვისაც გამოდგება)
@app.route("/api/profiles", methods=["GET"])
def get_profiles():
    return jsonify(load_profiles()), 200


# ახალი პროფილის შენახვა
@app.route("/api/create-profile", methods=["POST"])
def create_profile():
    body = request.get_json(force=True) or {}

    full_name = str(body.get("fullName", "")).strip()
    bio = str(body.get("bio", "")).strip()
    level = str(body.get("level", "დამწყები")).strip()
    teach = body.get("teach", [])
    learn = body.get("learn", [])

    if not full_name or not bio:
        return jsonify({"error": "სახელი და აღწერა სავალდებულოა"}), 400

    profiles = load_profiles()
    next_id = max([p.get("id", 0) for p in profiles], default=0) + 1

    new_profile = {
        "id": next_id,
        "fullName": full_name,
        "bio": bio,
        "teach": teach if isinstance(teach, list) else [],
        "learn": learn if isinstance(learn, list) else [],
        "level": level
    }

    profiles.append(new_profile)
    save_profiles(profiles)

    return jsonify({"ok": True, "profile": new_profile}), 201


if __name__ == "__main__":
    app.run(debug=True, port=5001)