from flask import Flask, request, jsonify, send_from_directory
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


def write_profiles(profiles):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, indent=4, ensure_ascii=False)


@app.route("/")
@app.route("/my-profile")
def page():
    return send_from_directory(BASE_DIR, "my_profile.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory(BASE_DIR, filename)


@app.route("/api/my-profile", methods=["GET"])
def get_my_profile():
    profiles = read_profiles()
    if not profiles:
        return jsonify({"error": "შექმნილი პროფილი ჯერ არ არსებობს"}), 404

    profile_id = request.args.get("id", type=int)
    if profile_id is not None:
        found = next((p for p in profiles if p.get("id") == profile_id), None)
        if not found:
            return jsonify({"error": "პროფილი ვერ მოიძებნა"}), 404
        return jsonify(found), 200

    return jsonify(profiles[-1]), 200


@app.route("/api/my-profile/<int:profile_id>", methods=["PUT"])
def save_my_profile(profile_id):
    body = request.get_json(force=True) or {}
    profiles = read_profiles()

    idx = next((i for i, p in enumerate(profiles) if p.get("id") == profile_id), None)
    if idx is None:
        return jsonify({"error": "პროფილი ვერ მოიძებნა"}), 404

    full_name = str(body.get("fullName", "")).strip()
    bio = str(body.get("bio", "")).strip()
    if not full_name or not bio:
        return jsonify({"error": "სახელი და მოკლე აღწერა სავალდებულოა"}), 400

    updated = {
        "id": profile_id,
        "fullName": full_name,
        "bio": bio,
        "teach": body.get("teach", []) if isinstance(body.get("teach"), list) else [],
        "teachLevel": str(body.get("teachLevel", "დამწყები")).strip(),
        "learn": body.get("learn", []) if isinstance(body.get("learn"), list) else [],
        "learnLevel": str(body.get("learnLevel", "დამწყები")).strip(),
    }

    profiles[idx] = updated
    write_profiles(profiles)

    return jsonify({"ok": True, "profile": updated}), 200


if __name__ == "__main__":
    app.run(debug=True, port=5002)