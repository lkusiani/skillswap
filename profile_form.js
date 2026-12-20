// ფუნქცია: არჩეული კატეგორიის მიხედვით ავსებს „უნარის“ ჩამოსაშლელ მენიუს
function populateSkills(skillSelect, category, selectedSkill = "") {
    skillSelect.innerHTML = ""; // ჯერ ასუფთავებს ძველ ვარიანტებს

    const defaultOpt = document.createElement("option");
    defaultOpt.value = "";
    defaultOpt.textContent = "აირჩიეთ უნარი...";
    skillSelect.appendChild(defaultOpt);

    // იღებს ამ კატეგორიის უნარებს CATEGORIES ობიექტიდან (ან ცარიელ სიას)
    const items = CATEGORIES[category] || [];
    items.forEach(item => {
        const opt = document.createElement("option");
        opt.value = item;
        opt.textContent = item;
        if (item === selectedSkill) opt.selected = true; // რედაქტირებისას ძველ უნარს აირჩევს
        skillSelect.appendChild(opt);
    });
}

// ფუნქცია: ამატებს ერთ ახალ რიგს [კატეგორია] [უნარი] [დონე] [×]
// prefix არის 'teach' ან 'learn'; data არის შენახული მონაცემი (თუ რედაქტირებაა)
function addSkillRow(prefix, data = null) {
    const container = document.getElementById(prefix + "-list"); // პოულობს teach-list ან learn-list
    const row = document.createElement("div");
    row.className = "skill-row"; // CSS-ში აწყობს 4 სვეტად

    // 1. კატეგორიის ჩამოსაშლელი მენიუ
    const catSelect = document.createElement("select");
    catSelect.name = prefix + "_category"; // Python წაიკითხავს როგორც teach_category / learn_category
    const catDefault = document.createElement("option");
    catDefault.value = "";
    catDefault.textContent = "კატეგორია...";
    catSelect.appendChild(catDefault);
    Object.keys(CATEGORIES).forEach(cat => {
        const opt = document.createElement("option");
        opt.value = cat;
        opt.textContent = cat;
        if (data && data.category === cat) opt.selected = true;
        catSelect.appendChild(opt);
    });

    // 2. კონკრეტული უნარის ჩამოსაშლელი მენიუ
    const skillSelect = document.createElement("select");
    skillSelect.name = prefix + "_skill"; // Python წაიკითხავს როგორც teach_skill / learn_skill
    populateSkills(skillSelect, data ? data.category : "", data ? data.skill : "");

    // როცა კატეგორია შეიცვლება, ავტომატურად განახლდეს უნარების სია
    catSelect.addEventListener("change", () => {
        populateSkills(skillSelect, catSelect.value);
    });

    // 3. დონის ჩამოსაშლელი მენიუ (დამწყები, საშუალო, მაღალი)
    const levelSelect = document.createElement("select");
    levelSelect.name = prefix + "_level"; // Python წაიკითხავს როგორც teach_level / learn_level
    LEVELS.forEach(lvl => {
        const opt = document.createElement("option");
        opt.value = lvl;
        opt.textContent = lvl;
        if (data && data.level === lvl) opt.selected = true;
        levelSelect.appendChild(opt);
    });

    // 4. წაშლის ღილაკი (×)
    const removeBtn = document.createElement("button");
    removeBtn.type = "button"; // აუცილებელია, რომ დაჭერისას მთელი ფორმა არ გაიგზავნოს
    removeBtn.className = "btn-remove";
    removeBtn.textContent = "×";
    removeBtn.title = "წაშლა";
    removeBtn.addEventListener("click", () => row.remove()); // დაჭერისას შლის მთელ რიგს

    // ოთხივე ელემენტს ვსვამთ რიგში, რიგს კი — კონტეინერში
    row.appendChild(catSelect);
    row.appendChild(skillSelect);
    row.appendChild(levelSelect);
    row.appendChild(removeBtn);
    container.appendChild(row);
}

// გვერდის გახსნისას საწყისი მონაცემების ჩატვირთვა:
// თუ უკვე აქვს შენახული უნარები -> აჩვენებს მათ; თუ არა -> ამატებს 1 ცარიელ რიგს
if (EXISTING_TEACH.length > 0) {
    EXISTING_TEACH.forEach(item => addSkillRow("teach", item));
} else {
    addSkillRow("teach");
}

if (EXISTING_LEARN.length > 0) {
    EXISTING_LEARN.forEach(item => addSkillRow("learn", item));
} else {
    addSkillRow("learn");
}
