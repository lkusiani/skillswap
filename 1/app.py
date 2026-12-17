import json
import os
import uuid
from flask import Flask, render_template, request, redirect, url_for, session
from werkzeug.utils import secure_filename

app = Flask(__name__)
app.secret_key = "dev-secret-change-in-production"

FILE = "profiles.json"
USERS_FILE = "users.json"
UPLOAD_FOLDER = os.path.join("static", "uploads")
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "webp", "gif"}
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# ---------- კატეგორიები, უნარები, დონეები და ენები ----------

SKILL_CATEGORIES = {
    "ენები": [
        "ქართული",
        "ინგლისური",
        "გერმანული",
        "ფრანგული",
        "ესპანური",
        "იტალიური",
        "რუსული",
        "იაპონური",
        "ჩინური",
        "თურქული",
    ],
    "პროგრამირება და ტექნოლოგიები": [
        "Python",
        "JavaScript",
        "HTML & CSS",
        "Java",
        "C++",
        "SQL / მონაცემთა ბაზები",
        "Flask / Django",
        "ვებ-დეველოპმენტი",
        "მონაცემთა ანალიზი",
        "ხელოვნური ინტელექტი",
    ],
    "დიზაინი და ხელოვნება": [
        "UI/UX დიზაინი",
        "გრაფიკული დიზაინი",
        "Figma",
        "Photoshop",
        "ილუსტრაცია",
        "ფოტოგრაფია",
        "ვიდეომონტაჟი",
        "ხატვა",
    ],
    "მუსიკა": [
        "გიტარა",
        "ფორტეპიანო",
        "ვოკალი",
        "ვიოლინო",
        "დრამი",
        "მუსიკის თეორია",
    ],
    "აკადემიური საგნები": [
        "მათემატიკა",
        "ფიზიკა",
        "ქიმია",
        "ბიოლოგია",
        "ისტორია",
        "ეკონომიკა",
        "აკადემიური წერა",
        "საჯარო გამოსვლა",
    ],
    "ბიზნესი და მარკეტინგი": [
        "ციფრული მარკეტინგი",
        "სოციალური მედია (SMM)",
        "Excel",
        "პრეზენტაციის უნარები",
        "პროექტის მართვა",
        "ფინანსების საფუძვლები",
    ],
}

LEVELS = ["დამწყები", "საშუალო", "მაღალი"]

SPOKEN_LANGUAGES = [
    "ქართული",
    "ინგლისური",
    "გერმანული",
    "ფრანგული",
    "ესპანური",
    "იტალიური",
    "რუსული",
    "თურქული",
    "იაპონური",
    "ჩინური",
]


# ---------- მონაცემთა დამხმარე ფუნქციები ----------

def load_json(path):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}


def save_json(path, data):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=4, ensure_ascii=False)


def load_profiles():
    return load_json(FILE)


def save_profiles(profiles):
    save_json(FILE, profiles)


def load_users():
    return load_json(USERS_FILE)


def save_users(users):
    save_json(USERS_FILE, users)


def allowed_file(filename):
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def get_current_user_id():
    return session.get("user_id")


def parse_skills_from_form(prefix):
    """
    იღებს ფორმიდან დინამიკურად დამატებულ უნარებს:
    {prefix}_category[], {prefix}_skill[], {prefix}_level[]
    აბრუნებს სიას: [{"category": ..., "skill": ..., "level": ...}, ...]
    """
    categories = request.form.getlist(f"{prefix}_category")
    skills = request.form.getlist(f"{prefix}_skill")
    levels = request.form.getlist(f"{prefix}_level")

    items = []
    for cat, skill, lvl in zip(categories, skills, levels):
        cat = cat.strip()
        skill = skill.strip()
        lvl = lvl.strip()
        if cat and skill and lvl:
            items.append({
                "category": cat,
                "skill": skill,
                "level": lvl,
            })
    return items


def search_profiles(query="", mode="learn", level="", language=""):
    """
    დამხმარე ფუნქცია ძიების გვერდისთვის (ლუკას ნაწილი).
    - mode="learn": მომხმარებელს სურს სწავლა -> ვეძებთ მათ, ვინც ასწავლის.
    - mode="teach": მომხმარებელს სურს სწავლება -> ვეძებთ მათ, ვისაც სურს სწავლა.
    """
    profiles = load_profiles()
    q = query.strip().lower()
    lvl = level.strip().lower()
    lang = language.strip().lower()
    results = []

    target_field = "teach" if mode == "learn" else "learn"

    for p in profiles.values():
        if lang and not any(lang in l.lower() for l in p.get("languages", [])):
            continue

        skills_list = p.get(target_field, [])
        if q or lvl:
            matched = False
            for s in skills_list:
                skill_match = (not q) or (q in s.get("skill", "").lower()) or (q in s.get("category", "").lower())
                level_match = (not lvl) or (s.get("level", "").lower() == lvl)
                if skill_match and level_match:
                    matched = True
                    break
            if not matched:
                continue

        results.append(p)

    return results


def build_profile_from_form(user_id, existing=None):
    existing = existing or {}
    photo_filename = existing.get("photo", "")

    photo = request.files.get("photo")
    if photo and photo.filename and allowed_file(photo.filename):
        ext = photo.filename.rsplit(".", 1)[1].lower()
        filename = secure_filename(f"{user_id}.{ext}")
        photo.save(os.path.join(UPLOAD_FOLDER, filename))
        photo_filename = f"uploads/{filename}"

    return {
        "id": user_id,
        "name": request.form.get("name", "").strip(),
        "bio": request.form.get("bio", "").strip(),
        "teach": parse_skills_from_form("teach"),
        "learn": parse_skills_from_form("learn"),
        "languages": request.form.getlist("languages"),
        "photo": photo_filename,
    }


# ---------- მარიამის ნაწილი: პროფილის გვერდები ----------

@app.route("/create-profile", methods=["GET", "POST"])
def create_profile():
    user_id = get_current_user_id()
    if not user_id:
        # რეგისტრაციის გარეშე პირდაპირ შექმნისას გადავაგდოთ რეგისტრაციაზე
        return redirect(url_for("sign_up"))

    if request.method == "POST":
        profiles = load_profiles()
        profiles[user_id] = build_profile_from_form(user_id)
        save_profiles(profiles)
        return redirect(url_for("my_profile"))

    return render_template(
        "profile_form.html",
        mode="create",
        profile={},
        categories=SKILL_CATEGORIES,
        levels=LEVELS,
        spoken_languages=SPOKEN_LANGUAGES,
    )


@app.route("/profile")
def my_profile():
    user_id = get_current_user_id()
    profiles = load_profiles()

    if not user_id:
        return redirect(url_for("sign_up"))
    if user_id not in profiles:
        return redirect(url_for("create_profile"))

    return render_template("profile.html", profile=profiles[user_id], is_owner=True)


@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():
    user_id = get_current_user_id()
    profiles = load_profiles()

    if not user_id:
        return redirect(url_for("sign_up"))
    if user_id not in profiles:
        return redirect(url_for("create_profile"))

    if request.method == "POST":
        profiles[user_id] = build_profile_from_form(user_id, existing=profiles[user_id])
        save_profiles(profiles)  # ავტომატურად განაახლებს "ჩემს პროფილს" და ძიების შედეგებს
        return redirect(url_for("my_profile"))

    return render_template(
        "profile_form.html",
        mode="edit",
        profile=profiles[user_id],
        categories=SKILL_CATEGORIES,
        levels=LEVELS,
        spoken_languages=SPOKEN_LANGUAGES,
    )


@app.route("/profile/<user_id>")
def view_profile(user_id):
    profiles = load_profiles()
    profile = profiles.get(user_id)
    if not profile:
        return "პროფილი ვერ მოიძებნა", 404

    is_owner = (user_id == get_current_user_id())
    return render_template("profile.html", profile=profile, is_owner=is_owner)


# ---------- თანაგუნდელების ნაწილი (დროებითი / დაკავშირებული გვერდები) ----------

@app.route("/")
def home():
    # TODO (ლუკა): მთავარი გვერდი ძიებით და რეკომენდაციებით
    return render_template("home.html")


@app.route("/search")
def search():
    # TODO (ლუკა): ძიების შედეგების გვერდი
    query = request.args.get("q", "")
    mode = request.args.get("mode", "learn")
    level = request.args.get("level", "")
    language = request.args.get("language", "")
    results = search_profiles(query=query, mode=mode, level=level, language=language)
    return render_template(
        "search.html",
        query=query,
        mode=mode,
        level=level,
        language=language,
        levels=LEVELS,
        spoken_languages=SPOKEN_LANGUAGES,
        results=results,
    )


@app.route("/sign-up", methods=["GET", "POST"])
def sign_up():
    # TODO (სალომე): რეგისტრაცია ელფოსტითა და პაროლით -> გადადის პროფილის შექმნაზე
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        confirm_password = request.form.get("confirm_password", "").strip()

        if not email or not password:
            error = "გთხოვთ შეავსოთ ელფოსტა და პაროლი."
        elif password != confirm_password:
            error = "პაროლები არ ემთხვევა."
        else:
            users = load_users()
            if email in users:
                error = "ეს ელფოსტა უკვე რეგისტრირებულია."
            else:
                user_id = str(uuid.uuid4())[:8]
                users[email] = {"id": user_id, "password": password}
                save_users(users)
                session["user_id"] = user_id
                return redirect(url_for("create_profile"))

    return render_template("sign_up.html", error=error)


@app.route("/sign-in", methods=["GET", "POST"])
def sign_in():
    # TODO (სალომე): ავტორიზაცია
    error = None
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "").strip()
        users = load_users()
        user = users.get(email)
        if not user or user.get("password") != password:
            error = "არასწორი ელფოსტა ან პაროლი."
        else:
            session["user_id"] = user["id"]
            profiles = load_profiles()
            if user["id"] not in profiles:
                return redirect(url_for("create_profile"))
            return redirect(url_for("home"))

    return render_template("sign_in.html", error=error)


@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


if __name__ == "__main__":
    app.run(debug=True)
