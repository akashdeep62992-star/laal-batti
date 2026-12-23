const $ = (s) => document.querySelector(s);
const esc = (s) => String(s ?? "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
const LIGHT_NAME = { red: "Red", amber: "Amber", green: "Green", grey: "Grey" };

function signal(light) {
  return `<div class="signal" aria-label="${LIGHT_NAME[light] || ""} light"><i class="r ${light === "red" ? "on" : ""}"></i><i class="a ${light === "amber" ? "on" : ""}"></i><i class="g ${light === "green" ? "on" : ""}"></i></div>`;
}

function status(msg, err = false) {
  const el = $("#status");
  el.hidden = !msg;
  el.className = "status" + (err ? " err" : "");
  el.textContent = msg || "";
}

function commandRow(c) {
  return `<div class="cmd"><code>${esc(c)}</code><button type="button" data-copy="${esc(c)}">Copy</button></div>`;
}

function renderJob(j) {
  const found = j.found || {};
  const mine = new Set([...(j.hits || []).map((h) => h.file), ...(j.frame_hits || []).map((h) => h.file)]);
  const findings = (found.findings || []).slice(0, 12).map((f) => {
    const where = f.file ? `${f.file}${f.line ? ":" + f.line : ""}` : "";
    const cls = mine.has(f.file) ? "mine" : "";
    return `<li class="${cls}">[${esc(f.tool)}] ${esc(where)} ${f.test ? "· " + esc(f.test) : ""} ${f.message ? "· " + esc(f.message) : ""}${cls ? " ← you changed this" : ""}</li>`;
  }).join("");
  const ex = j.explain || {};
  const base = j.base_status === "success" ? "passing" : j.base_status === "failure" ? "failing" : "unknown";
  return `<article class="job ${j.light}">
    <h3>${esc(j.title)} <span class="pill ${j.light}">${esc(j.confidence)} confidence</span></h3>
    <div class="jobname">${esc(j.workflow)} › <a href="${esc(j.job_url)}" target="_blank" rel="noopener">${esc(j.job)}</a>
      ${found.step ? " · step: <code>" + esc(found.step.slice(0, 80)) + "</code>" : ""} · same job on base branch: <b>${base}</b>
      ${j.others && j.others.checked ? ` · red on <b>${j.others.failing} of ${j.others.checked}</b> other recent PRs` : ""}
      ${j.siblings && j.siblings.total > 1 ? ` · failed on <b>${j.siblings.failed} of ${j.siblings.total}</b> versions of this job` : ""}</div>
    <ul class="reasons">${(j.reasons || []).map((r) => `<li>${esc(r)}</li>`).join("")}</ul>
    <div class="explain">
      <p><b>What failed:</b> ${esc(ex.what)}</p>
      <p><b>Why:</b> ${esc(ex.why)}</p>
      <p><b>Fix:</b> ${esc(ex.fix)}</p>
      <p class="by">${ex.by === "ai" ? "Explained by AI (Adaption), checked against the log" : "Plain explanation from the rules"}</p>
      ${ex.note ? `<p class="note">${esc(ex.note)}</p>` : ""}
    </div>
    <h4>Next steps</h4>
    <ul>${(j.advice || []).map((a) => `<li>${esc(a)}</li>`).join("")}</ul>
    ${(j.commands || []).length ? `<h4>Run on your machine</h4>${j.commands.map(commandRow).join("")}` : ""}
    ${findings ? `<h4>What the log says</h4><ul class="findings">${findings}</ul>` : ""}
    ${found.excerpt ? `<details><summary>Log excerpt (failing step)</summary><pre class="log">${esc(found.excerpt)}</pre></details>` : ""}
  </article>`;
}

const OVERALL = {
  yours: ["red", "Fix needed in your change"],
  elsewhere: ["grey", "Unclear: fails in code you didn't touch"],
  rule: ["amber", "A project rule needs you"],
  unknown: ["grey", "Could not tell for sure"],
  flaky: ["green", "Probably not your fault: re-run first"],
  main: ["green", "Not your fault: already broken for everyone"],
  infra: ["green", "Not your fault: CI hiccup"],
  green: ["green", "No failing GitHub Actions jobs right now"],
  running: ["amber", "CI is still running, check again in a bit"],
};

function render(r) {
  const [light, head] = OVERALL[r.overall] || ["grey", r.overall];
  const others = (r.other_checks || []).map((c) => `<li><b>${esc(c.name)}</b>: ${esc(c.text)} ${c.url ? `<a href="${esc(c.url)}" target="_blank" rel="noopener">open</a>` : ""}</li>`).join("");
  $("#result").innerHTML = `
    <div class="summary">${signal(light)}<div>
      <h2>${esc(head)}</h2>
      <p><a href="${esc(r.url)}" target="_blank" rel="noopener">${esc(r.repo)}#${r.number}</a> · ${esc(r.title)} · ${r.changed_files.length} file(s) changed${r.replay ? " · replayed from a saved real failure" : ""}</p>
    </div></div>
    ${r.jobs.map(renderJob).join("")}
    ${r.more_jobs ? `<p class="small">${r.more_jobs} more failing job(s) not shown.</p>` : ""}
    ${others ? `<article class="job grey"><h3>Other failing checks (not GitHub Actions)</h3><ul>${others}</ul></article>` : ""}
    <details><summary>Files this PR changed (${r.changed_files.length})</summary><ul class="files">${r.changed_files.slice(0, 200).map((f) => `<li>${esc(f)}</li>`).join("")}</ul></details>`;
  $("#result").scrollIntoView({ behavior: "smooth", block: "start" });
}

async function run(fetcher, label) {
  $("#go").disabled = true;
  $("#result").innerHTML = "";
  status(label);
  try {
    const res = await fetcher();
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Something went wrong");
    status("");
    render(data);
  } catch (e) {
    status(e.message, true);
  } finally {
    $("#go").disabled = false;
  }
}

$("#form").addEventListener("submit", (e) => {
  e.preventDefault();
  const url = $("#url").value.trim();
  history.replaceState(null, "", "?pr=" + encodeURIComponent(url));
  run(() => fetch("/api/analyze", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ url }) }),
    "Reading the failing jobs and their logs… (10–30 s)");
});

document.addEventListener("click", (e) => {
  const b = e.target.closest("[data-copy]");
  if (b) { navigator.clipboard.writeText(b.dataset.copy); b.textContent = "Copied"; setTimeout(() => (b.textContent = "Copy"), 1200); }
  const s = e.target.closest("[data-sample]");
  if (s) run(() => fetch("/api/samples/" + s.dataset.sample), "Replaying a saved real failure…");
});

fetch("/api/samples").then((r) => r.json()).then((list) => {
  $("#samples").innerHTML = list.map((s) => `<button type="button" class="chip" data-sample="${esc(s.id)}" title="${esc(s.title)}"><b class="dot ${esc(s.light || "grey")}"></b>${esc(s.repo)}#${s.pr} · ${esc(s.job.slice(0, 28))}</button>`).join("");
});

const pre = new URLSearchParams(location.search).get("pr");
if (pre) { $("#url").value = pre; $("#form").requestSubmit(); }
