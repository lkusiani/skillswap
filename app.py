import os
import json
import uuid
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename

# დროებითი თანაგუნდელების ფაილის ჩართვა
# (როცა თანაგუნდელები თავიანთ ნაწილს დაასრულებენ, წაშლით ამ 1 ხაზს და register_temp_routes(app)-ს)
from temp_teammates import register_temp_routes

app = Flask(__name__)
app.secret_key = "skillswap-secret-key-change-later"

# ==========================================
# კონფიგურაცია და მუდმივი მონაცემები (შენი ნაწილი)
# ==========================================
PROFILES_FILE = "profiles.json"
UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}

os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# კატეგორიები და უნარები (პროფილის ფორმისთვის და JS-სთვის)
CATEGORIES = {
    "ენები": ["ინგლისური", "გერმანული", "ესპანური", "ფრანგული", "იტალიური", "ქართული"],
    "პროგრამირება": ["Python", "JavaScript", "HTML/CSS", "C++", "Java", "SQL"],
    "მუსიკა": ["გიტარა", "ფორტეპიანო", "ვოკალი", "ვიოლინო"],
    "დიზაინი": ["Photoshop", "Figma", "Illustrator", "UI/UX"],
    "სპორტი და ფიტნესი": ["იოგა", "ცურვა", "ჩოგბურთი", "ფიტნესი"],
}

LEVELS = ["დამწყები", "საშუალო", "მაღალი"]

SPOKEN_LANGUAGES = ["ქართული", "ინგლისური", "გერმანული", "ფრანგული", "ესპანური", "რუსული"]


# ==========================================
# JSON ფაილთან მუშაობის ფუნქციები (შენი ნაწილი)
# ==========================================
def load_profiles():
    """კითხულობს profiles.json ფაილს და აბრუნებს ლექსიკონს (dict)."""
    if not os.path.exists(PROFILES_FILE):
        return {}
    try:
        with open(PROFILES_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_profiles(profiles):
    """ინახავს პროფილების ლექსიკონს profiles.json ფაილში."""
    with open(PROFILES_FILE, "w", encoding="utf-8") as f:
        json.dump(profiles, f, ensure_ascii=False, indent=4)


# ==========================================
# დამხმარე ფუნქციები (შენი ნაწილი)
# ==========================================
def allowed_file(filename):
    """ამოწმებს, აქვს თუ არა ატვირთულ ფაილს დაშვებული სურათის გაფართოება."""
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def parse_skills_from_form(prefix):
    """
    ფორმიდან კითხულობს JavaScript-ით დამატებულ უნარების რიგებს.
    prefix არის 'teach' ან 'learn'.
    """
    categories = request.form.getlist(f"{prefix}_category")
    skills = request.form.getlist(f"{prefix}_skill")
    levels = request.form.getlist(f"{prefix}_level")

    result = []
    for cat, skill, lvl in zip(categories, skills, levels):
        if cat and skill:
            result.append({
                "category": cat.strip(),
                "skill": skill.strip(),
                "level": lvl.strip() if lvl else "დამწყები",
            })
    return result


def build_profile_from_form(user_id, existing_profile=None):
    """აწყობს პროფილის ლექსიკონს HTML ფორმიდან მიღებული მონაცემებით."""
    name = request.form.get("name", "").strip()
    bio = request.form.get("bio", "").strip()
    languages = request.form.getlist("languages")
    teach = parse_skills_from_form("teach")
    learn = parse_skills_from_form("learn")

    # ძველი ფოტოს შენარჩუნება, თუ რედაქტირებისას ახალი არ აუტვირთავთ
    photo_rel_path = existing_profile.get("photo", "") if existing_profile else ""

    # ახალი ფოტოს ატვირთვა
    photo_file = request.files.get("photo")
    if photo_file and photo_file.filename and allowed_file(photo_file.filename):
        ext = photo_file.filename.rsplit(".", 1)[1].lower()
        filename = secure_filename(f"{user_id}_{uuid.uuid4().hex[:8]}.{ext}")
        save_path = os.path.join(UPLOAD_FOLDER, filename)
        photo_file.save(save_path)
        photo_rel_path = f"uploads/{filename}"

    return {
        "id": user_id,
        "name": name,
        "bio": bio,
        "languages": languages,
        "teach": teach,
        "learn": learn,
        "photo": photo_rel_path,
    }


# ==========================================
# შენი მარშრუტები (CRUD ოპერაციები პროფილზე)
# ==========================================
@app.route("/profile/create", methods=["GET", "POST"])
def create_profile():
    """ახალი პროფილის შექმნა (Create)."""
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("sign_in"))

    profiles = load_profiles()
    if user_id in profiles:
        return redirect(url_for("my_profile"))

    if request.method == "POST":
        profiles[user_id] = build_profile_from_form(user_id)
        save_profiles(profiles)
        return redirect(url_for("my_profile"))

    return render_template(
        "profile_form.html",
        mode="create",
        profile={},
        categories=CATEGORIES,
        levels=LEVELS,
        spoken_languages=SPOKEN_LANGUAGES,
    )


@app.route("/profile")
def my_profile():
    """საკუთარი პროფილის ნახვა (Read - is_owner=True)."""
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("sign_in"))

    profiles = load_profiles()
    profile = profiles.get(user_id)
    if not profile:
        return redirect(url_for("create_profile"))

    return render_template("profile.html", profile=profile, is_owner=True)


@app.route("/profile/edit", methods=["GET", "POST"])
def edit_profile():
    """საკუთარი პროფილის რედაქტირება (Update)."""
    user_id = session.get("user_id")
    if not user_id:
        return redirect(url_for("sign_in"))

    profiles = load_profiles()
    existing = profiles.get(user_id)
    if not existing:
        return redirect(url_for("create_profile"))

    if request.method == "POST":
        profiles[user_id] = build_profile_from_form(user_id, existing_profile=existing)
        save_profiles(profiles)
        return redirect(url_for("my_profile"))

    return render_template(
        "profile_form.html",
        mode="edit",
        profile=existing,
        categories=CATEGORIES,
        levels=LEVELS,
        spoken_languages=SPOKEN_LANGUAGES,
    )


@app.route("/profile/<user_id>")
def view_profile(user_id):
    """სხვისი პროფილის ნახვა (Read - is_owner დამოკიდებულია იმაზე, ემთხვევა თუ არა ID)."""
    profiles = load_profiles()
    profile = profiles.get(user_id)
    if not profile:
        return "პროფილი ვერ მოიძებნა.", 404

    is_owner = (session.get("user_id") == user_id)
    return render_template("profile.html", profile=profile, is_owner=is_owner)


# ==========================================
# თანაგუნდელების დროებითი მარშრუტების რეგისტრაცია
# (როცა ისინი თავიანთ კოდს მოგიტანენ, მხოლოდ ამას წაშლით/შეცვლით)
# ==========================================
register_temp_routes(app, load_profiles, LEVELS, SPOKEN_LANGUAGES)


if __name__ == "__main__":
    app.run(debug=True)
