import os
import json
import uuid
from flask import render_template, request, redirect, url_for, session

# დროებითი ფაილი თანაგუნდელების მომხმარებლებისთვის
# (შენს profiles.json-თან არაფერი ესაქმება — აკავშირებს მხოლოდ user_id)
USERS_FILE = "users.json"


def load_users():
    """კითხულობს დროებით users.json ფაილს."""
    if not os.path.exists(USERS_FILE):
        return {}
    try:
        with open(USERS_FILE, "r", encoding="utf-8") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return {}


def save_users(users):
    """ინახავს მომხმარებლებს დროებით users.json ფაილში."""
    with open(USERS_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=4)


def register_temp_routes(app, load_profiles, levels, spoken_languages):
    """
    არეგისტრირებს თანაგუნდელების დროებით მარშრუტებს (home, sign_up, sign_in, logout, search).
    ამ ფუნქციის წყალობით, HTML ფაილებში ჩვეულებრივი url_for('home'), url_for('search') და ა.შ. მუშაობს.
    """

    @app.route("/")
    def home():
        """დროებითი მთავარი გვერდი."""
        return render_template("home.html")

    @app.route("/sign-up", methods=["GET", "POST"])
    def sign_up():
        """დროებითი რეგისტრაციის გვერდი."""
        error = None
        if request.method == "POST":
            email = request.form.get("email", "").strip().lower()
            password = request.form.get("password", "").strip()

            if not email or not password:
                error = "გთხოვთ შეავსოთ ელფოსტა და პაროლი."
            else:
                users = load_users()
                if email in users:
                    error = "ეს ელფოსტა უკვე რეგისტრირებულია."
                else:
                    user_id = uuid.uuid4().hex[:8]
                    users[email] = {"id": user_id, "password": password}
                    save_users(users)
                    session["user_id"] = user_id
                    return redirect(url_for("create_profile"))

        return render_template("sign_up.html", error=error)

    @app.route("/sign-in", methods=["GET", "POST"])
    def sign_in():
        """დროებითი შესვლის გვერდი."""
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
                if user["id"] in profiles:
                    return redirect(url_for("my_profile"))
                return redirect(url_for("create_profile"))

        return render_template("sign_in.html", error=error)

    @app.route("/logout")
    def logout():
        """სესიიდან გასვლა."""
        session.clear()
        return redirect(url_for("home"))

    @app.route("/search")
    def search():
        """დროებითი ძიების გვერდი (ლუკას ნაწილის ადგილი)."""
        mode = request.args.get("mode", "learn")
        query = request.args.get("q", "").strip().lower()
        level = request.args.get("level", "").strip()
        language = request.args.get("language", "").strip()

        profiles = load_profiles()
        results = []

        for p in profiles.values():
            if language and language not in p.get("languages", []):
                continue

            skill_list = p.get("teach", []) if mode == "learn" else p.get("learn", [])

            matched = True
            if query or level:
                matched = False
                for item in skill_list:
                    q_ok = (not query) or (query in item.get("skill", "").lower()) or (query in item.get("category", "").lower())
                    l_ok = (not level) or (level == item.get("level", ""))
                    if q_ok and l_ok:
                        matched = True
                        break

            if matched:
                results.append(p)

        return render_template(
            "search.html",
            results=results,
            mode=mode,
            query=request.args.get("q", ""),
            level=level,
            language=language,
            levels=levels,
            spoken_languages=spoken_languages,
        )
