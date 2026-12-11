// ჰოუმ ფეიჯის მისამართი (მაგ: "/home" ან "home.html")
const HOME_PAGE_URL = null;

// 1. კატეგორიები -> 2. კონკრეტული უნარები თითოეულ კატეგორიაში
const SKILLS_BY_CATEGORY = {
    "ენები": ["ინგლისური", "გერმანული", "ქართული", "ესპანური", "ფრანგული", "რუსული", "იტალიური"],
    "პროგრამირება და ტექნოლოგიები": ["Python", "SQL", "JavaScript", "HTML / CSS", "Power BI", "R", "Git", "Excel"],
    "დიზაინი და ხელოვნება": ["UI/UX დიზაინი", "Figma", "გრაფიკული დიზაინი", "ფოტოგრაფია", "ციფრული ხატვა", "ვიდეო მონტაჟი"],
    "ბიზნესი": ["მარკეტინგი", "პროექტის მართვა", "ფინანსური ანალიზი", "საჯარო გამოსვლები", "მეწარმეობა"],
    "მუსიკა": ["გიტარა", "ფორტეპიანო", "ვოკალი", "მუსიკის წარმოება"],
    "სპორტი და ფიტნესი": ["სირბილი / Jogging", "ფიტნესი", "იოგა", "ტაეკვონდო", "ცურვა"],
    "რეპეტიტორობა": ["მათემატიკა", "ფიზიკა", "ისტორია", "წერის უნარები"]
};

const teachSkills = [];
const learnSkills = [];

// პირველი ფილტრის (კატეგორიის) შეცვლისას განაახლებს მეორე ფილტრს (კონკრეტულ უნარს)
function updateSkillFilter(type) {
    const cat = document.getElementById(`${type}-cat`).value;
    const skillSelect = document.getElementById(`${type}-skill`);

    if (!cat) {
        skillSelect.innerHTML = `<option value="">ჯერ აირჩიე კატეგორია</option>`;
        skillSelect.disabled = true;
        return;
    }

    const skills = SKILLS_BY_CATEGORY[cat] || [];
    skillSelect.disabled = false;
    skillSelect.innerHTML =
        `<option value="">აირჩიე უნარი...</option>` +
        skills.map(skill => `<option value="${skill}">${skill}</option>`).join("");
}

function addSkill(type) {
    const cat = document.getElementById(`${type}-cat`).value;
    const skill = document.getElementById(`${type}-skill`).value;

    if (!cat || !skill) return;

    const list = type === "teach" ? teachSkills : learnSkills;
    const exists = list.some(item => item.category === cat && item.name === skill);

    if (!exists) {
        list.push({ category: cat, name: skill });
    }

    document.getElementById(`${type}-skill`).value = "";
    renderTags();
}

function removeSkill(type, index) {
    const list = type === "teach" ? teachSkills : learnSkills;
    list.splice(index, 1);
    renderTags();
}

function renderTags() {
    document.getElementById("teach-tags").innerHTML = teachSkills
        .map((s, i) => `<span class="tag">${s.category}: ${s.name} <button type="button" onclick="removeSkill('teach', ${i})">×</button></span>`)
        .join("");

    document.getElementById("learn-tags").innerHTML = learnSkills
        .map((s, i) => `<span class="tag">${s.category}: ${s.name} <button type="button" onclick="removeSkill('learn', ${i})">×</button></span>`)
        .join("");
}

document.getElementById("create-profile-form").addEventListener("submit", async function (e) {
    e.preventDefault();

    const profileData = {
        fullName: document.getElementById("full-name").value.trim(),
        bio: document.getElementById("bio").value.trim(),
        teach: teachSkills,
        teachLevel: document.getElementById("teach-level").value,
        learn: learnSkills,
        learnLevel: document.getElementById("learn-level").value
    };

    const statusBox = document.getElementById("status-box");
    statusBox.classList.remove("error");

    try {
        const res = await fetch("/api/create-profile", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify(profileData)
        });

        const data = await res.json();
        if (!res.ok) {
            throw new Error(data.error || "პროფილის შექმნა ვერ მოხერხდა");
        }

        if (HOME_PAGE_URL) {
            window.location.href = HOME_PAGE_URL;
        } else {
            statusBox.style.display = "block";
            statusBox.innerText = "პროფილი წარმატებით შეიქმნა.";
        }
    } catch (err) {
        statusBox.style.display = "block";
        statusBox.classList.add("error");
        statusBox.innerText = err.message;
    }
});