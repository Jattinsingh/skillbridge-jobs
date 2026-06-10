const sampleResume = `Frontend Developer with 3 years experience building responsive web apps.
Skills: HTML, CSS, JavaScript, React, TypeScript, Node.js, Express, MongoDB, SQL, Git, AWS.
Worked on dashboards, API integrations, authentication, and performance improvements.
Preferred location: Bangalore, Hyderabad, Pune. Expected salary: 14 LPA.`;

const state = {
  skills: [],
  experience: 0,
  jobs: [],
  jobCount: 0,
  bestScore: 0,
};

const resumeFile = document.querySelector("#resumeFile");
const resumeText = document.querySelector("#resumeText");
const analyzeBtn = document.querySelector("#analyzeBtn");
const sampleBtn = document.querySelector("#sampleBtn");
const locationFilter = document.querySelector("#locationFilter");
const salaryFilter = document.querySelector("#salaryFilter");
const salaryValue = document.querySelector("#salaryValue");
const remoteFilter = document.querySelector("#remoteFilter");
const skillTags = document.querySelector("#skillTags");
const skillCount = document.querySelector("#skillCount");
const jobCount = document.querySelector("#jobCount");
const bestScore = document.querySelector("#bestScore");
const experienceBadge = document.querySelector("#experienceBadge");
const jobsList = document.querySelector("#jobsList");
const resultSummary = document.querySelector("#resultSummary");

function formatSalary(amount) {
  if (amount === 0) return "Any";
  if (amount >= 100000) return `${(amount / 100000).toFixed(amount % 100000 === 0 ? 0 : 1)} LPA`;
  return new Intl.NumberFormat("en-IN", { style: "currency", currency: "INR", maximumFractionDigits: 0 }).format(amount);
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

function payload() {
  return {
    resume_text: resumeText.value,
    location: locationFilter.value,
    salary_min: Number(salaryFilter.value),
    remote_only: remoteFilter.checked,
  };
}

async function requestMatch() {
  if (window.location.protocol === "file:") {
    resultSummary.textContent = "Open the site through the Python server, not the HTML file.";
    jobsList.innerHTML = `<div class="job-card"><p class="empty-state">Run start_website.bat, then open http://127.0.0.1:8000</p></div>`;
    return;
  }

  analyzeBtn.disabled = true;
  analyzeBtn.textContent = "Analyzing...";

  try {
    const response = await fetch("/api/match", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload()),
    });

    if (!response.ok) {
      throw new Error(`Server returned ${response.status}`);
    }

    const data = await response.json();
    state.skills = data.profile.skills;
    state.experience = data.profile.experience;
    state.jobs = data.jobs;
    state.jobCount = data.jobCount;
    state.bestScore = data.bestScore;
    renderProfile();
    renderJobs();
  } catch (error) {
    resultSummary.textContent = "Python server is not running. Start app.py and try again.";
    jobsList.innerHTML = `<div class="job-card"><p class="empty-state">${escapeHtml(error.message)}</p></div>`;
  } finally {
    analyzeBtn.disabled = false;
    analyzeBtn.textContent = "Analyze Resume";
  }
}

function renderProfile() {
  skillCount.textContent = state.skills.length;
  jobCount.textContent = state.jobCount;
  experienceBadge.textContent = `${state.experience || 0} ${state.experience === 1 ? "year" : "years"}`;
  bestScore.textContent = `${state.bestScore || 0}%`;

  if (!state.skills.length) {
    skillTags.innerHTML = `<span class="empty-state">No skills detected yet. Add resume text and analyze again.</span>`;
    return;
  }

  skillTags.innerHTML = state.skills.map((skill) => `<span class="tag">${escapeHtml(skill)}</span>`).join("");
}

function renderJobs() {
  const ranked = state.jobs;
  resultSummary.textContent = ranked.length
    ? `${ranked.length} roles match your filters.`
    : "No jobs match these filters.";

  if (!ranked.length) {
    jobsList.innerHTML = `<div class="job-card"><p class="empty-state">Try a lower salary, any location, or disable remote-only filtering.</p></div>`;
    return;
  }

  jobsList.innerHTML = ranked.map((job) => {
    const salary = `${formatSalary(job.salaryMin)} - ${formatSalary(job.salaryMax)}`;
    const expText = job.experienceGap >= 0
      ? `${Math.abs(job.experienceGap)} years above requirement`
      : `${Math.abs(job.experienceGap)} years below requirement`;
    const matched = job.matchedSkills.length
      ? job.matchedSkills.slice(0, 6).map((skill) => `<span class="good">${escapeHtml(skill)}</span>`).join("")
      : `<span class="warn">add more matching skills</span>`;

    return `
      <article class="job-card">
        <div class="job-top">
          <div>
            <h3>${escapeHtml(job.title)}</h3>
            <p class="company">${escapeHtml(job.company)}</p>
          </div>
          <span class="score">${job.score}%</span>
        </div>
        <div class="job-meta">
          <span>${escapeHtml(job.location)}</span>
          <span>${job.remote ? "Remote available" : "Office role"}</span>
          <span>${salary}</span>
          <span>${job.experience}+ years</span>
        </div>
        <div class="reason-list" aria-label="Match reasons">
          ${matched}
          <span class="${job.experienceGap >= 0 ? "good" : "warn"}">${expText}</span>
        </div>
        <div class="apply-row">
          <span class="fit-note">${job.matchedSkills.length} of ${job.skills.length} required skills found</span>
          <button type="button">Save Job</button>
        </div>
      </article>
    `;
  }).join("");
}

async function loadJobMeta() {
  if (window.location.protocol === "file:") {
    resultSummary.textContent = "Run start_website.bat, then open http://127.0.0.1:8000";
    return;
  }

  try {
    const response = await fetch("/api/jobs");
    const data = await response.json();
    state.jobCount = data.jobCount;
    data.locations.forEach((location) => {
      const option = document.createElement("option");
      option.value = location;
      option.textContent = location;
      locationFilter.append(option);
    });
    renderProfile();
  } catch {
    resultSummary.textContent = "Start the Python server to load jobs.";
  }
}

resumeFile.addEventListener("change", async (event) => {
  const [file] = event.target.files;
  if (!file) return;
  const text = await file.text();
  resumeText.value = text.trim()
    ? text
    : `Could not read clear text from ${file.name}. Paste the resume text here for accurate matching.`;
  await requestMatch();
});

analyzeBtn.addEventListener("click", requestMatch);

sampleBtn.addEventListener("click", async () => {
  resumeText.value = sampleResume;
  await requestMatch();
});

[locationFilter, salaryFilter, remoteFilter].forEach((control) => {
  control.addEventListener("input", async () => {
    salaryValue.textContent = formatSalary(Number(salaryFilter.value));
    await requestMatch();
  });
});

salaryValue.textContent = formatSalary(Number(salaryFilter.value));
renderProfile();
loadJobMeta();
