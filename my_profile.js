const SKILLS_BY_CATEGORY = {
    "ენები": ["ინგლისური", "გერმანული", "ქართული", "ესპანური", "ფრანგული", "რუსული", "იტალიური"],
    "პროგრამირება და ტექნოლოგიები": ["Python", "SQL", "JavaScript", "HTML / CSS", "Power BI", "R", "Git", "Excel"],
    "დიზაინი და ხელოვნება": ["UI/UX დიზაინი", "Figma", "გრაფიკული დიზაინი", "ფოტოგრაფია", "ციფრული ხატვა", "ვიდეო მონტაჟი"],
    "ბიზნესი": ["მარკეტინგი", "პროექტის მართვა", "ფინანსური ანალიზი", "საჯარო გამოსვლები", "მეწარმეობა"],
    "მუსიკა": ["გიტარა", "ფორტეპიანო", "ვოკალი", "მუსიკის წარმოება"],
    "სპორტი და ფიტნესი": ["სირბილი / Jogging", "ფიტნესი", "იოგა", "ტაეკვონდო", "ცურვა"],
    "რეპეტიტორობა": ["მათემატიკა", "ფიზიკა", "ისტორია", "წერის უნარები"]
};

let profileData = null;
let teachDraft = [];
let learnDraft = [];

function normalize(items) {
    if (!Array.isArray(items)) return [];
    return items.map(x =>
        typeof x === "string"
            ? { name: x, category: "ზოგადი" }
            : { name: x.name, category: x.category || "ზოგადი" }
    );
}

function notify(text, isError = false) {
    const box = document.getElementById("status-msg");
    box.style.display = "block";
    box.classList.toggle("error", isError);
    box.innerText = text;
}

function clearNotify() {
    document.getElementById("status-msg").style.display = "none";
}

function renderProfile() {
    if (!profileData) return;

    document.getElementById("p-name").innerText = profileData.fullName || "";
    document.getElementById("p-bio").innerText = profileData.bio || "";
    document.getElementById("p-teach-level").innerText = profileData.teachLevel || "დამწყები";
    document.getElementById("p-learn-level").innerText = profileData.learnLevel || "დამწყები";

    const teach = normalize(profileData.teach);
    const learn = normalize(profileData.learn);

    document.getElementById("p-teach-tags").innerHTML = teach.length
        ? teach.map(s => `<span class="tag">${s.name}</span>`).join("")
        : `<span class="meta">უნარები არ არის დამატებული</span>`;

    document.getElementById("p-learn-tags").innerHTML = learn.length
        ? learn.map(s => `<span class="tag">${s.name}</span>`).join("")
        : `<span class="meta">უნარები არ არის დამატებული</span>`;
}

function openEdit() {
    if (!profileData) return;
    clearNotify();

    document.getElementById("e-name").value = profileData.fullName || "";
    document.getElementById("e-bio").value = profileData.bio || "";
    document.getElementById("e-teach-level").value = profileData.teachLevel || "დამწყები";
    document.getElementById("e-learn-level").value = profileData.learnLevel || "დამწყები";

    teachDraft = normalize(profileData.teach);
    learnDraft = normalize(profileData.learn);

    renderDraftTags("teach");
    renderDraftTags("learn");

    document.getElementById("profile-view").style.display = "none";
    document.getElementById("profile-edit").style.display = "block";
}

function openView() {
    document.getElementById("profile-edit").style.display = "none";
    document.getElementById("profile-view").style.display = "block";
}

function refreshOptions(type) {
    const cat = document.getElementById(`e-${type}-cat`).value;
    const listEl = document.getElementById(`e-${type}-list`);
    const items = cat ? (SKILLS_BY_CATEGORY[cat] || []) : [];
    listEl.innerHTML = items.map(skill => `<option value="${skill}">`).join("");
}

function addSkill(type) {
    const cat = document.getElementById(`e-${type}-cat`).value || "ზოგადი";
    const input = document.getElementById(`e-${type}-skill`);
    const name = input.value.trim();
    if (!name) return;

    const arr = type === "teach" ? teachDraft : learnDraft;
    if (!arr.some(item => item.name.toLowerCase() === name.toLowerCase())) {
        arr.push({ name, category: cat });
    }

    input.value = "";
    renderDraftTags(type);
}

function removeSkill(type, index) {
    const arr = type === "teach" ? teachDraft : learnDraft;
    arr.splice(index, 1);
    renderDraftTags(type);
}

function renderDraftTags(type) {
    const arr = type === "teach" ? teachDraft : learnDraft;
    document.getElementById(`e-${type}-tags`).innerHTML = arr
        .map((item, i) => `<span class="tag">${item.name} <button type="button" onclick="removeSkill('${type}', ${i})">×</button></span>`)
        .join("");
}

["teach", "learn"].forEach(type => {
    document.getElementById(`e-${type}-skill`).addEventListener("keydown", function (e) {
        if (e.key === "Enter") {
            e.preventDefault();
            addSkill(type);
        }
    });
});

document.getElementById("edit-form").addEventListener("submit", async function (e) {
    e.preventDefault();
    if (!profileData) return;

    const updatedPayload = {
        fullName: document.getElementById("e-name").value.trim(),
        bio: document.getElementById("e-bio").value.trim(),
        teach: teachDraft,
        teachLevel: document.getElementById("e-teach-level").value,
        learn: learnDraft,
        learnLevel: document.getElementById("e-learn-level").value
    };

    try {
        const res = await fetch(`/api/my-profile/${profileData.id}`, {
            method: "PUT",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(updatedPayload)
        });

        const data = await res.json();
        if (!res.ok) {
            throw new Error(data.error || "შენახვა ვერ მოხერხდა");
        }

        profileData = data.profile;
        renderProfile();
        openView();
        notify("ცვლილებები შეინახა.");
    } catch (err) {
        notify(err.message, true);
    }
});

async function initProfile() {
    const params = new URLSearchParams(window.location.search);
    const id = params.get("id");
    const endpoint = id ? `/api/my-profile?id=${encodeURIComponent(id)}` : "/api/my-profile";

    try {
        const res = await fetch(endpoint);
        const data = await res.json();
        if (!res.ok) {
            throw new Error(data.error || "პროფილი ვერ მოიძებნა");
        }

        profileData = data;
        renderProfile();
    } catch (err) {
        notify(err.message, true);
    }
}

initProfile();