from fastapi import APIRouter
from fastapi.responses import HTMLResponse

router = APIRouter()


@router.get("/dashboard", response_class=HTMLResponse, include_in_schema=False)
async def dashboard_page() -> str:
    return """
<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>Freelance Hunter</title>
  <style>
    :root {
      color-scheme: light;
      --ink: #111827;
      --muted: #64748b;
      --soft: #f6f8fb;
      --panel: #ffffff;
      --line: #d8dee8;
      --line-strong: #aab4c3;
      --brand: #0f766e;
      --brand-deep: #134e4a;
      --accent: #2563eb;
      --warn: #b45309;
      --risk: #b42318;
      --good: #0a7f42;
      --shadow: 0 14px 38px rgba(15, 23, 42, 0.08);
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      background: #eef2f7;
      color: var(--ink);
      font-family: Inter, ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      letter-spacing: 0;
    }
    button, input, select { font: inherit; }
    a { color: inherit; }
    .shell {
      display: grid;
      grid-template-columns: 264px minmax(0, 1fr);
      min-height: 100vh;
    }
    .sidebar {
      background: #0b1720;
      color: #dbeafe;
      padding: 22px 18px;
      display: flex;
      flex-direction: column;
      gap: 22px;
    }
    .brand-block { display: grid; gap: 6px; padding: 4px 4px 12px; border-bottom: 1px solid rgba(219,234,254,0.16); }
    .brand-name { font-size: 22px; font-weight: 780; line-height: 1.1; }
    .brand-subtitle { color: #9fb3c8; font-size: 13px; line-height: 1.45; }
    .nav-group { display: grid; gap: 6px; }
    .nav-btn {
      min-height: 42px;
      display: flex;
      align-items: center;
      gap: 10px;
      border: 1px solid transparent;
      border-radius: 8px;
      padding: 0 11px;
      background: transparent;
      color: #cbd5e1;
      font-weight: 680;
      cursor: pointer;
      text-align: left;
    }
    .nav-btn svg { width: 18px; height: 18px; flex: 0 0 auto; }
    .nav-btn.active, .nav-btn:hover {
      background: rgba(255,255,255,0.08);
      border-color: rgba(255,255,255,0.12);
      color: #ffffff;
    }
    .status-rail {
      margin-top: auto;
      border: 1px solid rgba(219,234,254,0.16);
      border-radius: 8px;
      padding: 12px;
      display: grid;
      gap: 9px;
      color: #cbd5e1;
      background: rgba(255,255,255,0.04);
    }
    .status-line { display: flex; justify-content: space-between; gap: 10px; font-size: 13px; }
    .dot { width: 9px; height: 9px; border-radius: 50%; background: var(--good); display: inline-block; margin-right: 7px; }
    .workspace { min-width: 0; display: flex; flex-direction: column; }
    .topbar {
      min-height: 72px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 18px;
      padding: 16px 24px;
      background: rgba(255,255,255,0.88);
      backdrop-filter: blur(14px);
      border-bottom: 1px solid var(--line);
      position: sticky;
      top: 0;
      z-index: 3;
    }
    .page-title { display: grid; gap: 3px; }
    h1 { margin: 0; font-size: 22px; line-height: 1.2; letter-spacing: 0; }
    .page-title span { color: var(--muted); font-size: 13px; }
    .login-strip { display: flex; gap: 8px; flex-wrap: wrap; justify-content: flex-end; }
    input, select {
      min-height: 38px;
      border: 1px solid var(--line);
      border-radius: 7px;
      padding: 0 10px;
      background: #ffffff;
      color: var(--ink);
      max-width: 100%;
    }
    .btn {
      min-height: 38px;
      border: 1px solid var(--line);
      border-radius: 7px;
      background: #ffffff;
      color: var(--ink);
      padding: 0 12px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      gap: 8px;
      font-weight: 740;
      cursor: pointer;
      white-space: nowrap;
    }
    .btn svg { width: 17px; height: 17px; }
    .btn.primary { background: var(--brand); border-color: var(--brand); color: #ffffff; }
    .btn.secondary { background: #e8f3f1; border-color: #cfe2de; color: var(--brand-deep); }
    .content { padding: 22px 24px 32px; display: grid; gap: 18px; }
    section { display: none; }
    section.active { display: grid; gap: 18px; }
    .hero {
      display: grid;
      grid-template-columns: minmax(280px, 1.35fr) minmax(280px, 0.65fr);
      align-items: stretch;
      gap: 14px;
    }
    .command-panel {
      background:
        linear-gradient(135deg, rgba(15,118,110,0.12), rgba(37,99,235,0.08)),
        var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      padding: 20px;
      display: grid;
      gap: 16px;
      min-height: 236px;
    }
    .command-panel h2 { margin: 0; font-size: 28px; line-height: 1.14; letter-spacing: 0; }
    .command-panel p { margin: 0; color: #475569; max-width: 780px; line-height: 1.55; }
    .searchbar {
      display: grid;
      grid-template-columns: minmax(180px, 1fr) auto;
      gap: 10px;
      align-items: center;
      max-width: 740px;
    }
    .searchbar input { min-height: 46px; font-size: 15px; }
    .searchbar .btn { min-height: 46px; }
    .signal-panel {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: var(--shadow);
      padding: 16px;
      display: grid;
      gap: 12px;
    }
    .signal-row { display: flex; justify-content: space-between; gap: 10px; border-bottom: 1px solid var(--line); padding-bottom: 10px; }
    .signal-row:last-child { border-bottom: 0; padding-bottom: 0; }
    .signal-label { color: var(--muted); font-size: 12px; font-weight: 760; text-transform: uppercase; }
    .signal-value { font-size: 22px; font-weight: 800; }
    .metric-grid { display: grid; grid-template-columns: repeat(4, minmax(150px, 1fr)); gap: 12px; }
    .metric, .panel {
      background: var(--panel);
      border: 1px solid var(--line);
      border-radius: 8px;
      box-shadow: 0 8px 28px rgba(15, 23, 42, 0.05);
    }
    .metric { min-height: 96px; padding: 14px; display: grid; gap: 8px; align-content: start; }
    .metric-label { color: var(--muted); font-size: 12px; font-weight: 760; text-transform: uppercase; }
    .metric-value { font-size: 27px; font-weight: 820; }
    .panel { overflow: hidden; }
    .panel-head {
      min-height: 58px;
      padding: 13px 16px;
      display: flex;
      align-items: center;
      justify-content: space-between;
      gap: 12px;
      border-bottom: 1px solid var(--line);
      background: #fbfcfe;
    }
    .panel-title { display: grid; gap: 2px; }
    .panel-title strong { font-size: 16px; }
    .panel-title span { color: var(--muted); font-size: 13px; }
    .result-list { display: grid; }
    .job-row {
      display: grid;
      grid-template-columns: minmax(0, 1fr) 150px 120px;
      gap: 16px;
      padding: 16px;
      border-bottom: 1px solid var(--line);
      background: #ffffff;
    }
    .job-row:last-child { border-bottom: 0; }
    .job-title { font-weight: 790; font-size: 16px; line-height: 1.35; color: #0f172a; text-decoration: none; }
    .job-title:hover { color: var(--accent); text-decoration: underline; }
    .job-desc { margin: 7px 0 10px; color: #475569; line-height: 1.5; font-size: 14px; }
    .chips { display: flex; gap: 6px; flex-wrap: wrap; }
    .chip {
      min-height: 24px;
      display: inline-flex;
      align-items: center;
      padding: 0 8px;
      border-radius: 999px;
      border: 1px solid #d7e4ef;
      background: #f4f8fb;
      color: #365166;
      font-size: 12px;
      font-weight: 680;
    }
    .budget, .scorebox { display: grid; gap: 6px; align-content: start; }
    .budget strong, .scorebox strong { font-size: 15px; }
    .muted { color: var(--muted); }
    .score-pill {
      width: 74px;
      min-height: 34px;
      display: inline-flex;
      align-items: center;
      justify-content: center;
      border-radius: 999px;
      background: #e8f3f1;
      color: var(--brand-deep);
      font-weight: 850;
    }
    .risk { color: var(--risk); font-weight: 760; font-size: 13px; }
    .empty {
      padding: 30px 16px;
      text-align: center;
      color: var(--muted);
      display: grid;
      gap: 8px;
      justify-items: center;
    }
    .empty strong { color: var(--ink); }
    .warning {
      margin: 0 16px 16px;
      border: 1px solid #f0c98e;
      background: #fff7ed;
      color: #7c2d12;
      border-radius: 8px;
      padding: 11px 12px;
      font-size: 14px;
      line-height: 1.45;
      display: none;
    }
    .split { display: grid; grid-template-columns: 1fr 1fr; gap: 12px; }
    table { width: 100%; border-collapse: collapse; }
    th, td { padding: 12px 14px; text-align: left; border-bottom: 1px solid var(--line); font-size: 14px; vertical-align: top; }
    th { background: #fbfcfe; color: var(--muted); text-transform: uppercase; font-size: 12px; font-weight: 800; }
    tr:last-child td { border-bottom: 0; }
    textarea { width: 100%; min-height: 140px; border: 1px solid var(--line); border-radius: 7px; padding: 10px; resize: vertical; }
    @media (max-width: 980px) {
      .shell { grid-template-columns: 1fr; }
      .sidebar { position: static; }
      .nav-group { grid-template-columns: repeat(5, minmax(120px, 1fr)); overflow-x: auto; }
      .hero, .split { grid-template-columns: 1fr; }
      .metric-grid { grid-template-columns: repeat(2, minmax(140px, 1fr)); }
      .job-row { grid-template-columns: 1fr; }
    }
    @media (max-width: 640px) {
      .topbar { align-items: stretch; flex-direction: column; }
      .content { padding: 16px; }
      .metric-grid { grid-template-columns: 1fr; }
      .searchbar { grid-template-columns: 1fr; }
      .nav-group { grid-template-columns: 1fr 1fr; }
      .command-panel h2 { font-size: 23px; }
    }
  </style>
</head>
<body>
  <div class="shell">
    <aside class="sidebar">
      <div class="brand-block">
        <div class="brand-name">Freelance Hunter</div>
        <div class="brand-subtitle">Opportunity discovery, scoring, and alerting for high-signal freelance work.</div>
      </div>
      <nav class="nav-group" aria-label="Primary">
        <button class="nav-btn active" onclick="tab('command')">""" + _icon("radar") + """Command</button>
        <button class="nav-btn" onclick="tab('jobs')">""" + _icon("list") + """Jobs</button>
        <button class="nav-btn" onclick="tab('saved')">""" + _icon("bookmark") + """Saved</button>
        <button class="nav-btn" onclick="tab('analytics')">""" + _icon("chart") + """Analytics</button>
        <button class="nav-btn" onclick="tab('settings')">""" + _icon("sliders") + """Settings</button>
      </nav>
      <div class="status-rail">
        <div class="status-line"><span><span class="dot"></span>API</span><strong id="apiStatus">checking</strong></div>
        <div class="status-line"><span>Upwork search</span><strong id="upworkStatus">idle</strong></div>
        <div class="status-line"><span>Mode</span><strong>live scan</strong></div>
      </div>
    </aside>
    <div class="workspace">
      <header class="topbar">
        <div class="page-title">
          <h1>Acquisition Console</h1>
          <span>Find, score, and triage freelance opportunities before they reach Telegram.</span>
        </div>
        <div class="login-strip">
          <input id="email" type="email" autocomplete="username" aria-label="Email" placeholder="admin email" />
          <input id="password" type="password" autocomplete="current-password" aria-label="Password" placeholder="password" />
          <button class="btn primary" onclick="login()">""" + _icon("lock") + """Sign in</button>
        </div>
      </header>
      <main class="content">
        <section id="command" class="active">
          <div class="hero">
            <div class="command-panel">
              <div>
                <h2>Live Upwork search for content writer roles</h2>
                <p>Run a conservative public Upwork search, normalize opportunities, apply scam heuristics, and score relevance locally before any AI spend.</p>
              </div>
              <div class="searchbar">
                <input id="liveQuery" value="content writer" aria-label="Live Upwork search query" />
                <button class="btn primary" onclick="runUpworkSearch()">""" + _icon("search") + """Search Upwork</button>
              </div>
              <div class="chips">
                <span class="chip">Upwork</span>
                <span class="chip">content writer</span>
                <span class="chip">local scoring</span>
                <span class="chip">spam filter</span>
              </div>
            </div>
            <div class="signal-panel">
              <div class="signal-row"><div><div class="signal-label">Live results</div><div id="liveCount" class="signal-value">0</div></div></div>
              <div class="signal-row"><div><div class="signal-label">Average score</div><div id="liveAverage" class="signal-value">0.0</div></div></div>
              <div class="signal-row"><div><div class="signal-label">Last search</div><div id="lastSearch" class="signal-value">never</div></div></div>
            </div>
          </div>
          <div class="metric-grid">
            <div class="metric"><div class="metric-label">Jobs Today</div><div id="jobsToday" class="metric-value">0</div></div>
            <div class="metric"><div class="metric-label">Average Stored Score</div><div id="averageScore" class="metric-value">0.0</div></div>
            <div class="metric"><div class="metric-label">Alerts Today</div><div id="alertsToday" class="metric-value">0</div></div>
            <div class="metric"><div class="metric-label">Connected Platforms</div><div id="platformCount" class="metric-value">3</div></div>
          </div>
          <div class="panel">
            <div class="panel-head">
              <div class="panel-title">
                <strong>Upwork content writer results</strong>
                <span id="sourceLine">Waiting for search</span>
              </div>
              <button class="btn secondary" onclick="runUpworkSearch()">""" + _icon("refresh") + """Refresh</button>
            </div>
            <div id="liveWarning" class="warning"></div>
            <div id="liveResults" class="result-list">
              <div class="empty"><strong>Preparing search</strong><span>Results will appear here automatically.</span></div>
            </div>
          </div>
        </section>
        <section id="jobs">
          <div class="panel">
            <div class="panel-head">
              <div class="panel-title"><strong>Stored Jobs</strong><span>Authenticated database view</span></div>
              <div class="login-strip">
                <select id="platform"><option value="">All platforms</option><option>upwork</option><option>fiverr</option><option>linkedin</option></select>
                <input id="minScore" type="number" min="0" max="100" placeholder="Min score" />
                <button class="btn primary" onclick="loadJobs()">""" + _icon("refresh") + """Refresh</button>
              </div>
            </div>
            <table><thead><tr><th>Platform</th><th>Title</th><th>Budget</th><th>Score</th><th>Risk</th><th>Action</th></tr></thead><tbody id="jobsBody"></tbody></table>
          </div>
        </section>
        <section id="saved">
          <div class="panel">
            <div class="panel-head"><div class="panel-title"><strong>Saved Jobs</strong><span>Roles marked for follow-up</span></div></div>
            <table><thead><tr><th>Platform</th><th>Title</th><th>Status</th><th>Score</th></tr></thead><tbody id="savedBody"></tbody></table>
          </div>
        </section>
        <section id="analytics">
          <div id="platformBreakdown" class="split"></div>
        </section>
        <section id="settings">
          <div class="split">
            <div class="panel">
              <div class="panel-head"><div class="panel-title"><strong>Keywords</strong><span>Comma-separated targeting terms</span></div></div>
              <div style="padding:16px"><textarea id="keywords"></textarea></div>
            </div>
            <div class="panel">
              <div class="panel-head"><div class="panel-title"><strong>Alert Rules</strong><span>Default filtering thresholds</span></div></div>
              <div style="padding:16px; display:grid; gap:12px">
                <label>Minimum budget <input id="settingsMinBudget" type="number" min="0" value="75" /></label>
                <label>Minimum alert score <input id="settingsMinScore" type="number" min="0" max="100" value="70" /></label>
                <button class="btn primary" onclick="saveSettings()">""" + _icon("save") + """Save Settings</button>
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  </div>
  <script>
    let token = localStorage.getItem("fh_token") || "";
    const headers = () => token ? {"Authorization": `Bearer ${token}`, "Content-Type":"application/json"} : {"Content-Type":"application/json"};
    const esc = (value) => String(value ?? "").replace(/[&<>"']/g, (m) => ({"&":"&amp;","<":"&lt;",">":"&gt;","\\"":"&quot;","'":"&#039;"}[m]));
    function tab(id) {
      document.querySelectorAll("section").forEach(s => s.classList.toggle("active", s.id === id));
      document.querySelectorAll(".nav-btn").forEach(b => b.classList.toggle("active", b.textContent.toLowerCase().includes(id === "command" ? "command" : id)));
      if (id === "jobs") loadJobs();
      if (id === "saved") loadSaved();
      if (id === "analytics") loadMetrics();
      if (id === "settings") loadSettings();
    }
    async function login() {
      const res = await fetch("/api/auth/login", {method:"POST", headers:headers(), body:JSON.stringify({email:email.value,password:password.value})});
      if (!res.ok) { alert("Sign in failed"); return; }
      token = (await res.json()).access_token;
      localStorage.setItem("fh_token", token);
      await Promise.all([loadMetrics(), loadJobs()]);
    }
    async function checkHealth() {
      try {
        const res = await fetch("/health");
        apiStatus.textContent = res.ok ? "online" : "degraded";
      } catch {
        apiStatus.textContent = "offline";
      }
    }
    async function runUpworkSearch() {
      const query = liveQuery.value.trim() || "content writer";
      upworkStatus.textContent = "searching";
      liveWarning.style.display = "none";
      liveResults.innerHTML = `<div class="empty"><strong>Searching Upwork</strong><span>Fetching and scoring public results for ${esc(query)}.</span></div>`;
      try {
        const res = await fetch(`/api/discovery/upwork/search?query=${encodeURIComponent(query)}&limit=12`);
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Upwork search failed");
        renderLiveResults(data);
        upworkStatus.textContent = "ready";
      } catch (error) {
        upworkStatus.textContent = "error";
        liveCount.textContent = "0";
        liveAverage.textContent = "0.0";
        liveResults.innerHTML = `<div class="empty"><strong>Search unavailable</strong><span>${esc(error.message)}</span></div>`;
      }
    }
    function renderLiveResults(data) {
      liveCount.textContent = data.count;
      const avg = data.results.length ? data.results.reduce((sum, item) => sum + Number(item.local_score || 0), 0) / data.results.length : 0;
      liveAverage.textContent = avg.toFixed(1);
      lastSearch.textContent = new Date(data.searched_at).toLocaleTimeString([], {hour:"2-digit", minute:"2-digit"});
      sourceLine.innerHTML = `<a href="${esc(data.source)}" target="_blank" rel="noreferrer">Source search</a> · ${esc(data.query)}`;
      if (data.warning) {
        liveWarning.textContent = data.warning;
        liveWarning.style.display = "block";
      }
      if (!data.results.length) {
        liveResults.innerHTML = `<div class="empty"><strong>No parseable roles returned</strong><span>Try refreshing or narrowing the query.</span></div>`;
        return;
      }
      liveResults.innerHTML = data.results.map(job => `
        <article class="job-row">
          <div>
            <a class="job-title" href="${esc(job.url)}" target="_blank" rel="noreferrer">${esc(job.title)}</a>
            <p class="job-desc">${esc(job.description).slice(0, 280)}${job.description.length > 280 ? "..." : ""}</p>
            <div class="chips">
              <span class="chip">${esc(job.platform)}</span>
              <span class="chip">${esc(job.status)}</span>
              ${(job.skills || []).slice(0, 5).map(skill => `<span class="chip">${esc(skill)}</span>`).join("")}
            </div>
          </div>
          <div class="budget">
            <span class="muted">Budget</span>
            <strong>${job.budget ? `${Number(job.budget).toLocaleString()} ${esc(job.currency || "USD")}` : "Not listed"}</strong>
            <span class="muted">${job.proposal_count === null ? "Proposals unknown" : `${job.proposal_count} proposals`}</span>
          </div>
          <div class="scorebox">
            <span class="muted">Local score</span>
            <span class="score-pill">${Number(job.local_score || 0).toFixed(0)}</span>
            <span class="risk">Risk ${Number(job.scam_score || 0).toFixed(0)}</span>
          </div>
        </article>
      `).join("");
    }
    async function loadMetrics() {
      const res = await fetch("/api/dashboard/metrics", {headers:headers()});
      if (!res.ok) return;
      const data = await res.json();
      jobsToday.textContent = data.jobs_found_today;
      averageScore.textContent = Number(data.average_score).toFixed(1);
      alertsToday.textContent = data.alerted_today;
      platformCount.textContent = Object.keys(data.platform_breakdown).length;
      platformBreakdown.innerHTML = Object.entries(data.platform_breakdown).map(([k,v]) => `<div class="metric"><div class="metric-label">${esc(k)}</div><div class="metric-value">${v}</div></div>`).join("");
    }
    async function loadJobs() {
      const params = new URLSearchParams();
      if (platform.value) params.set("platform", platform.value);
      if (minScore.value) params.set("min_score", minScore.value);
      const res = await fetch(`/api/jobs?${params.toString()}`, {headers:headers()});
      if (!res.ok) return;
      const jobs = await res.json();
      jobsBody.innerHTML = jobs.map(row).join("");
    }
    async function loadSaved() {
      const res = await fetch("/api/jobs?status=saved", {headers:headers()});
      if (!res.ok) return;
      const jobs = await res.json();
      savedBody.innerHTML = jobs.map(j => `<tr><td>${esc(j.platform)}</td><td>${esc(j.title)}</td><td>${esc(j.status)}</td><td>${Number(j.local_score).toFixed(1)}</td></tr>`).join("");
    }
    function row(j) {
      return `<tr><td>${esc(j.platform)}</td><td><a href="${esc(j.url)}" target="_blank" rel="noreferrer">${esc(j.title)}</a><div class="muted">${esc(j.category || "")}</div></td><td>${j.budget || "Not listed"} ${esc(j.currency || "")}</td><td>${Number(j.local_score).toFixed(1)}</td><td>${Number(j.scam_score).toFixed(1)}</td><td><button class="btn" onclick="saveJob('${j.id}')">Save</button></td></tr>`;
    }
    async function saveJob(id) { await fetch(`/api/jobs/${id}/save`, {method:"POST", headers:headers()}); await loadJobs(); }
    async function loadSettings() {
      const res = await fetch("/api/settings", {headers:headers()});
      if (!res.ok) return;
      const s = await res.json();
      keywords.value = s.keywords.join(", ");
      settingsMinBudget.value = s.min_budget;
      settingsMinScore.value = s.min_alert_score;
    }
    async function saveSettings() {
      await fetch("/api/settings", {method:"PUT", headers:headers(), body:JSON.stringify({
        keywords: keywords.value.split(",").map(x => x.trim()).filter(Boolean),
        min_budget: Number(settingsMinBudget.value),
        platforms: [],
        telegram_enabled: true,
        min_alert_score: Number(settingsMinScore.value)
      })});
    }
    checkHealth();
    runUpworkSearch();
    if (token) loadMetrics();
  </script>
</body>
</html>
"""


def _icon(name: str) -> str:
    icons = {
        "radar": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M12 12 19 5"/><path d="M20 12a8 8 0 1 1-8-8"/><path d="M16 12a4 4 0 1 1-4-4"/></svg>',
        "list": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M8 6h13"/><path d="M8 12h13"/><path d="M8 18h13"/><path d="M3 6h.01"/><path d="M3 12h.01"/><path d="M3 18h.01"/></svg>',
        "bookmark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21 12 17 5 21V5a2 2 0 0 1 2-2h10a2 2 0 0 1 2 2z"/></svg>',
        "chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M3 3v18h18"/><path d="m19 9-5 5-4-4-3 3"/></svg>',
        "sliders": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M4 21v-7"/><path d="M4 10V3"/><path d="M12 21v-9"/><path d="M12 8V3"/><path d="M20 21v-5"/><path d="M20 12V3"/><path d="M2 14h4"/><path d="M10 8h4"/><path d="M18 16h4"/></svg>',
        "lock": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect width="18" height="11" x="3" y="11" rx="2"/><path d="M7 11V7a5 5 0 0 1 10 0v4"/></svg>',
        "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>',
        "refresh": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M21 12a9 9 0 0 1-15 6.7L3 16"/><path d="M3 12a9 9 0 0 1 15-6.7L21 8"/><path d="M3 21v-5h5"/><path d="M21 3v5h-5"/></svg>',
        "save": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M19 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h11l5 5v11a2 2 0 0 1-2 2Z"/><path d="M17 21v-8H7v8"/><path d="M7 3v5h8"/></svg>',
    }
    return icons[name]
