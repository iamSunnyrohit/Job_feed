// Same cleaning rules as jobfeed/feed.py
const ALIASES = { "bangalore": "Bengaluru", "gurgaon": "Gurugram", "delhi": "New Delhi", "navi mumbai": "Mumbai" };
const squash = s => s.trim().replace(/\s+/g, " ");
const titleCase = s => s.toLowerCase().replace(/(^|[^a-z])([a-z])/g, (m, a, b) => a + b.toUpperCase());
const normalizeCity = c => { const s = squash(c); return ALIASES[s.toLowerCase()] || titleCase(s); };

function minYears(exp) {
  const e = exp.toLowerCase();
  if (e.includes("fresher") || e.includes("intern")) return 0;
  const m = e.match(/\d+/);
  return m ? parseInt(m[0], 10) : null;
}
const isFresher = j => { const y = minYears(j.experience); return y !== null && y <= 1; };

function dedupe(jobs) {
  const seen = new Set(), out = [];
  for (const j of jobs) {
    const k = [j.company, j.title, normalizeCity(j.city)].map(x => squash(x).toLowerCase()).join("|");
    if (!seen.has(k)) { seen.add(k); out.push(j); }
  }
  return out;
}
const fresherFeed = jobs => dedupe(jobs).filter(isFresher)
  .map(j => ({ ...j, city: normalizeCity(j.city) }))
  .sort((a, b) => b.posted_on.localeCompare(a.posted_on));

const $ = id => document.getElementById(id);
let feed = [], selectedCity = "";

function fmtDate(iso) {
  const d = new Date(iso + "T00:00:00");
  return d.toLocaleDateString("en-IN", { day: "numeric", month: "short", year: "numeric" });
}

function render() {
  const city = selectedCity, q = $("q").value.trim().toLowerCase();
  const rows = feed.filter(j => (!city || j.city === city) && (!q || j.title.toLowerCase().includes(q)));
  $("count").textContent = rows.length + (rows.length === 1 ? " job" : " jobs");
  const list = $("list"); list.replaceChildren();
  for (const j of rows) {
    const li = document.createElement("li"), a = document.createElement("a");
    a.href = j.url; a.target = "_blank"; a.rel = "noopener noreferrer";
    const add = (cls, text, parent = a) => { const el = document.createElement("div"); el.className = cls; el.textContent = text; parent.append(el); return el; };
    add("title", j.title); add("company", j.company);
    const meta = add("meta", "");
    for (const [cls, text] of [["chip", j.city], ["chip exp", j.experience], ["chip", "Posted " + fmtDate(j.posted_on)]]) {
      const s = document.createElement("span"); s.className = cls; s.textContent = text; meta.append(s);
    }
    li.append(a); list.append(li);
  }
  $("state").hidden = rows.length > 0;
  if (!rows.length) $("state").textContent = "No jobs match. Try another city or a shorter search.";
}

// City side drawer
function openDrawer() {
  $("drawer").classList.add("open"); $("overlay").classList.add("open");
  $("drawer").setAttribute("aria-hidden", "false"); $("cityBtn").setAttribute("aria-expanded", "true");
  document.body.style.overflow = "hidden";
  const active = $("cityList").querySelector('[aria-pressed="true"]');
  if (active) active.focus();
}
function closeDrawer(returnFocus = true) {
  $("drawer").classList.remove("open"); $("overlay").classList.remove("open");
  $("drawer").setAttribute("aria-hidden", "true"); $("cityBtn").setAttribute("aria-expanded", "false");
  document.body.style.overflow = "";
  if (returnFocus) $("cityBtn").focus();
}
function setCity(city) {
  selectedCity = city;
  $("cityLabel").textContent = city || "All cities";
  $("cityBtn").classList.toggle("filtered", !!city);
  $("cityList").querySelectorAll(".city-item").forEach(b => b.setAttribute("aria-pressed", String(b.dataset.city === city)));
  render();
  closeDrawer();
}
function buildCityList(counts) {
  const items = [["", "All cities", feed.length], ...Object.keys(counts).sort().map(c => [c, c, counts[c]])];
  const list = $("cityList"); list.replaceChildren();
  for (const [value, label, n] of items) {
    const li = document.createElement("li"), b = document.createElement("button");
    b.type = "button"; b.className = "city-item"; b.dataset.city = value;
    b.setAttribute("aria-pressed", String(value === selectedCity));
    const name = document.createElement("span"); name.textContent = label;
    const num = document.createElement("span"); num.className = "n"; num.textContent = n;
    b.append(name, num); b.addEventListener("click", () => setCity(value));
    li.append(b); list.append(li);
  }
}
$("cityBtn").addEventListener("click", openDrawer);
$("closeBtn").addEventListener("click", () => closeDrawer());
$("overlay").addEventListener("click", () => closeDrawer());
document.addEventListener("keydown", e => { if (e.key === "Escape" && $("drawer").classList.contains("open")) closeDrawer(); });

fetch("data/jobs.json")
  .then(r => { if (!r.ok) throw new Error(r.status); return r.json(); })
  .then(jobs => {
    feed = fresherFeed(jobs);
    const counts = {};
    feed.forEach(j => counts[j.city] = (counts[j.city] || 0) + 1);
    buildCityList(counts);
    $("q").addEventListener("input", render);
    render();
  })
  .catch(() => {
    $("count").textContent = "";
    $("state").hidden = false;
    $("state").textContent = "Could not load data/jobs.json. Serve this folder over http (python -m http.server) instead of opening the file directly.";
  });