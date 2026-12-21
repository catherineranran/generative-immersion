/* Overview research landscape of generative immersion. Renders papers.json; no build step. */
(function () {
  "use strict";
  const NA = "n/a";
  const css = getComputedStyle(document.body);
  const STRANDS = ["vr", "gen", "app", "bridge"];
  const STRAND_LABEL = { vr: "Immersive VR", gen: "Generative AI", app: "Applications", bridge: "Bridges" };
  const col = (s) => css.getPropertyValue("--" + s).trim();
  let COLORS = {};
  const refreshColors = () => { STRANDS.forEach((s) => (COLORS[s] = getComputedStyle(document.body).getPropertyValue("--" + s).trim())); };

  // Cluster centres in a 1000 × 700 world: immersive VR top left, generative AI top right,
  // bridges in the middle, applications along the bottom.
  const CENTER = {
    presence: [110, 80], vhuman: [330, 90], vrtool: [150, 270],
    eca: [700, 120], llmagent: [900, 50], scene: [850, 330], voice: [990, 210], video: [640, 270],
    stimval: [420, 250], silicon: [560, 400], ethics: [370, 400],
    convo: [100, 560], therapy: [270, 630], edu: [440, 600], healthtrain: [610, 640], social: [770, 560], crimlegal: [930, 620], culture: [930, 430],
  };

  // MILES_START: milestones per strand, [paper id, who, what]; every id is a key paper checked against Crossref
  const MILES = {
    vr: [
      ["S9437981", "Slater & Wilbur", "immersion is a property of the technology; presence is the person's response to it"],
      ["S13343372", "Loomis et al.", "immersive virtual environments proposed as a basic research tool for psychology"],
      ["S11352123", "Blascovich et al.", "immersive virtual environment technology as a methodological tool for social psychology"],
      ["S13893029", "Yee & Bailenson", "the Proteus effect: behaviour follows the appearance of one's avatar"],
      ["S6521266", "Slater", "place illusion and plausibility lead people to respond realistically in virtual environments"],
      ["S6794675", "Parsons", "virtual reality eases the tension between ecological validity and experimental control"],
      ["S3709983", "Pan & Hamilton", "why and how to use virtual reality to study social interaction"],
    ],
    gen: [
      ["S8920648", "Cassell et al.", "animated conversation: agents with generated speech, intonation and gesture"],
      ["S11087454", "DeVault et al.", "SimSensei: a fully automatic virtual human interviewer"],
      ["S54482423", "Karras et al.", "StyleGAN: a style-based generator of photorealistic faces"],
      ["S245335280", "Rombach et al.", "latent diffusion models for high-resolution image synthesis"],
      ["S258040990", "Park et al.", "generative agents: language-model characters with memory, planning and reflection"],
      ["S259267917", "Kerbl et al.", "3D Gaussian splatting renders captured scenes in real time"],
      ["S255440307", "Chen et al.", "VALL-E: zero-shot speech synthesis in the voice of a short sample"],
    ],
    app: [
      ["S9363366", "Slater et al.", "a virtual reprise of Milgram's obedience experiments"],
      ["S10654906", "Powers & Emmelkamp", "meta-analysis of virtual reality exposure therapy for anxiety disorders"],
      ["S11773776", "Peck et al.", "embodying a black avatar reduces implicit racial bias"],
      ["S29253783", "van Gelder et al.", "virtual reality as a research tool for criminology"],
      ["S19546992", "Craig et al.", "AVATAR therapy: a randomised trial of dialogue with an avatar of the voice"],
      ["S149414879", "Makransky et al.", "immersive VR in a science lab simulation: more presence, less learning"],
      ["S270812417", "Holderried et al.", "a language-model simulated patient with automated feedback for history taking"],
    ],
  };
  // MILES_END

  let DATA, P, BYID, THEMES, THEME, filtered = [], selected = null;
  const state = { strands: new Set(STRANDS), theme: "", ptype: "", y0: 1960, y1: 2026, key: true, q: "", sortK: "year", sortDir: -1, page: 0, view: "clusters", links: "sel" };
  const PAGE = 50;
  const $ = (s) => document.querySelector(s);
  const esc = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));
  const fmt = (n) => (n == null ? NA : n.toLocaleString("en-US"));

  fetch("papers.json?v=" + Date.now().toString().slice(0, 7)).then((r) => r.json()).then(init).catch((e) => { $("#lede").textContent = "Could not load papers.json (" + e + ")."; });

  function init(d) {
    DATA = d; P = d.papers; THEMES = d.meta.themes; THEME = {};
    THEMES.forEach((t) => (THEME[t.id] = t));
    BYID = new Map(P.map((p) => [p.id, p]));
    refreshColors();
    // cited-by lists
    P.forEach((p) => (p.citedBy = []));
    P.forEach((p) => p.refs.forEach((r) => { const q = BYID.get(r); if (q) q.citedBy.push(p.id); }));
    P.forEach((p) => { p._s = (p.title + " " + (p.authors_full || p.authors) + " " + p.journal + " " + p.findings + " " + (p.doi || "")).toLowerCase(); });

    const n = P.length, cl = P.filter((p) => p.era === "classic").length, key = P.filter((p) => p.key).length;
    const byS = (s) => P.filter((p) => p.strand === s).length;
    const links = P.reduce((a, p) => a + p.refs.length, 0);
    $("#stats").innerHTML = [["Papers", fmt(n), `${fmt(n - cl)} since 2018`], ["Key literature", fmt(key), "checked against Crossref"],
      ["Citation links", fmt(links), "between papers in the map"], ["Updated", d.meta.updated, "weekly"]]
      .map(([a, b, c]) => `<div class="adv-stat"><span>${a}</span><b>${b}</b><small>${c}</small></div>`).join("");
    $("#lede").innerHTML = `${fmt(n)} papers: ${fmt(cl)} classics (before 2018) and ${fmt(n - cl)} recent papers (2018–2026), ${key} flagged as key literature. ` +
      `${fmt(byS("vr"))} are about immersive VR as a research tool, ${fmt(byS("gen"))} about generative AI that builds situations, ${fmt(byS("app"))} about applications and ${fmt(byS("bridge"))} about methods, validity and ethics. Search, filter, and click any paper for its findings and DOI.`;
    $("#eyebrow").textContent = `Overview research landscape · updated ${d.meta.updated}`;
    $("#source").textContent = `Sources: ${d.meta.source}.`;

    loadSel();
    buildStory(); buildTrend(); buildNew(); buildMap(); buildControls(); buildSelection();
        const hash = location.hash.match(/^#p=(\w+)/); if (hash && BYID.get(hash[1])) openPanel(BYID.get(hash[1]));
  }

  // ---------------------------------------------------------------- story
  function buildStory() {
    document.querySelectorAll(".miles").forEach((ol) => {
      ol.innerHTML = (MILES[ol.dataset.strand] || []).map(([id, who, what]) => {
        const p = BYID.get(id); if (!p) return "";
        return `<li><span class="y">${p.year}</span><button data-id="${id}"><b>${esc(who)}</b> <span class="what">${esc(what)}</span></button></li>`;
      }).join("");
    });
    document.querySelectorAll(".miles button").forEach((b) => b.addEventListener("click", () => openPanel(BYID.get(b.dataset.id))));
  }

  function buildTrend() {
    const el = $("#trend"); el.innerHTML = "";
    const W = 1100, H = 230, m = { l: 40, r: 190, t: 10, b: 26 };
    const years = d3.range(1990, 2027);
    const series = STRANDS.map((s) => ({ s, v: years.map((y) => P.filter((p) => p.strand === s && p.year === y).length) }));
    const x = d3.scaleLinear().domain([1990, 2026]).range([m.l, W - m.r]);
    const y = d3.scaleLinear().domain([0, d3.max(series, (d) => d3.max(d.v))]).nice().range([H - m.b, m.t]);
    const svg = d3.select(el).append("svg").attr("viewBox", `0 0 ${W} ${H}`);
    svg.append("g").attr("class", "grid").selectAll("line").data(y.ticks(4)).join("line").attr("x1", m.l).attr("x2", W - m.r).attr("y1", y).attr("y2", y);
    svg.append("g").attr("transform", `translate(0,${H - m.b})`).call(d3.axisBottom(x).ticks(12).tickFormat(d3.format("d")).tickSizeOuter(0));
    svg.append("g").attr("transform", `translate(${m.l},0)`).call(d3.axisLeft(y).ticks(4).tickSize(0)).select(".domain").remove();
    const line = d3.line().x((d, i) => x(years[i])).y((d) => y(d)).curve(d3.curveMonotoneX);
    series.forEach((d) => {
      svg.append("path").attr("d", line(d.v)).attr("fill", "none").attr("stroke", COLORS[d.s]).attr("stroke-width", 2);
    });
    // direct labels at line ends, nudged apart
    const ends = series.map((d) => ({ s: d.s, y: y(d.v[d.v.length - 1]) })).sort((a, b) => a.y - b.y);
    for (let i = 1; i < ends.length; i++) if (ends[i].y - ends[i - 1].y < 14) ends[i].y = ends[i - 1].y + 14;
    ends.forEach((e) => {
      svg.append("circle").attr("cx", W - m.r + 8).attr("cy", e.y).attr("r", 4).attr("fill", COLORS[e.s]);
      svg.append("text").attr("x", W - m.r + 16).attr("y", e.y + 4).text(STRAND_LABEL[e.s]);
    });
    svg.append("text").attr("x", m.l).attr("y", H - 4).attr("class", "note").text("");
    // hover
    const hover = svg.append("g").style("display", "none");
    hover.append("line").attr("y1", m.t).attr("y2", H - m.b).attr("stroke", "currentColor").attr("opacity", .25);
    const ht = hover.append("text").attr("y", m.t + 10);
    svg.append("rect").attr("x", m.l).attr("y", m.t).attr("width", W - m.l - m.r).attr("height", H - m.t - m.b).attr("fill", "transparent")
      .on("mousemove", (ev) => {
        const [mx] = d3.pointer(ev); const yr = Math.round(x.invert(mx)); const i = yr - 1990; if (i < 0 || i >= years.length) return;
        hover.style("display", null).attr("transform", `translate(${x(yr)},0)`);
        ht.attr("x", x(yr) > W - 300 ? -170 : 6).text(`${yr}: ` + series.map((d) => `${STRAND_LABEL[d.s].split(" ")[0]} ${d.v[i]}`).join(" · "));
      }).on("mouseleave", () => hover.style("display", "none"));
  }

  function buildNew() {
    const fresh = DATA.meta.updated !== DATA.meta.baseline ? P.filter((p) => p.added === DATA.meta.updated) : [];
    let list, note;
    if (fresh.length) {
      list = fresh.sort((a, b) => (b.date || "").localeCompare(a.date || ""));
      note = `${fresh.length} papers added in the update of ${DATA.meta.updated}${fresh.length > 24 ? "; the 24 most recent are listed here" : ""}.`;
    } else {
      list = P.filter((p) => p.date).sort((a, b) => b.date.localeCompare(a.date)).slice(0, 12);
      note = `This is the first build (${DATA.meta.baseline}), so every paper is new; shown here are the most recently published ones. Once a weekly update has added papers, this lists the papers that update added.`;
    }
    $("#new-sub").textContent = note;
    $("#newlist").innerHTML = list.slice(0, 24).map((p) => `<li class="${p.strand}"><button data-id="${p.id}">${esc(p.title)}</button><span class="meta">${esc(p.authors)} · ${esc(p.date || p.year)} · ${esc(THEME[p.theme].label)}</span></li>`).join("");
    document.querySelectorAll("#newlist button").forEach((b) => b.addEventListener("click", () => openPanel(BYID.get(b.dataset.id))));
  }

  // ------------------------------------------------------------- controls
  function buildControls() {
    $("#strandchips").innerHTML = STRANDS.map((s) => `<button class="ov-chip" data-s="${s}" aria-pressed="true"><span class="dot" style="background:var(--${s})"></span>${STRAND_LABEL[s]}</button>`).join("");
    document.querySelectorAll("#strandchips .ov-chip").forEach((b) => b.addEventListener("click", () => {
      const s = b.dataset.s; state.strands.has(s) ? state.strands.delete(s) : state.strands.add(s);
      if (!state.strands.size) STRANDS.forEach((x) => state.strands.add(x));
      document.querySelectorAll("#strandchips .ov-chip").forEach((c) => c.setAttribute("aria-pressed", state.strands.has(c.dataset.s)));
      apply();
    }));
    const groups = { vr: "Immersive VR as a research tool", gen: "Generative AI that builds situations", app: "Applications", bridge: "Bridges: methods, validity & ethics" };
    $("#theme").innerHTML = '<option value="">All themes</option>' + Object.keys(groups).map((g) => `<optgroup label="${groups[g]}">` +
      THEMES.filter((t) => t.strand === g).map((t) => `<option value="${t.id}">${esc(t.label)} (${P.filter((p) => p.theme === t.id).length})</option>`).join("") + "</optgroup>").join("");
    const types = [...new Set(P.map((p) => p.type))].sort();
    $("#ptype").innerHTML = '<option value="">All types</option>' + types.map((t) => `<option>${esc(t)}</option>`).join("");
    const minY = d3.min(P, (p) => p.year || 2026), maxY = Math.max(2026, d3.max(P, (p) => p.year || 0));
    $("#y0").value = state.y0 = minY; $("#y1").value = state.y1 = maxY; $("#y1").max = $("#y0").max = maxY;
    const on = (sel, ev, fn) => $(sel).addEventListener(ev, fn);
    on("#theme", "change", (e) => { state.theme = e.target.value; apply(); });
    on("#ptype", "change", (e) => { state.ptype = e.target.value; apply(); });
    on("#y0", "change", (e) => { state.y0 = +e.target.value || minY; apply(); });
    on("#y1", "change", (e) => { state.y1 = +e.target.value || maxY; apply(); });
    const setScope = (k) => {
      state.key = k; $("#scope-key").setAttribute("aria-pressed", k); $("#scope-all").setAttribute("aria-pressed", !k);
      $("#scope-note").textContent = k ? "The curated core: founding works, major reviews and the most-cited recent work in each theme. Switch to all papers for the full map." : "Every relevant paper found. Faded dots are outside your filters.";
      apply();
    };
    $("#n-key").textContent = "(" + P.filter((p) => p.key).length + ")"; $("#n-all").textContent = "(" + fmt(P.length) + ")";
    on("#scope-key", "click", () => setScope(true)); on("#scope-all", "click", () => setScope(false));
    setScope(true);
    let t; on("#q", "input", (e) => { clearTimeout(t); t = setTimeout(() => { state.q = e.target.value.trim().toLowerCase(); apply(); }, 150); });
    on("#reset", "click", () => {
      Object.assign(state, { theme: "", ptype: "", y0: minY, y1: maxY, q: "", page: 0 }); STRANDS.forEach((s) => state.strands.add(s));
      $("#theme").value = ""; $("#ptype").value = ""; $("#y0").value = minY; $("#y1").value = maxY; $("#q").value = "";
      document.querySelectorAll("#strandchips .ov-chip").forEach((c) => c.setAttribute("aria-pressed", "true")); apply();
    });
    document.querySelectorAll("[data-view]").forEach((b) => b.addEventListener("click", () => {
      state.view = b.dataset.view; document.querySelectorAll("[data-view]").forEach((c) => c.setAttribute("aria-pressed", c === b)); relayout();
    }));
    on("#links", "change", (e) => { state.links = e.target.value; draw(); });
    $("#legend").innerHTML = STRANDS.map((s) => `<span><i style="background:var(--${s})"></i>${STRAND_LABEL[s]}</span>`).join("");
    document.querySelectorAll("#tbl th[data-k] button").forEach((b) => b.addEventListener("click", () => {
      const k = b.parentElement.dataset.k;
      if (state.sortK === k) state.sortDir *= -1; else { state.sortK = k; state.sortDir = (k === "year" || k === "cites" || k === "key") ? -1 : 1; }
      document.querySelectorAll("#tbl th[data-k]").forEach((th) => th.removeAttribute("aria-sort"));
      b.parentElement.setAttribute("aria-sort", state.sortDir < 0 ? "descending" : "ascending");
      renderTable();
    }));
    on("#prev", "click", () => { if (state.page > 0) { state.page--; renderTable(); } });
    on("#next", "click", () => { if ((state.page + 1) * PAGE < filtered.length) { state.page++; renderTable(); } });
    on("#pclose", "click", closePanel);
    document.addEventListener("keydown", (e) => { if (e.key === "Escape") closePanel(); });
  }

  function match(p) {
    return state.strands.has(p.strand) && (!state.theme || p.theme === state.theme) && (!state.ptype || p.type === state.ptype) &&
      (p.year == null || (p.year >= state.y0 && p.year <= state.y1)) && (!state.key || p.key) && (!state.q || p._s.includes(state.q));
  }
  function apply() {
    P.forEach((p) => (p._on = match(p)));
    filtered = P.filter((p) => p._on); state.page = 0;
    $("#count").textContent = `${fmt(filtered.length)} of ${fmt(P.length)} papers`;
    const td = state.theme && THEME[state.theme].desc;
    $("#theme-desc").hidden = !td; $("#theme-desc").textContent = td ? `${THEME[state.theme].label}: ${td}` : "";
    renderTable(); draw();
    $("#sel-shown").textContent = `Select all shown (${fmt(filtered.length)})`;
  }

  // ------------------------------------------------------------------ map
  let canvas, ctx, nodes, transform = d3.zoomIdentity, quad, hover = null, Wpx = 0, Hpx = 0, DPR = 1, sim;
  const R = (p) => 2.2 + Math.min(16, Math.sqrt(p.cites || 0) * 0.32);
  function buildMap() {
    canvas = $("#map"); ctx = canvas.getContext("2d");
    nodes = P.map((p) => { const c = CENTER[p.theme] || [500, 350]; return { p, x: c[0] + (Math.random() - .5) * 40, y: c[1] + (Math.random() - .5) * 40, r: R(p) }; });
    P.forEach((p, i) => (p._n = nodes[i]));
    resize(); window.addEventListener("resize", () => { resize(); draw(); });
    sim = d3.forceSimulation(nodes).alphaDecay(0.03).velocityDecay(0.35)
      .force("collide", d3.forceCollide((d) => d.r + 0.8).iterations(2)).stop();
    relayout(true);
    const zoom = d3.zoom().scaleExtent([0.4, 12]).on("zoom", (e) => { transform = e.transform; draw(); });
    d3.select(canvas).call(zoom).on("dblclick.zoom", null);
    canvas.addEventListener("mousemove", (e) => { const n = pick(e); if (n !== hover) { hover = n; draw(); } tip(e, n); });
    canvas.addEventListener("mouseleave", () => { hover = null; tip(null); draw(); });
    canvas.addEventListener("click", (e) => { const n = pick(e); if (n) openPanel(n.p); });
  }
  function resize() {
    DPR = window.devicePixelRatio || 1; const b = canvas.getBoundingClientRect(); Wpx = b.width; Hpx = b.height;
    canvas.width = Wpx * DPR; canvas.height = Hpx * DPR;
  }
  function worldFit() { // scale world (1040 × 720) into the canvas
    const s = Math.min(Wpx / 1060, Hpx / 740); return { s, ox: (Wpx - 1040 * s) / 2 + 10 * s, oy: (Hpx - 720 * s) / 2 + 10 * s };
  }
  const TL = { x0: 250, x1: 1030 };
  function yearX(y) { const yy = Math.max(1990, y || 1990); return TL.x0 + (yy - 1990) / (2026 - 1990) * (TL.x1 - TL.x0); }
  const ROWS = () => THEMES.map((t) => t.id);
  function rowY(theme) { const r = ROWS(); return 20 + (r.indexOf(theme) + 0.5) * (680 / r.length); }
  function relayout(first) {
    if (state.view === "clusters") {
      sim.force("x", d3.forceX((d) => (CENTER[d.p.theme] || [500])[0]).strength(0.09))
        .force("y", d3.forceY((d) => (CENTER[d.p.theme] || [0, 350])[1]).strength(0.09))
        .force("collide", d3.forceCollide((d) => d.r + 0.8).iterations(2));
    } else {
      nodes.forEach((n) => (n.rT = Math.max(1.6, n.r * 0.55)));
      sim.force("x", d3.forceX((d) => yearX(d.p.year)).strength(0.6))
        .force("y", d3.forceY((d) => rowY(d.p.theme)).strength(0.25))
        .force("collide", d3.forceCollide((d) => d.rT + 0.4).iterations(2));
    }
    sim.alpha(1);
    for (let i = 0; i < (first ? 260 : 200); i++) sim.tick();
    quad = d3.quadtree(nodes, (d) => d.x, (d) => d.y);
    draw();
  }
  function toScreen(x, y) { const f = worldFit(); return transform.apply([f.ox + x * f.s, f.oy + y * f.s]); }
  function pick(e) {
    const b = canvas.getBoundingClientRect(); const [sx, sy] = transform.invert([e.clientX - b.left, e.clientY - b.top]); const f = worldFit();
    const wx = (sx - f.ox) / f.s, wy = (sy - f.oy) / f.s;
    let best = null, bd = 1e9;
    quad.visit((q, x0, y0, x1, y1) => {
      if (!q.length) { let d = q; do { const n = d.data; if (n.p._on) { const dist = Math.hypot(n.x - wx, n.y - wy) - rad(n); if (dist < bd) { bd = dist; best = n; } } } while ((d = d.next)); }
      return x0 > wx + 20 || x1 < wx - 20 || y0 > wy + 20 || y1 < wy - 20;
    });
    return bd < 4 / (worldFit().s * transform.k) + 2 ? best : null;
  }
  const rad = (n) => (state.view === "clusters" ? n.r : n.rT);
  function tip(e, n) {
    const t = $("#tip"); if (!e || !n) { t.hidden = true; return; }
    const b = canvas.getBoundingClientRect();
    t.innerHTML = `<b>${esc(n.p.title)}</b><span>${esc(n.p.authors)} (${n.p.year || NA}) · ${esc(THEME[n.p.theme].label)} · cited ${fmt(n.p.cites)}</span>`;
    t.hidden = false; let x = e.clientX - b.left + 14, y = e.clientY - b.top + 14;
    if (x > Wpx - 350) x -= 360; if (y > Hpx - 80) y -= 90; t.style.left = x + "px"; t.style.top = y + "px";
  }
  function draw() {
    if (!ctx || !nodes) return;
    const f = worldFit(), k = transform.k;
    ctx.setTransform(DPR, 0, 0, DPR, 0, 0); ctx.clearRect(0, 0, Wpx, Hpx);
    ctx.save(); ctx.translate(transform.x, transform.y); ctx.scale(k, k); ctx.translate(f.ox, f.oy); ctx.scale(f.s, f.s);
    const fg = getComputedStyle(document.body).getPropertyValue("--fg").trim();
    const muted = getComputedStyle(document.body).getPropertyValue("--muted").trim();
    const surf = getComputedStyle(document.body).getPropertyValue("--surface").trim();
    // timeline axes
    if (state.view === "timeline") {
      ctx.font = "11px " + css.getPropertyValue("--mono"); ctx.fillStyle = muted; ctx.strokeStyle = muted; ctx.globalAlpha = .25; ctx.lineWidth = 1 / (f.s * k);
      for (let y = 1990; y <= 2025; y += 5) { const x = yearX(y); ctx.beginPath(); ctx.moveTo(x, 10); ctx.lineTo(x, 700); ctx.stroke(); }
      ctx.globalAlpha = 1;
      for (let y = 1995; y <= 2025; y += 5) ctx.fillText(String(y), yearX(y) - 12, 712);
      ctx.fillText("≤1990", yearX(1990) - 14, 712);
    }
    // links
    const linkset = [];
    if (state.links === "all") P.forEach((p) => p._on && p.refs.forEach((r) => { const q = BYID.get(r); if (q && q._on) linkset.push([p, q, 0.05]); }));
    else if (state.links === "key") P.forEach((p) => p.key && p._on && p.refs.forEach((r) => { const q = BYID.get(r); if (q && q.key && q._on) linkset.push([p, q, 0.45]); }));
    const focus = selected || (hover && hover.p);
    if (focus) { focus.refs.forEach((r) => { const q = BYID.get(r); if (q) linkset.push([focus, q, 0.7]); }); focus.citedBy.forEach((r) => { const q = BYID.get(r); if (q) linkset.push([q, focus, 0.7]); }); }
    ctx.lineWidth = 0.6 / (f.s * Math.sqrt(k));
    linkset.forEach(([a, b, al]) => { ctx.globalAlpha = al; ctx.strokeStyle = (al > 0.5) ? fg : muted; ctx.beginPath(); ctx.moveTo(a._n.x, a._n.y); ctx.lineTo(b._n.x, b._n.y); ctx.stroke(); });
    ctx.globalAlpha = 1;
    const linked = new Set(); if (focus) { focus.refs.forEach((r) => linked.add(r)); focus.citedBy.forEach((r) => linked.add(r)); }
    // nodes: faded first
    const ordered = nodes.slice().sort((a, b) => (a.p._on - b.p._on) || (a.p.key - b.p.key));
    for (const n of ordered) {
      const p = n.p, r = rad(n);
      ctx.globalAlpha = p._on ? (focus && !linked.has(p.id) && p !== focus ? 0.35 : 0.88) : 0.07;
      ctx.beginPath(); ctx.arc(n.x, n.y, r, 0, 6.2832); ctx.fillStyle = COLORS[p.strand]; ctx.fill();
      ctx.lineWidth = 0.6 / (f.s * Math.sqrt(k)); ctx.strokeStyle = surf; ctx.stroke();
      if (p.key && p._on) { ctx.globalAlpha = 1; ctx.lineWidth = 1.6 / (f.s * Math.sqrt(k)); ctx.strokeStyle = fg; ctx.beginPath(); ctx.arc(n.x, n.y, r + 1.6, 0, 6.2832); ctx.stroke(); }
    }
    ctx.globalAlpha = 1;
    // selected for export: pink check ring with a small check badge
    SEL.forEach((id) => {
      const p = BYID.get(id); if (!p) return; const n = p._n, r = rad(n), u = 1 / (f.s * Math.sqrt(k));
      ctx.globalAlpha = p._on ? 1 : 0.35; ctx.strokeStyle = SEL_COLOR; ctx.lineWidth = 2.4 * u;
      ctx.beginPath(); ctx.arc(n.x, n.y, r + 3.4 * u + 1, 0, 6.2832); ctx.stroke();
      const bx = n.x + (r + 2) * 0.72, by = n.y - (r + 2) * 0.72, br = 4.2 * u;
      ctx.beginPath(); ctx.arc(bx, by, br, 0, 6.2832); ctx.fillStyle = SEL_COLOR; ctx.fill();
      ctx.strokeStyle = "#fff"; ctx.lineWidth = 1.3 * u; ctx.beginPath();
      ctx.moveTo(bx - br * 0.5, by); ctx.lineTo(bx - br * 0.12, by + br * 0.4); ctx.lineTo(bx + br * 0.52, by - br * 0.38); ctx.stroke();
    });
    ctx.globalAlpha = 1;
    if (focus) { const n = focus._n; ctx.lineWidth = 2.2 / (f.s * k); ctx.strokeStyle = fg; ctx.beginPath(); ctx.arc(n.x, n.y, rad(n) + 3, 0, 6.2832); ctx.stroke(); }
    // theme labels
    const fs = 12.5 / (f.s * Math.min(k, 3));
    ctx.font = `650 ${fs}px ` + css.getPropertyValue("--sans"); ctx.textAlign = state.view === "clusters" ? "center" : "left";
    ctx.lineJoin = "round";
    THEMES.forEach((t) => {
      const cnt = filtered.filter((p) => p.theme === t.id).length;
      let x, y;
      if (state.view === "clusters") { const c = CENTER[t.id]; const ns = nodes.filter((n) => n.p.theme === t.id); if (!ns.length) return; x = c[0]; y = d3.min(ns, (n) => n.y) - 6 / f.s; }
      else { x = 2; y = rowY(t.id) + 4; }
      const label = (state.view === "clusters" ? t.label.split(":")[0] : t.label.split(":")[0].slice(0, 30)) + ` (${cnt})`;
      ctx.lineWidth = 3.5 / (f.s * Math.min(k, 3)); ctx.strokeStyle = surf; ctx.strokeText(label, x, y);
      ctx.fillStyle = COLORS[t.strand]; ctx.globalAlpha = (state.theme && state.theme !== t.id) ? 0.35 : 1; ctx.fillText(label, x, y); ctx.globalAlpha = 1;
    });
    ctx.restore();
  }

  // ---------------------------------------------------------------- table
  const naCell = (v) => (v == null || v === NA ? '<span class="na">n/a</span>' : esc(v));
  function renderTable() {
    const k = state.sortK, d = state.sortDir;
    filtered.sort((a, b) => {
      let x = a[k], y = b[k];
      if (k === "theme") { x = THEME[a.theme].label; y = THEME[b.theme].label; }
      if (k === "authors") { x = a.author_sort || a.authors; y = b.author_sort || b.authors; }
      if (x == null || x === NA) return 1; if (y == null || y === NA) return -1;
      if (typeof x === "string") return x.localeCompare(y) * d;
      return ((x > y) - (x < y)) * d || (b.cites || 0) - (a.cites || 0);
    });
    const rows = filtered.slice(state.page * PAGE, (state.page + 1) * PAGE);
    $("#tbl tbody").innerHTML = rows.map((p) => `<tr data-id="${p.id}"${SEL.has(p.id) ? ' class="is-sel"' : ""}>
      <td class="sel"><label class="selbox"><input type="checkbox" data-id="${p.id}"${SEL.has(p.id) ? " checked" : ""}><span class="sr-only">Select for export: ${esc(p.title)}</span></label></td>
      <td class="num">${p.year || NA}</td><td>${esc(p.authors)}</td><td class="ttl">${esc(p.title)}</td><td class="jr">${naCell(p.journal)}</td>
      <td>${naCell(p.discipline)}</td><td>${naCell(p.type)}</td><td class="mt">${naCell(p.method)}</td><td>${naCell(p.sample)}</td>
      <td class="fnd">${naCell(p.findings)}</td><td><span class="tag"><i style="background:var(--${p.strand})"></i>${esc(THEME[p.theme].label)}</span></td>
      <td class="num">${fmt(p.cites)}</td><td>${p.key ? '<span class="keyb">KEY</span>' : ""}</td>
      <td class="lnk">${p.url ? `<a href="${esc(p.url)}" target="_blank" rel="noopener">${p.doi ? "DOI" : "Link"}</a>` : ""}${p.zotero ? `<a href="zotero://select/library/items/${p.zotero}">Zotero</a>` : ""}</td></tr>`).join("") ||
      '<tr><td colspan="14" class="na">No papers match these filters.</td></tr>';
    document.querySelectorAll("#tbl tbody tr[data-id]").forEach((tr) => tr.addEventListener("click", (e) => { if (e.target.tagName !== "A" && !e.target.closest("td.sel")) openPanel(BYID.get(tr.dataset.id)); }));
    document.querySelectorAll("#tbl tbody td.sel input").forEach((cb) => cb.addEventListener("change", () => setSel(cb.dataset.id, cb.checked)));
    const pages = Math.max(1, Math.ceil(filtered.length / PAGE));
    $("#pageinfo").textContent = `Page ${state.page + 1} of ${pages}`;
    $("#prev").disabled = state.page === 0; $("#next").disabled = state.page + 1 >= pages;
  }

  // ------------------------------------------------------------ selection
  // Papers picked for export to AI agents. Kept in localStorage by paper id; ids that are no longer in
  // papers.json (after a weekly update) are dropped silently. Exports use only fields stored in papers.json.
  const SEL_KEY = "gi-ov-selection-v1", SEL_COLOR = "#db2777";
  const PAGE_URL = (document.querySelector('link[rel="canonical"]') || {}).href || location.href.split("#")[0];
  let SEL = new Set(), BIBKEY = new Map(), msgT;
  function loadSel() {
    let ids = [];
    try { ids = JSON.parse(localStorage.getItem(SEL_KEY) || "[]"); } catch (e) { ids = []; }
    SEL = new Set((Array.isArray(ids) ? ids : []).filter((id) => BYID.has(id)));
    saveSel();
  }
  function saveSel() { try { localStorage.setItem(SEL_KEY, JSON.stringify([...SEL])); } catch (e) { /* private mode: selection lasts for this visit */ } }
  function setSel(id, on) { if (on) SEL.add(id); else SEL.delete(id); selChanged(); }
  function selChanged(say) {
    saveSel();
    const n = SEL.size, txt = n + (n === 1 ? " paper" : " papers") + " selected";
    $("#selbar").hidden = !n; document.body.classList.toggle("has-sel", n > 0);
    $("#sel-n").textContent = n + " selected";
    $("#sel-clear2").disabled = !n;
    $("#sel-live").textContent = say == null ? txt : say;
    document.querySelectorAll("#tbl tbody td.sel input").forEach((cb) => { cb.checked = SEL.has(cb.dataset.id); cb.closest("tr").classList.toggle("is-sel", cb.checked); });
    const ps = $("#p-sel"); if (ps) ps.checked = SEL.has(ps.dataset.id);
    draw();
  }
  function flash(t) { const m = $("#sel-msg"); m.textContent = t; $("#sel-live").textContent = t; clearTimeout(msgT); msgT = setTimeout(() => (m.textContent = ""), 3500); }
  function buildSelection() {
    // stable BibTeX keys over the whole map: surname + year + first title word, a/b/c by id on a clash
    const base = (p) => {
      const first = String(p.authors_full || p.authors || "").split(",")[0].replace(/et al\.?/i, "").trim().split(/\s+/).pop() || "";
      const word = (String(p.title || "").normalize("NFD").replace(/[^\w\s]/g, "").split(/\s+/).find((w) => w.length > 3 && !/^(the|and|with|from|into|that|this|what|when|does|towards?)$/i.test(w)) || "");
      const a = (first.normalize("NFD").replace(/[^A-Za-z]/g, "").toLowerCase() || "anon");
      return a + (p.year || "nd") + word.replace(/[^A-Za-z0-9]/g, "").toLowerCase();
    };
    const groups = new Map();
    P.slice().sort((a, b) => (a.id < b.id ? -1 : 1)).forEach((p) => { const b = base(p); if (!groups.has(b)) groups.set(b, []); groups.get(b).push(p); });
    groups.forEach((ps, b) => ps.forEach((p, i) => BIBKEY.set(p.id, ps.length > 1 ? b + "abcdefghijklmnopqrstuvwxyz"[i % 26] + (i >= 26 ? Math.floor(i / 26) : "") : b)));

    $("#sel-shown").addEventListener("click", () => { const before = SEL.size; filtered.forEach((p) => SEL.add(p.id)); selChanged(`Added ${SEL.size - before} papers; ${SEL.size} selected`); });
    const clear = () => { SEL.clear(); selChanged("Selection cleared"); };
    $("#sel-clear").addEventListener("click", clear); $("#sel-clear2").addEventListener("click", clear);
    $("#sel-copy").addEventListener("click", copyMd);
    $("#sel-md").addEventListener("click", () => download(stamp() + ".md", toMd(), "text/markdown"));
    $("#sel-json").addEventListener("click", () => download(stamp() + ".json", toJson(), "application/json"));
    $("#sel-bib").addEventListener("click", () => download(stamp() + ".bib", toBib(), "application/x-bibtex"));
    selChanged("");
  }
  const today = () => { const d = new Date(); return d.getFullYear() + "-" + String(d.getMonth() + 1).padStart(2, "0") + "-" + String(d.getDate()).padStart(2, "0"); };
  const stamp = () => `generative-immersion-papers-${today()}-${SEL.size}`;
  const selPapers = () => [...SEL].map((id) => BYID.get(id)).filter(Boolean);
  const plural = (n) => n + (n === 1 ? " paper" : " papers");
  const v = (x) => (x == null || x === "" ? NA : String(x));
  function toMd() {
    const ps = selPapers();
    const head = `# Selected papers: ${document.title}\n\nSource: ${document.title} (${PAGE_URL}), exported ${today()}, ${plural(ps.length)}. ` +
      `Findings are sentences copied verbatim from each paper's abstract; "n/a" means the abstract does not state it (or no abstract was available). ` +
      `Strand, theme, type, method and sample are the map's coding; citation counts are from Semantic Scholar (paper ids starting with S) or OpenAlex (W).\n`;
    const body = ps.map((p, i) => {
      const ref = `${v(p.authors_full || p.authors)} (${v(p.year)}). ${v(p.title)}. *${v(p.journal)}*. ${p.doi ? "https://doi.org/" + p.doi : (p.url || "no DOI")}`;
      const meta = `Strand: ${STRAND_LABEL[p.strand] || v(p.strand)} · Theme: ${THEME[p.theme] ? THEME[p.theme].label : v(p.theme)} · Type: ${v(p.type)} · Method: ${v(p.method)} · Sample: ${v(p.sample)} · Key literature: ${p.key ? "yes" : "no"} · Cited by: ${p.cites == null ? NA : p.cites}`;
      let out = `${i + 1}. ${ref}\n   - ${meta}\n   - Findings (verbatim from the abstract): ${v(p.findings)}`;
      if (p.summary && p.summary !== NA) out += `\n   - From the abstract: ${p.summary}`;
      return out;
    }).join("\n\n");
    return head + "\n" + body + "\n";
  }
  function toJson() {
    const ps = selPapers().map((p) => { const o = {}; Object.keys(p).forEach((k) => { if (k[0] !== "_" && k !== "citedBy") o[k] = p[k]; }); return o; });
    return JSON.stringify({ meta: { title: document.title, url: PAGE_URL, exported: today(), count: ps.length,
      note: "Findings are sentences copied verbatim from each paper's abstract; \"n/a\" means the abstract does not state it.", data_updated: DATA.meta.updated }, papers: ps }, null, 2) + "\n";
  }
  function toBib() {
    const tex = (x) => String(x).replace(/&amp;/g, "&").replace(/\\/g, "\\textbackslash{}").replace(/([&%$#_{}])/g, "\\$1");
    return selPapers().map((p) => {
      const conf = /proceed|conference|symposium|workshop/i.test(p.journal || "");
      const f = [["title", `{${tex(p.title)}}`], ["author", tex((p.authors_full || p.authors || "").split(/,\s*/).filter(Boolean).map((x) => x.replace(/\s+et al\.?$/, " and others")).join(" and "))]];
      if (p.journal && p.journal !== NA) f.push([conf ? "booktitle" : "journal", tex(p.journal)]);
      f.push(["year", p.year || "n.d."]);
      if (p.doi) f.push(["doi", p.doi]); if (p.url) f.push(["url", p.url]);
      return `@${conf ? "inproceedings" : "article"}{${BIBKEY.get(p.id)},\n` + f.map(([k, x]) => `  ${k} = {${x}}`).join(",\n") + "\n}";
    }).join("\n\n") + "\n";
  }
  function download(name, text, type) {
    const a = document.createElement("a"); a.href = URL.createObjectURL(new Blob([text], { type: type + ";charset=utf-8" }));
    a.download = name; document.body.appendChild(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(a.href), 2000);
    flash(`Downloaded ${plural(SEL.size)} (${name.split(".").pop()})`);
  }
  function copyMd() {
    const text = toMd(), n = SEL.size;
    const fallback = () => {
      const ta = document.createElement("textarea"); ta.value = text; ta.setAttribute("readonly", ""); ta.style.position = "fixed"; ta.style.opacity = "0";
      document.body.appendChild(ta); ta.select(); let ok = false; try { ok = document.execCommand("copy"); } catch (e) { ok = false; } ta.remove();
      flash(ok ? `Copied ${plural(n)}` : "Copy failed: use Download .md");
    };
    if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(() => flash(`Copied ${plural(n)}`), fallback);
    else fallback();
  }

  // ---------------------------------------------------------------- panel
  function openPanel(p) {
    if (!p) return; selected = p; draw();
    const t = THEME[p.theme];
    const li = (ids) => ids.map((i) => BYID.get(i)).filter(Boolean).sort((a, b) => (b.cites || 0) - (a.cites || 0)).slice(0, 12)
      .map((q) => `<li><button data-id="${q.id}">${esc(q.authors)} (${q.year || NA})</button> ${esc(q.title)}</li>`).join("");
    $("#pbody").innerHTML = `
      <span class="eyebrow" style="color:var(--${p.strand})">${esc(STRAND_LABEL[p.strand])} · ${esc(t.label)}</span>
      <h3 id="p-title">${esc(p.title)}</h3>
      <p class="by">${esc(p.authors_full || p.authors)} · ${p.year || NA} · <i>${esc(p.journal)}</i>${p.key ? ' · <span class="keyb">KEY</span>' : ""}</p>
      <label class="ov-chip selt"><input type="checkbox" id="p-sel" data-id="${p.id}"${SEL.has(p.id) ? " checked" : ""}> Select for export</label>
      <div class="fnd" style="--k:var(--${p.strand})"><b>Key findings.</b> ${naCell(p.findings)}<small>${p.findings_source === "curated" ? "Written by hand (no abstract available)." : p.findings === NA ? "The abstract does not state findings, or there is no abstract." : "Verbatim from the abstract."}</small></div>
      <div class="acts">${p.url ? `<a href="${esc(p.url)}" target="_blank" rel="noopener">${p.doi ? "DOI: " + esc(p.doi) : "Publisher page"} ↗</a>` : ""}${p.zotero ? `<a href="zotero://select/library/items/${p.zotero}">Open in Zotero</a>` : ""}<a href="#p=${p.id}">Link to this paper</a></div>
      <dl><dt>Type</dt><dd>${naCell(p.type)}</dd><dt>Method</dt><dd>${naCell(p.method)}</dd><dt>Sample</dt><dd>${naCell(p.sample)}</dd>
      <dt>Discipline</dt><dd>${naCell(p.discipline)}</dd><dt>Cited by</dt><dd>${fmt(p.cites)} (${p.id[0] === "W" ? "OpenAlex" : "Semantic Scholar"})</dd><dt>Era</dt><dd>${p.era === "classic" ? "Classic (before 2018)" : "Recent (2018–2026)"}</dd></dl>
      ${p.summary && p.summary !== NA ? `<h4>From the abstract</h4><p class="abs">${esc(p.summary)}</p>` : ""}
      ${p.refs.length ? `<h4>Cites in this map (${p.refs.length})</h4><ul>${li(p.refs)}</ul>` : ""}
      ${p.citedBy.length ? `<h4>Cited in this map by (${p.citedBy.length})</h4><ul>${li(p.citedBy)}</ul>` : ""}`;
    document.querySelectorAll("#pbody ul button").forEach((b) => b.addEventListener("click", () => openPanel(BYID.get(b.dataset.id))));
    $("#p-sel").addEventListener("change", (e) => setSel(p.id, e.target.checked));
    $("#panel").hidden = false; $("#pclose").focus();
  }
  function closePanel() { $("#panel").hidden = true; selected = null; draw(); }
})();
