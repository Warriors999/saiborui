/* ==========================================================================
   Saiborui Studio v3.1 — Dark Cinematic Director Console Controller
   Zero-emoji Precision SVG icons · LocalStorage v2 Auto-Save · Live Guardrail
   Click-to-Locate Violations · Sentence Pacing · Teleprompter · Editable Grid
   ========================================================================== */

(() => {
  "use strict";

  const STORAGE_KEY = "saiborui_studio_projects_v2";
  const THEME_KEY = "saiborui_studio_theme_v3";
  const SIDEBAR_KEY = "saiborui_studio_sidebar_collapsed";
  const RING_CIRCUMFERENCE = 2 * Math.PI * 28; // r=28 => 175.929

  const PRESET_SIDEBAR_LABELS = [
    { id: "review_commercial", label: "科技硬件实测", sub: "磁轴键盘 · 硬核实测" },
    { id: "deep_explainer", label: "商业账本拆解", sub: "9块9咖啡 · 供应链" },
    { id: "tutorial_guide", label: "AI 实操教程", sub: "混合检索 + MCP 搭建" },
    { id: "story_opinion", label: "个人IP复盘", sub: "70版迭代 · 认知护城河" },
  ];

  // Crisp 1.35-1.5px stroke inline SVGs (strictly zero emojis)
  const SVG = {
    check: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"></path></svg>`,
    alert: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="m21.73 18-8-14a2 2 0 0 0-3.48 0l-8 14A2 2 0 0 0 4 21h16a2 2 0 0 0 1.73-3Z"></path><path d="M12 9v4"></path><path d="M12 17h.01"></path></svg>`,
    crosshair: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"></circle><line x1="22" y1="12" x2="18" y2="12"></line><line x1="6" y1="12" x2="2" y2="12"></line><line x1="12" y1="6" x2="12" y2="2"></line><line x1="12" y1="22" x2="12" y2="18"></line></svg>`,
    undo: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M9 14 4 9l5-5"></path><path d="M4 9h10.5a5.5 5.5 0 0 1 5.5 5.5a5.5 5.5 0 0 1-5.5 5.5H11"></path></svg>`,
    trash: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4" stroke-linecap="round" stroke-linejoin="round"><path d="M3 6h18"></path><path d="M19 6v14c0 1-1 2-2 2H7c-1 0-2-1-2-2V6"></path><path d="M8 6V4c0-1 1-2 2-2h4c1 0 2 1 2 2v2"></path></svg>`,
    x: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="6" x2="6" y2="18"></line><line x1="6" y1="6" x2="18" y2="18"></line></svg>`,
    arrowUp: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="m18 15-6-6-6 6"></path></svg>`,
    arrowDown: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="m6 9 6 6 6-6"></path></svg>`,
    plus: `<svg width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><line x1="12" y1="5" x2="12" y2="19"></line><line x1="5" y1="12" x2="19" y2="12"></line></svg>`,
    wand: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M15 4V2"></path><path d="M15 16v-2"></path><path d="M8 9h2"></path><path d="M20 9h2"></path><path d="M17.8 11.8 19 13"></path><path d="M15 9h0"></path><path d="M17.8 6.2 19 5"></path><path d="m3 21 9-9"></path><path d="M12.2 6.2 11 5"></path></svg>`,
    clapper: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"></path><path d="m6.2 5.3 3.1 3.9"></path><path d="m12.4 3.4 3.1 4"></path><path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"></path></svg>`,
    download: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"></path><polyline points="7 10 12 15 17 10"></polyline><line x1="12" y1="15" x2="12" y2="3"></line></svg>`,
    fileText: `<svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"></path><path d="M14 2v4a2 2 0 0 0 2 2h4"></path><path d="M10 9H8"></path><path d="M16 13H8"></path><path d="M16 17H8"></path></svg>`,
  };

  // Application State
  const STATE = {
    meta: null,
    currentStep: 1,
    projects: [],
    activeProjectId: null,
    radarGroup: "全部",
    lastFlagged: [],
    lastQuality: null,
    lastAutoFixSnapshot: null,
    lastLocateCursor: {},
    saveTimer: null,
    auditTimer: null,
    auditSequence: 0,
    isGenerating: false,
    // Teleprompter runtime state
    tp: {
      open: false,
      playing: false,
      rateCpm: 285,
      fontSize: "md",
      mirrored: false,
      rafId: null,
      lastTs: 0,
      elapsedSec: 0,
    },
  };

  /* ------------------------------------------------------------------------
     Utility Helpers
     ------------------------------------------------------------------------ */
  const $ = (id) => document.getElementById(id);

  function escapeHtml(str) {
    return String(str ?? "").replace(/[&<>"']/g, (m) => ({
      "&": "&amp;",
      "<": "&lt;",
      ">": "&gt;",
      '"': "&quot;",
      "'": "&#39;",
    }[m]));
  }

  function genId() {
    return "proj_" + Date.now().toString(36) + "_" + Math.random().toString(36).slice(2, 6);
  }

  function fmtTime(sec) {
    const s = Math.max(0, Math.round(Number(sec) || 0));
    const m = Math.floor(s / 60);
    const r = s % 60;
    return `${String(m).padStart(2, "0")}:${String(r).padStart(2, "0")}`;
  }

  function fmtRelativeTime(ts) {
    const diffSec = Math.max(0, Math.floor((Date.now() - Number(ts || Date.now())) / 1000));
    if (diffSec < 45) return "刚刚";
    const diffMin = Math.floor(diffSec / 60);
    if (diffMin < 60) return `${diffMin}分钟前`;
    const diffHr = Math.floor(diffMin / 60);
    if (diffHr < 24) return `${diffHr}小时前`;
    const diffDay = Math.floor(diffHr / 24);
    return `${diffDay}天前`;
  }

  function splitShotType(raw) {
    const text = String(raw || "").trim();
    if (!text) return { jingbie: "中近景", yunjing: "定", shot_type: "中近景·定" };
    const parts = text.split(/[·•|｜/]+/).map((p) => p.trim()).filter(Boolean);
    if (parts.length >= 2) {
      return { jingbie: parts[0], yunjing: parts[1], shot_type: `${parts[0]}·${parts[1]}` };
    }
    const ws = text.split(/\s+/).filter(Boolean);
    if (ws.length >= 2) {
      return { jingbie: ws[0], yunjing: ws[1], shot_type: `${ws[0]}·${ws[1]}` };
    }
    return { jingbie: parts[0], yunjing: "", shot_type: parts[0] };
  }

  function normalizeClientShot(raw, idx) {
    const s = Object.assign({}, raw || {});
    let jb = String(s.jingbie || "").trim();
    let yj = String(s.yunjing || "").trim();
    let st = String(s.shot_type || "").trim();
    if (jb || yj) {
      st = jb && yj ? `${jb}·${yj}` : (jb || yj);
    } else if (st) {
      const sp = splitShotType(st);
      jb = sp.jingbie;
      yj = sp.yunjing;
      st = sp.shot_type;
    } else {
      jb = "中近景";
      yj = "定";
      st = "中近景·定";
    }
    const visual = String(s.visual || s.visual_description || "").trim();
    const hook = String(s.ai_hook_prompt || s.visual_hook || "").trim();
    const huazi = String(s.huazi || s.on_screen_text || "").trim();
    const audio = String(s.audio || s.sound_effects || "").trim();
    const dur = Math.max(0.5, Math.round((parseFloat(s.duration) || 3.0) * 10) / 10);

    return {
      shot_id: s.shot_id,
      asset_type: s.asset_type,
      target_engine: s.target_engine,
      continuity_tags: s.continuity_tags ?? [],
      shot_number: idx,
      jingbie: jb,
      yunjing: yj,
      shot_type: st,
      transition: String(s.transition || ""),
      visual,
      visual_description: visual,
      ai_hook_prompt: hook,
      visual_hook: hook,
      voiceover: String(s.voiceover || ""),
      duration: dur,
      huazi,
      on_screen_text: huazi,
      audio,
      sound_effects: audio,
      lighting: String(s.lighting || ""),
      camera_setup: String(s.camera_setup || ""),
      notes: String(s.notes || ""),
    };
  }

  function normalizeClientStoryboard(sb) {
    if (!sb) return null;
    const shots = (sb.shots || []).map((sh, i) => normalizeClientShot(sh, i + 1));
    const ids = new Set(shots.map(s => s.shot_id).filter(Boolean));
    shots.forEach((shot, i) => {
      if (shot.shot_id) return;
      let n = i + 1;
      do { shot.shot_id = "sh_" + String(n++).padStart(4, "0"); } while (ids.has(shot.shot_id));
      ids.add(shot.shot_id);
    });
    const totalSec = Math.round(shots.reduce((acc, s) => acc + (Number(s.duration) || 0), 0) * 10) / 10;
    const meta = Object.assign({}, sb.metadata || {}, {
      shot_count: shots.length,
      total_duration_sec: totalSec,
      total_duration: `${Math.round(totalSec)}s`,
    });
    return { metadata: meta, shots };
  }

  function showToast(msg) {
    const container = $("toastContainer");
    const el = document.createElement("div");
    el.className = "toast";
    el.textContent = msg;
    container.appendChild(el);
    setTimeout(() => {
      el.style.opacity = "0";
      el.style.transition = "opacity 180ms ease";
      setTimeout(() => el.remove(), 200);
    }, 2800);
  }

  function getActiveProject() {
    return STATE.projects.find((p) => p.id === STATE.activeProjectId) || null;
  }

  function getCurrentArchetype() {
    const proj = getActiveProject();
    const id = proj ? proj.archetypeId : "review_commercial";
    return STATE.meta?.packs?.archetypes?.find((a) => a.id === id) || STATE.meta?.packs?.archetypes?.[0] || null;
  }

  /* ------------------------------------------------------------------------
     Theme & Collapsible Sidebar
     ------------------------------------------------------------------------ */
  function applyTheme(theme) {
    const next = theme === "dark" ? "dark" : "light";
    document.documentElement.classList.add("theme-switching");
    document.documentElement.setAttribute("data-theme", next);
    void document.documentElement.offsetHeight;
    localStorage.setItem(THEME_KEY, next);
    $("themeIconSun").classList.toggle("hidden", next !== "dark");
    $("themeIconMoon").classList.toggle("hidden", next === "dark");
    requestAnimationFrame(() => document.documentElement.classList.remove("theme-switching"));
  }

  function toggleTheme() {
    const cur = document.documentElement.getAttribute("data-theme") || "dark";
    applyTheme(cur === "dark" ? "light" : "dark");
  }

  function applySidebarCollapsed(collapsed) {
    document.body.classList.toggle("sidebar-collapsed", Boolean(collapsed));
    localStorage.setItem(SIDEBAR_KEY, collapsed ? "1" : "0");
  }

  function toggleSidebar() {
    applySidebarCollapsed(!document.body.classList.contains("sidebar-collapsed"));
  }

  /* ------------------------------------------------------------------------
     LocalStorage Project Persistence (saiborui_studio_projects_v2)
     ------------------------------------------------------------------------ */
  function createEmptyProject(overrides = {}) {
    const defaultArch = STATE.meta?.packs?.archetypes?.[0];
    return Object.assign({
      id: genId(),
      title: "未命名创作项目",
      updatedAt: Date.now(),
      archetypeId: defaultArch?.id || "review_commercial",
      domainId: "tech_digital",
      category: "keyboard",
      persona: defaultArch?.default_persona || "硬核实测派",
      productName: "",
      keyPoints: "",
      price: "",
      durationMinutes: 1.5,
      cover: "",
      summary: "",
      voiceover: "",
      huaziChips: [],
      lastScore: null,
      storyboard: null,
      storyboardDirty: false,
      ragChunks: [],
      presetId: null,
    }, overrides);
  }

  function loadStorage() {
    try {
      const raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return false;
      const parsed = JSON.parse(raw);
      if (parsed && Array.isArray(parsed.projects) && parsed.projects.length > 0) {
        STATE.projects = parsed.projects;
        STATE.activeProjectId = parsed.activeProjectId || parsed.projects[0].id;
        return true;
      }
    } catch (_) {
      // Ignore malformed storage
    }
    return false;
  }

  function persistProjectsNow() {
    const proj = getActiveProject();
    if (proj) {
      proj.updatedAt = Date.now();
    }
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify({
        activeProjectId: STATE.activeProjectId,
        projects: STATE.projects,
      }));
    } catch (_) {
      // Quota exceeded fallback
    }
    $("saveIndicator").textContent = "已保存";
    renderLocalDrafts();
  }

  function scheduleSave() {
    $("saveIndicator").textContent = "保存中...";
    clearTimeout(STATE.saveTimer);
    STATE.saveTimer = setTimeout(persistProjectsNow, 300);
  }

  function renderLocalDrafts() {
    const list = $("localDraftList");
    const sorted = [...STATE.projects].sort((a, b) => (b.updatedAt || 0) - (a.updatedAt || 0));
    $("localDraftCount").textContent = String(sorted.length);

    if (sorted.length === 0) {
      list.innerHTML = `<div class="draft-empty-hint">暂无本地草稿</div>`;
      return;
    }

    list.innerHTML = sorted.map((p) => {
      const isActive = p.id === STATE.activeProjectId;
      const scoreHtml = p.lastScore !== null && p.lastScore !== undefined
        ? `<span class="draft-score-pill tabular ${p.lastScore >= 82 ? "good" : "warn"}">${p.lastScore}分</span>`
        : "";
      return `
        <div class="draft-item ${isActive ? "active" : ""}" data-draft-id="${escapeHtml(p.id)}" role="button" tabindex="0">
          <div class="draft-main">
            <div class="draft-title">${escapeHtml(p.title || p.productName || "未命名创作项目")}</div>
            <div class="draft-meta">
              <span>${escapeHtml(fmtRelativeTime(p.updatedAt))}</span>
              ${scoreHtml}
            </div>
          </div>
          <button type="button" class="draft-delete-btn" data-delete-id="${escapeHtml(p.id)}" title="删除此草稿" aria-label="删除草稿">
            ${SVG.trash}
          </button>
        </div>
      `;
    }).join("");
  }

  function switchProject(projectId, opts = {}) {
    const found = STATE.projects.find((p) => p.id === projectId);
    if (!found) return;
    STATE.activeProjectId = found.id;
    STATE.lastAutoFixSnapshot = null;
    hideAutoFixBanner();
    hydrateUiFromProject(found);
    persistProjectsNow();
    if (opts.step) {
      goStep(opts.step);
    } else if (found.voiceover && STATE.currentStep >= 2) {
      runAudit(false, { preserveStoryboard: found.storyboardDirty });
    }
  }

  function deleteProject(projectId) {
    const idx = STATE.projects.findIndex((p) => p.id === projectId);
    if (idx === -1) return;
    const wasActive = STATE.activeProjectId === projectId;
    STATE.projects.splice(idx, 1);
    if (STATE.projects.length === 0) {
      const fresh = createEmptyProject();
      STATE.projects.push(fresh);
      STATE.activeProjectId = fresh.id;
      hydrateUiFromProject(fresh);
      goStep(1);
    } else if (wasActive) {
      STATE.activeProjectId = STATE.projects[0].id;
      hydrateUiFromProject(STATE.projects[0]);
    }
    persistProjectsNow();
    showToast("已删除本地草稿");
  }

  /* ------------------------------------------------------------------------
     Script Assembly & Parsing
     ------------------------------------------------------------------------ */
  function parseRawScript(rawText) {
    const lines = String(rawText || "").split(/\r?\n/);
    let cover = "";
    let summary = "";
    const huaziRaw = [];
    const bodyLines = [];
    let inHuazi = false;

    for (const raw of lines) {
      const s = raw.trim();
      if (!s) continue;
      if (s.startsWith("封面：") || s.startsWith("封面:")) {
        cover = s.replace(/^封面[：:]/, "").trim();
        continue;
      }
      if (s.startsWith("简介：") || s.startsWith("简介:")) {
        summary = s.replace(/^简介[：:]/, "").trim();
        continue;
      }
      if (s.startsWith("花字：") || s.startsWith("花字:")) {
        inHuazi = true;
        const rest = s.replace(/^花字[：:]/, "").trim();
        if (rest) huaziRaw.push(rest);
        continue;
      }
      if (inHuazi) {
        huaziRaw.push(s);
      } else {
        bodyLines.push(s);
      }
    }

    const chips = huaziRaw
      .join(" | ")
      .split(/[|｜;；]/)
      .map((x) => x.trim())
      .filter(Boolean);

    return {
      cover,
      summary,
      voiceover: bodyLines.join("\n"),
      huaziChips: Array.from(new Set(chips)),
    };
  }

  function assembleStructuredScript(proj = getActiveProject()) {
    if (!proj) return "";
    const parts = [];
    if ((proj.cover || "").trim()) parts.push(`封面：${proj.cover.trim()}`);
    if ((proj.summary || "").trim()) parts.push(`简介：${proj.summary.trim()}`);
    if ((proj.voiceover || "").trim()) parts.push(proj.voiceover.trim());
    const chips = (proj.huaziChips || []).map((c) => c.trim()).filter(Boolean);
    if (chips.length > 0) parts.push(`\n花字：${chips.join(" | ")}`);
    return parts.join("\n");
  }

  /* ------------------------------------------------------------------------
     Hydrate UI <-> Project
     ------------------------------------------------------------------------ */
  function hydrateUiFromProject(proj) {
    if (!proj) return;
    $("topProjectTitleInput").value = proj.title || proj.productName || "未命名创作项目";
    $("productInput").value = proj.productName || "";
    $("keyPointsInput").value = proj.keyPoints || "";
    $("priceInput").value = proj.price || "";
    $("categoryInput").value = proj.category || "";
    if ($("domainSelect").options.length > 0) {
      $("domainSelect").value = proj.domainId || "tech_digital";
    }

    renderArchetypeCards();
    selectDurationUi(proj.durationMinutes || 1.5);
    highlightPresetSidebar(proj.presetId || "");

    $("coverInput").value = proj.cover || "";
    $("summaryInput").value = proj.summary || "";
    $("voBodyInput").value = proj.voiceover || "";
    renderHuaziChips();
    updateCoverCounter();
    updateVoiceoverTelemetryAndPacing();
    updateEmptyDraftBanner();

    $("ragCountSpan").textContent = String((proj.ragChunks || []).length);

    if (proj.storyboard && proj.storyboard.shots) {
      renderStoryboardView(proj.storyboard);
    } else {
      renderStoryboardEmpty();
    }

    if (proj.voiceover && proj.voiceover.trim()) {
      runAudit(false, { preserveStoryboard: Boolean(proj.storyboardDirty || (proj.storyboard && proj.storyboard.shots?.length)) });
    } else {
      resetAuditPanel();
    }
  }

  function setStructuredScriptToProject(rawText) {
    const proj = getActiveProject();
    if (!proj) return;
    const parsed = parseRawScript(rawText);
    proj.cover = parsed.cover;
    proj.summary = parsed.summary;
    proj.voiceover = parsed.voiceover;
    proj.huaziChips = parsed.huaziChips;

    $("coverInput").value = proj.cover;
    $("summaryInput").value = proj.summary;
    $("voBodyInput").value = proj.voiceover;
    renderHuaziChips();
    updateCoverCounter();
    updateVoiceoverTelemetryAndPacing();
    updateEmptyDraftBanner();
    scheduleSave();
  }

  /* ------------------------------------------------------------------------
     Step / Mode Navigation & Single-Intent Topbar CTA
     ------------------------------------------------------------------------ */
  function goStep(step) {
    STATE.currentStep = step;
    [1, 2, 3].forEach((n) => {
      $(`tabStep${n}`).classList.toggle("active", n === step);
      $(`paneStep${n}`).classList.toggle("active", n === step);
    });
    renderTopbarCta();

    const proj = getActiveProject();
    if (step === 2) {
      updateEmptyDraftBanner();
      if (proj && proj.voiceover && proj.voiceover.trim()) {
        runAudit(false, { preserveStoryboard: Boolean(proj.storyboardDirty) });
      }
    } else if (step === 3) {
      if (proj && proj.storyboard && (proj.storyboardDirty || proj.storyboard.shots?.length)) {
        renderStoryboardView(proj.storyboard);
      } else if (proj && proj.voiceover && proj.voiceover.trim()) {
        runAudit(false, { preserveStoryboard: false });
      } else {
        renderStoryboardEmpty();
      }
    }
  }

  function renderTopbarCta() {
    const box = $("topbarCta");
    if (STATE.currentStep === 1) {
      box.innerHTML = `
        <button type="button" class="btn btn-primary" id="btnPrimaryAction">
          <span>生成口播初稿</span>
          <span class="btn-icon-orb" aria-hidden="true">${SVG.wand}</span>
        </button>
      `;
      $("btnPrimaryAction").addEventListener("click", generateAndGoStep2);
    } else if (STATE.currentStep === 2) {
      box.innerHTML = `
        <button type="button" class="btn btn-primary" id="btnPrimaryAction">
          <span>确认并排分镜</span>
          <span class="btn-icon-orb" aria-hidden="true">${SVG.clapper}</span>
        </button>
      `;
      $("btnPrimaryAction").addEventListener("click", () => goStep(3));
    } else {
      box.innerHTML = `
        <button type="button" class="btn btn-subtle btn-sm" id="btnBundle">导出 AI 制片包 (.zip)</button>
        <button type="button" class="btn btn-subtle btn-pill-subtle btn-sm" id="btnExportDocx">
          ${SVG.fileText}
          <span>导出 .docx</span>
        </button>
        <button type="button" class="btn btn-primary btn-sm" id="btnPrimaryAction">
          <span>导出 .xlsx</span>
          <span class="btn-icon-orb" aria-hidden="true">${SVG.download}</span>
        </button>
      `;
      $("btnBundle").addEventListener("click", downloadBundle);
      $("btnExportDocx").addEventListener("click", () => exportDeliverable("docx"));
      $("btnPrimaryAction").addEventListener("click", () => exportDeliverable("xlsx"));
    }
  }

  /* ------------------------------------------------------------------------
     Mode 1: Archetypes, Personas, Domains & Topic Radar
     ------------------------------------------------------------------------ */
  function renderPresetSidebar() {
    const list = $("presetNavList");
    list.innerHTML = PRESET_SIDEBAR_LABELS.map((item) => `
      <button type="button" class="preset-item" id="presetBtn_${item.id}" data-preset-id="${item.id}">
        <span class="preset-item-name">${escapeHtml(item.label)}</span>
        <span class="preset-item-sub">${escapeHtml(item.sub)}</span>
      </button>
    `).join("");
  }

  function highlightPresetSidebar(presetId) {
    document.querySelectorAll("#presetNavList .preset-item").forEach((el) => {
      el.classList.toggle("active", Boolean(presetId) && el.dataset.presetId === presetId);
    });
  }

  function renderArchetypeCards() {
    const box = $("archetypeCards");
    const proj = getActiveProject();
    const activeId = proj?.archetypeId || "review_commercial";
    const archetypes = STATE.meta?.packs?.archetypes || [];

    box.innerHTML = archetypes.map((a) => `
      <button type="button" class="arch-card ${a.id === activeId ? "selected" : ""}" data-arch-id="${escapeHtml(a.id)}">
        <div class="arch-card-top">
          <strong>${escapeHtml(a.title)}</strong>
          <span class="arch-rate tabular">${a.speaking_rate_cpm} 字/分</span>
        </div>
        <p>${escapeHtml(a.subtitle)}</p>
      </button>
    `).join("");

    renderPersonaPills();
  }

  function renderPersonaPills() {
    const arch = getCurrentArchetype();
    const proj = getActiveProject();
    if (!arch || !proj) return;
    if (!arch.personas.some((p) => p.name === proj.persona)) {
      proj.persona = arch.default_persona;
    }
    $("personaPills").innerHTML = arch.personas.map((p) => `
      <button type="button" class="seg-pill ${p.name === proj.persona ? "selected" : ""}"
              title="${escapeHtml(p.description)}"
              data-persona="${escapeHtml(p.name)}">
        ${escapeHtml(p.name)}
      </button>
    `).join("");
  }

  function selectDurationUi(dur) {
    const target = Number(dur) || 1.5;
    document.querySelectorAll("#durationPills .seg-pill").forEach((btn) => {
      btn.classList.toggle("selected", Number(btn.dataset.dur) === target);
    });
  }

  function renderDomains() {
    const domains = STATE.meta?.packs?.domains || [];
    $("domainSelect").innerHTML = domains.map((d) =>
      `<option value="${escapeHtml(d.id)}">${escapeHtml(d.title)}</option>`
    ).join("");
  }

  function renderTopicRadar() {
    const topics = STATE.meta?.seed_topics || [];
    const filtered = STATE.radarGroup === "全部"
      ? topics
      : topics.filter((t) => t.group === STATE.radarGroup);

    $("radarCountPill").textContent = `${filtered.length} 条`;

    if (filtered.length === 0) {
      $("topicRadarList").innerHTML = `<div class="draft-empty-hint">该分类下暂无选题</div>`;
      return;
    }

    $("topicRadarList").innerHTML = filtered.map((t, idx) => `
      <button type="button" class="topic-card" data-topic-idx="${idx}">
        <div class="topic-card-meta">
          <span class="topic-group-tag">${escapeHtml(t.group)}</span>
          <span class="topic-source-tag">${escapeHtml(t.source || "选题库")}</span>
        </div>
        <div class="topic-card-title">${escapeHtml(t.title)}</div>
        <div class="topic-card-summary">${escapeHtml(t.summary || "")}</div>
      </button>
    `).join("");

    // Bind filtered array reference for click handler
    $("topicRadarList")._items = filtered;
  }

  function applyTopicFromRadar(topic) {
    const proj = getActiveProject();
    if (!proj || !topic) return;

    proj.productName = topic.title;
    proj.title = topic.title;
    proj.keyPoints = Array.isArray(topic.key_points) ? topic.key_points.join(", ") : String(topic.key_points || "");
    proj.archetypeId = topic.archetype_id || "review_commercial";
    proj.domainId = topic.domain_id || "tech_digital";
    proj.category = topic.category || "other";
    proj.presetId = null;

    const arch = STATE.meta?.packs?.archetypes?.find((a) => a.id === proj.archetypeId);
    if (arch) proj.persona = arch.default_persona;

    $("topProjectTitleInput").value = proj.title;
    $("productInput").value = proj.productName;
    $("keyPointsInput").value = proj.keyPoints;
    $("domainSelect").value = proj.domainId;
    $("categoryInput").value = proj.category;

    renderArchetypeCards();
    highlightPresetSidebar("");
    scheduleSave();

    // Subtle flash highlight ring on brief cards
    ["briefCardArchetype", "briefCardForm"].forEach((id) => {
      const card = $(id);
      card.classList.remove("flash-ring");
      void card.offsetWidth;
      card.classList.add("flash-ring");
      setTimeout(() => card.classList.remove("flash-ring"), 650);
    });

    showToast(`已载入选题「${topic.title.slice(0, 18)}${topic.title.length > 18 ? "..." : ""}」并匹配母体与垂类`);
  }

  /* ------------------------------------------------------------------------
     Mode 2: Editorial Sheet Telemetry, Sentence Pacing, Huazi Chips, Violations
     ------------------------------------------------------------------------ */
  function updateEmptyDraftBanner() {
    const proj = getActiveProject();
    const isBlank = !proj || !(proj.voiceover || "").trim();
    $("emptyDraftBanner").classList.toggle("hidden", !isBlank);
  }

  function updateCoverCounter() {
    const len = ($("coverInput").value || "").trim().length;
    const el = $("coverCharCounter");
    el.textContent = `${len} / 22 字`;
    el.classList.toggle("over", len > 22);
  }

  function computeSentencesWithOffsets(text) {
    const raw = String(text || "");
    const results = [];
    let pos = 0;
    const lines = raw.split("\n");
    for (const line of lines) {
      const trimmed = line.trim();
      if (trimmed) {
        const leadingSpaces = line.indexOf(trimmed);
        const start = pos + Math.max(0, leadingSpaces);
        const end = start + trimmed.length;
        const chars = trimmed.replace(/\s+/g, "").length;
        results.push({
          index: results.length + 1,
          text: trimmed,
          chars,
          start,
          end,
        });
      }
      pos += line.length + 1; // +1 for \n
    }
    return results;
  }

  function updateVoiceoverTelemetryAndPacing() {
    const raw = $("voBodyInput").value || "";
    const arch = getCurrentArchetype();
    const cpm = arch ? arch.speaking_rate_cpm : 285;
    const cps = cpm / 60;
    const cleanChars = raw.replace(/\s+/g, "").length;
    const estSec = Math.round(cleanChars / cps);
    const sentences = computeSentencesWithOffsets(raw);

    $("liveWordStats").textContent = `口播 ${cleanChars} 字 · 共 ${sentences.length} 句 · 按 ${cpm} 字/分预计 ${estSec} 秒`;

    const longCount = sentences.filter((s) => s.chars > 34).length;
    $("pacingSummary").innerHTML = longCount > 0
      ? `共 ${sentences.length} 句 · <span class="warn-count">${longCount} 句偏长 (&gt;34字)</span>`
      : `共 ${sentences.length} 句 · 断句节奏良好`;

    const pillsBox = $("pacingPills");
    if (sentences.length === 0) {
      pillsBox.innerHTML = `<span class="sheet-hint">输入口播正文后，这里将按句实时分析字数与朗读秒数。</span>`;
      return;
    }

    pillsBox.innerHTML = sentences.map((s) => {
      const sec = (s.chars / cps).toFixed(1);
      const isLong = s.chars > 34;
      const numStr = String(s.index).padStart(2, "0");
      return `
        <button type="button" class="pacing-pill tabular ${isLong ? "long" : ""}"
                data-start="${s.start}" data-end="${s.end}"
                title="${escapeHtml(s.text)}">
          <span class="p-num">#${numStr}</span>
          <span>${s.chars}字 · ${sec}s</span>
          ${isLong ? `<span class="p-warn-tag">偏长·建议断句</span>` : ""}
        </button>
      `;
    }).join("");
  }

  function selectRangeInVoiceover(start, end) {
    const ta = $("voBodyInput");
    ta.focus();
    ta.setSelectionRange(start, end);

    // Approximate scroll position so the selected line is clearly visible
    const beforeText = ta.value.slice(0, start);
    const lineIdx = beforeText.split("\n").length - 1;
    const lineHeight = parseFloat(getComputedStyle(ta).lineHeight) || 28;
    const targetTop = Math.max(0, lineIdx * lineHeight - ta.clientHeight * 0.35);
    ta.scrollTop = targetTop;

    ta.classList.remove("pulse-locate");
    void ta.offsetWidth;
    ta.classList.add("pulse-locate");
    setTimeout(() => ta.classList.remove("pulse-locate"), 720);
  }

  function locatePhraseInVoiceover(phrase) {
    const ta = $("voBodyInput");
    const text = ta.value || "";
    if (!phrase || !text) return false;

    const prevPos = STATE.lastLocateCursor[phrase] ?? -1;
    let idx = text.indexOf(phrase, prevPos + 1);
    if (idx === -1) {
      idx = text.indexOf(phrase);
    }
    if (idx === -1) {
      showToast(`正文内未找到「${phrase}」，可能位于封面或已被修改`);
      return false;
    }
    STATE.lastLocateCursor[phrase] = idx;
    selectRangeInVoiceover(idx, idx + phrase.length);
    return true;
  }

  /* Tokenized Huazi Chips */
  function renderHuaziChips() {
    const proj = getActiveProject();
    const chips = proj ? (proj.huaziChips || []) : [];
    $("huaziChipList").innerHTML = chips.map((chip, idx) => `
      <span class="huazi-chip">
        <span>${escapeHtml(chip)}</span>
        <button type="button" class="huazi-chip-remove" data-chip-idx="${idx}" aria-label="移除花字 ${escapeHtml(chip)}">
          ${SVG.x}
        </button>
      </span>
    `).join("");
  }

  function addHuaziChipFromInput() {
    const input = $("huaziChipInput");
    const raw = input.value.trim();
    if (!raw) return;
    const proj = getActiveProject();
    if (!proj) return;
    const pieces = raw.split(/[|｜;；]/).map((s) => s.trim()).filter(Boolean);
    for (const p of pieces) {
      if (!proj.huaziChips.includes(p)) {
        proj.huaziChips.push(p);
      }
    }
    input.value = "";
    renderHuaziChips();
    scheduleSave();
    scheduleLiveAudit();
  }

  /* ------------------------------------------------------------------------
     API Calls: Search, Generate, Audit, Auto-Fix (+ Undo), Export
     ------------------------------------------------------------------------ */
  async function fetchRagChunksForProject(proj) {
    if (!proj) return;
    const q = `${proj.productName || ""} ${proj.keyPoints || ""}`.trim();
    if (!q) return;
    try {
      const res = await fetch("/api/search", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          query: q,
          category: proj.category || "",
          top_k: 5,
        }),
      });
      const data = await res.json();
      proj.ragChunks = data.chunks || [];
      $("ragCountSpan").textContent = String(proj.ragChunks.length);
      scheduleSave();
    } catch (_) {
      // Non-blocking
    }
  }

  async function generateAndGoStep2() {
    const proj = getActiveProject();
    if (!proj) return;
    const prod = ($("productInput").value || "").trim();
    if (!prod) {
      showToast("请先填写视频主题或产品名称");
      $("productInput").focus();
      return;
    }

    proj.productName = prod;
    if (!proj.title || proj.title === "未命名创作项目") {
      proj.title = prod;
      $("topProjectTitleInput").value = prod;
    }
    proj.keyPoints = $("keyPointsInput").value;
    proj.price = $("priceInput").value;
    proj.domainId = $("domainSelect").value;
    proj.category = $("categoryInput").value || "other";
    proj.storyboardDirty = false;
    STATE.lastAutoFixSnapshot = null;
    hideAutoFixBanner();

    goStep(2);
    STATE.isGenerating = true;
    $("editorSkeleton").classList.remove("hidden");

    try {
      const res = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          product_name: proj.productName,
          key_points: proj.keyPoints,
          archetype_id: proj.archetypeId,
          domain_id: proj.domainId,
          category: proj.category,
          persona: proj.persona,
          price: proj.price,
          duration_minutes: proj.durationMinutes,
          demo_mode: false,
          auto_fix: true,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      proj.ragChunks = data.retrieved_chunks || [];
      $("ragCountSpan").textContent = String(proj.ragChunks.length);

      setStructuredScriptToProject(data.script);
      proj.storyboard = normalizeClientStoryboard(data.storyboard);
      proj.storyboardDirty = false;
      renderAuditPanel(data.quality, data.flagged_phrases || []);
      renderStoryboardView(proj.storyboard);
      persistProjectsNow();
      showToast("口播初稿生成与 12 项视听质检已完成");
    } catch (err) {
      showToast(`生成失败：${err.message || "请检查本地服务"}`);
    } finally {
      STATE.isGenerating = false;
      $("editorSkeleton").classList.add("hidden");
    }
  }

  function scheduleLiveAudit() {
    clearTimeout(STATE.auditTimer);
    STATE.auditTimer = setTimeout(() => {
      const proj = getActiveProject();
      if (proj && (proj.voiceover || "").trim()) {
        runAudit(false, { preserveStoryboard: Boolean(proj.storyboardDirty) });
      }
    }, 380);
  }

  async function runAudit(autoFix, opts = {}) {
    const proj = getActiveProject();
    if (!proj) return;
    const fullText = assembleStructuredScript(proj);
    if (!fullText.trim()) {
      resetAuditPanel();
      return;
    }

    // Only the newest request for the active, unchanged script may update the editor.
    // Manual edits made while an audit is in flight are protected at response time.
    const request = ++STATE.auditSequence;
    const beforeScoreFallback = STATE.lastQuality ? STATE.lastQuality.overall_score : (proj.lastScore ?? 0);
    const boardAtRequest = JSON.stringify(proj.storyboard);
    const dirtyAtRequest = Boolean(proj.storyboardDirty);
    if (autoFix) clearTimeout(STATE.auditTimer);

    try {
      const res = await fetch("/api/audit", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          script_text: fullText,
          product_name: proj.productName || proj.title || "当前创作项目",
          archetype_id: proj.archetypeId,
          persona: proj.persona,
          key_points: proj.keyPoints,
          duration_minutes: proj.durationMinutes,
          auto_fix: Boolean(autoFix),
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();

      if (request !== STATE.auditSequence || getActiveProject() !== proj ||
          assembleStructuredScript(proj) !== fullText ||
          (opts.forceResync && (JSON.stringify(proj.storyboard) !== boardAtRequest ||
            Boolean(proj.storyboardDirty) !== dirtyAtRequest))) {
        if (autoFix || opts.forceResync) showToast("编辑内容已变化，本次操作未覆盖当前草稿，请重试");
        return false;
      }

      const keepBoard = !opts.forceResync && proj.storyboard &&
        (Boolean(proj.storyboardDirty) || Boolean(opts.preserveStoryboard));
      const snapshotBefore = autoFix ? {
        projectId: proj.id,
        scriptFields: {
          cover: proj.cover, summary: proj.summary, voiceover: proj.voiceover,
          huaziChips: [...(proj.huaziChips || [])],
        },
        beforeBoard: proj.storyboard ? JSON.parse(JSON.stringify(proj.storyboard)) : null,
        beforeDirty: Boolean(proj.storyboardDirty),
        keptManualBoard: Boolean(proj.storyboardDirty && keepBoard),
      } : null;

      if (autoFix) setStructuredScriptToProject(data.script);

      renderAuditPanel(data.quality, data.flagged_phrases || []);

      if (!keepBoard) {
        proj.storyboard = normalizeClientStoryboard(data.storyboard);
        proj.storyboardDirty = false;
        renderStoryboardView(proj.storyboard);
      }

      if (autoFix) {
        const beforeScore = data.before_score ?? beforeScoreFallback;
        const afterScore = data.quality?.overall_score ?? beforeScore;
        STATE.lastAutoFixSnapshot = {
          ...snapshotBefore, beforeScore, afterScore,
          afterScript: assembleStructuredScript(proj),
          afterBoard: JSON.stringify(proj.storyboard),
          afterDirty: Boolean(proj.storyboardDirty),
          appliedFixes: data.applied_fixes || [],
        };
        renderAutoFixBanner(STATE.lastAutoFixSnapshot);
        showToast(snapshotBefore.keptManualBoard
          ? "文稿修复完成，手工分镜已保留"
          : `文稿质检完成：${beforeScore} -> ${afterScore} 分`);
      }

      scheduleSave();
      return true;
    } catch (err) {
      if (autoFix || opts.forceResync) {
        showToast(`操作失败：${err.message || "请求异常"}`);
      }
      return false;
    }
  }

  function resetAuditPanel() {
    STATE.lastQuality = null;
    STATE.lastFlagged = [];
    $("overallScore").textContent = "--";
    $("sbStatScore").textContent = "-- 分";
    $("scoreRingArc").style.strokeDashoffset = String(RING_CIRCUMFERENCE);
    $("scoreRingArc").setAttribute("class", "score-arc");
    $("verdictTitle").textContent = "等待质检";
    $("verdictSub").textContent = "输入口播正文后自动启动 12 项检查";
    $("radarBars").innerHTML = "";
    $("failedIssuesBox").innerHTML = `<div class="draft-empty-hint">暂无检出项</div>`;
    $("passedSummary").textContent = "查看已通过的规范检查 (0 项)";
    $("passedList").innerHTML = "";
    $("violationBar").classList.add("hidden");
    $("violationBar").innerHTML = "";
    $("mode2WarnBadge").classList.add("hidden");
  }

  function renderAuditPanel(q, flagged) {
    if (!q) return;
    STATE.lastQuality = q;
    STATE.lastFlagged = flagged || [];

    const proj = getActiveProject();
    if (proj) proj.lastScore = q.overall_score;

    const score = Number(q.overall_score || 0);
    $("overallScore").textContent = String(score);
    $("sbStatScore").textContent = `${score} 分`;

    const arc = $("scoreRingArc");
    const offset = RING_CIRCUMFERENCE * (1 - Math.max(0, Math.min(100, score)) / 100);
    arc.style.strokeDashoffset = offset.toFixed(2);
    arc.setAttribute("class", "score-arc" + (score >= 82 ? "" : score >= 60 ? " warn" : " danger"));

    $("verdictTitle").textContent =
      score >= 90 ? "定稿级品质 · 可直接拍摄" :
      score >= 75 ? "整体达标 · 建议微调细节" : "检出明显 AI 腔或违规项";
    $("verdictSub").textContent = `${q.passed_checks} / ${q.total_checks} 项视听铁律通过`;

    // Interactive Click-to-Locate Violation Bar
    const vBar = $("violationBar");
    if (STATE.lastFlagged.length > 0) {
      vBar.classList.remove("hidden");
      vBar.innerHTML = `<span class="violation-bar-title">点击定位待清理表达 (${STATE.lastFlagged.length})：</span>` +
        STATE.lastFlagged.map((f) => `
          <button type="button" class="flag-chip ${escapeHtml(f.level)}" data-phrase="${escapeHtml(f.phrase)}">
            ${SVG.crosshair}
            <span>「${escapeHtml(f.phrase)}」</span>
            <span class="flag-chip-kind">${escapeHtml(f.kind)}</span>
          </button>
        `).join("");
    } else {
      vBar.classList.add("hidden");
      vBar.innerHTML = "";
    }

    // 5-Dim Bars
    $("radarBars").innerHTML = Object.entries(q.radar || {}).map(([k, v]) => {
      const cls = v >= 80 ? "" : v >= 55 ? "warn" : "danger";
      return `
        <div class="r-row">
          <span class="r-label">${escapeHtml(k)}</span>
          <div class="r-track"><div class="r-fill ${cls}" style="width:${v}%"></div></div>
          <span class="r-val tabular">${v}</span>
        </div>
      `;
    }).join("");

    // Failed vs Passed Checks
    const failed = (q.checks || []).filter((c) => !c.passed);
    const passed = (q.checks || []).filter((c) => c.passed);

    const warnBadge = $("mode2WarnBadge");
    if (failed.length > 0) {
      warnBadge.textContent = String(failed.length);
      warnBadge.classList.remove("hidden");
    } else {
      warnBadge.classList.add("hidden");
    }

    const issuesBox = $("failedIssuesBox");
    if (failed.length === 0) {
      issuesBox.innerHTML = `
        <div class="all-pass-banner">
          ${SVG.check}
          <span>全部 ${q.total_checks} 项视听规范与去 AI 味检查已通过</span>
        </div>
      `;
    } else {
      issuesBox.innerHTML = failed.map((c) => `
        <button type="button" class="issue-item" data-check-name="${escapeHtml(c.name)}">
          <div class="issue-item-head">
            ${SVG.alert}
            <span>${escapeHtml(c.name)}未达标</span>
          </div>
          <div class="issue-item-detail">${escapeHtml(c.detail || "")}</div>
        </button>
      `).join("");
    }

    $("passedSummary").textContent = `查看已通过的规范检查 (${passed.length} 项)`;
    $("passedList").innerHTML = passed.map((c) => `
      <div class="passed-item">
        <span class="passed-item-name">${SVG.check}<span>${escapeHtml(c.name)}</span></span>
        <span class="passed-item-detail" title="${escapeHtml(c.detail || "")}">${escapeHtml(c.detail || "")}</span>
      </div>
    `).join("");

    renderLocalDrafts();
  }

  function renderAutoFixBanner(snap) {
    const banner = $("autoFixBanner");
    if (!snap) {
      banner.classList.add("hidden");
      return;
    }
    const delta = snap.afterScore - snap.beforeScore;
    const sign = delta >= 0 ? `+${delta}` : String(delta);
    const items = (snap.appliedFixes || []).length > 0
      ? snap.appliedFixes.map((f) => `<li>${escapeHtml(f)}</li>`).join("")
      : `<li>文本已做规范化校验，未发现需要替换的违规词</li>`;

    banner.classList.remove("hidden");
    banner.innerHTML = `
      <div class="autofix-head">
        <span style="font-size:12px;font-weight:650;">自动修复结果</span>
        <span class="autofix-delta tabular">${snap.beforeScore} -> ${snap.afterScore} (${sign})</span>
      </div>
      <ul class="autofix-list">${items}</ul>
      ${snap.keptManualBoard ? '<p>已保留手工分镜（含镜头口播、排序、增删）。如需按新稿重新排分镜，请主动同步；同步会替换现有手工分镜。</p>' : ""}
      <button type="button" class="btn-undo-fix" id="btnUndoAutoFix">
        ${SVG.undo}
        <span>撤销本次修复</span>
      </button>
    `;

    $("btnUndoAutoFix").addEventListener("click", undoLastAutoFix);
  }

  function hideAutoFixBanner() {
    $("autoFixBanner").classList.add("hidden");
    $("autoFixBanner").innerHTML = "";
  }

  function undoLastAutoFix() {
    const snap = STATE.lastAutoFixSnapshot;
    const proj = getActiveProject();
    if (!snap || !proj || snap.projectId !== proj.id) return;
    if (assembleStructuredScript(proj) !== snap.afterScript) {
      showToast("文稿已有后续编辑，撤销会覆盖新内容；已保留当前草稿");
      return;
    }
    clearTimeout(STATE.auditTimer);
    ++STATE.auditSequence;
    STATE.lastAutoFixSnapshot = null;
    hideAutoFixBanner();
    Object.assign(proj, snap.scriptFields);
    // If no newer storyboard changes exist, restore the exact pre-fix board.
    // Otherwise preserve the latest hand edits rather than rolling them back.
    if (!snap.keptManualBoard && JSON.stringify(proj.storyboard) === snap.afterBoard &&
        Boolean(proj.storyboardDirty) === snap.afterDirty) {
      proj.storyboard = snap.beforeBoard;
      proj.storyboardDirty = snap.beforeDirty;
    }
    $("coverInput").value = proj.cover;
    $("summaryInput").value = proj.summary;
    $("voBodyInput").value = proj.voiceover;
    renderHuaziChips();
    updateCoverCounter();
    updateVoiceoverTelemetryAndPacing();
    updateEmptyDraftBanner();
    renderStoryboardView(proj.storyboard);
    scheduleSave();
    runAudit(false, { preserveStoryboard: true });
    showToast("已撤销本次文稿修复，保留手工分镜");
  }

  function locateForCheckName(checkName) {
    if (checkName === "长短句节奏") {
      const sentences = computeSentencesWithOffsets($("voBodyInput").value);
      const longest = sentences.find((s) => s.chars > 34) || sentences.sort((a, b) => b.chars - a.chars)[0];
      if (longest) {
        selectRangeInVoiceover(longest.start, longest.end);
        return;
      }
    }
    const mapKind = {
      "禁用词": "AI八股 / 禁用词",
      "虚假口语检测": "廉价口头禅",
      "电商味": "电商软广腔",
      "价格检测": "价格归属待人工确认",
    };
    const targetKind = mapKind[checkName];
    const matched = STATE.lastFlagged.find((f) => f.kind === targetKind) || STATE.lastFlagged[0];
    if (matched) {
      locatePhraseInVoiceover(matched.phrase);
    } else {
      $("voBodyInput").focus();
    }
  }

  /* ------------------------------------------------------------------------
     Mode 3: Inline-Editable 10-Field-Backed Production Grid
     ------------------------------------------------------------------------ */
  function renderStoryboardEmpty() {
    $("sbTableBody").innerHTML = "";
    $("sbEmptyState").classList.remove("hidden");
    $("sbTableCard").classList.add("hidden");
    $("sbStatShots").textContent = "0 镜";
    $("sbStatDur").textContent = "0 秒";
  }

  function updateStoryboardSummaryOnly(sb) {
    if (!sb) return;
    const m = sb.metadata || {};
    const shots = sb.shots || [];
    const totalSec = Math.round(shots.reduce((acc, s) => acc + (Number(s.duration) || 0), 0) * 10) / 10;
    m.shot_count = shots.length;
    m.total_duration_sec = totalSec;
    m.total_duration = `${Math.round(totalSec)}s`;

    $("sbStatShots").textContent = `${shots.length} 镜`;
    $("sbStatDur").textContent = `${totalSec} 秒`;

    // Update cumulative timecodes in DOM without losing focus
    let cursor = 0;
    const rows = $("sbTableBody").querySelectorAll("tr");
    shots.forEach((s, idx) => {
      const start = fmtTime(cursor);
      cursor += Number(s.duration || 0);
      const end = fmtTime(cursor);
      const row = rows[idx];
      if (row) {
        const tc = row.querySelector(".sb-timecode");
        if (tc) tc.textContent = `${start} - ${end}`;
      }
    });
  }

  const routes = {
    talking_head: ["实拍口播", ["studio_live"]],
    b_roll_video: ["AI 视频 B-roll", ["seedance", "kling"]],
    product_closeup: ["产品特写", ["kling", "seedance"]],
    motion_graphic: ["Vibe Motion 动效", ["vibe_motion"]],
  };
  const engines = {studio_live: "Studio", seedance: "Seedance", kling: "Kling", vibe_motion: "Vibe Motion"};

  function productionControls(shot) {
    const available = routes[shot.asset_type]?.[1] || [];
    const option = (key, label, selected) =>
      `<option value="${key}" ${key === selected ? "selected" : ""}>${label}</option>`;
    return `<div class="production-controls">
      <select data-field="asset_type" aria-label="镜头资产类型">
        <option value="">自动匹配</option>
        ${Object.entries(routes).map(([key, [name]]) => option(key, name, shot.asset_type)).join("")}
      </select>
      ${available.length ? `<select data-field="target_engine" aria-label="制片引擎" ${available.length === 1 ? "disabled" : ""}>
        ${available.map(key => option(key, engines[key], shot.target_engine)).join("")}
      </select>` : ""}
      <button type="button" data-op="preview">预览制片指令</button>
    </div>`;
  }


  async function extractErrorMessage(response, fallback) {
    try {
      const {detail} = await response.json();
      if (typeof detail === "string") return detail.trim() || fallback;
      if (Array.isArray(detail)) return detail.map(item => {
        const field = item.loc?.filter(name => name !== "body").join(".");
        return [field, item.msg].filter(Boolean).join(" ");
      }).filter(Boolean).join("；") || fallback;
    } catch { /* A proxy may return HTML or an empty response. */ }
    return fallback;
  }

  function bindTelemetry() {
    const modal = $("telemetryModal"), status = $("reviewStatus"), input = $("reviewJson");
    const platform = $("reviewPlatform"), category = $("reviewCategory"), board = $("reviewBoard");
    const commit = $("commitTelemetry"), findings = $("reviewFindings"), choices = $("reviewCandidates");
    const names = {douyin:"抖音", youtube:"YouTube", bilibili:"哔哩哔哩"};
    const evidence = {localized_observation:"局部观察", heuristic:"经验判断",
      video_level_hypothesis:"全片假设", comment_derived_hypothesis:"评论假设", insufficient_evidence:"证据不足"};
    let sample, analysis, revision = 0, busy = false;

    function reset() {
      revision++;
      analysis = null;
      findings.textContent = "分析后查看证据和对应镜头。";
      choices.textContent = "仅勾选并确认的真实数据规则会写入指定品类。";
      commit.disabled = true;
      status.textContent = "";
    }
    function updateCommit() {
      commit.disabled = busy || !analysis || analysis.is_demo || !category.value.trim()
        || !choices.querySelector("input:checked");
    }
    async function request(url, body) {
      const res = await fetch(url, body ? {method:"POST", headers:{"Content-Type":"application/json"},
        body:JSON.stringify(body)} : {});
      if (!res.ok) throw new Error(await extractErrorMessage(res, "复盘请求失败"));
      return res.json();
    }
    async function run(message, task) {
      if (busy) return;
      busy = true;
      const current = revision;
      status.textContent = message;
      const controls = modal.querySelectorAll("section button, section input, textarea, select");
      const enabled = [...controls].filter(el => !el.disabled);
      enabled.forEach(el => el.disabled = true);
      try {
        await task();
      } catch (error) {
        if (current === revision) status.textContent = error.message;
      } finally {
        enabled.forEach(el => el.disabled = false);
        busy = false;
        updateCommit();
      }
    }
    function load(data) {
      if (!data || typeof data !== "object" || Array.isArray(data)) throw new Error("请导入单条 JSON 对象");
      reset();
      if (data.platform) platform.value = data.platform;
      input.value = JSON.stringify(data, null, 2);
      status.textContent = data.is_demo ? "样例仅供演练，无法写入规则库。" : "请核对数据和分镜后开始归因。";
    }
    $("btnOpenTelemetry").onclick = () => {
      if (busy) return;
      reset();
      board.checked = false;
      board.disabled = !getActiveProject()?.storyboard?.shots?.length;
      category.value = getActiveProject()?.category || "";
      modal.showModal();
      run("正在读取连接状态...", async () => {
        const data = await request("/api/connectors");
        sample = data.demo_sample;
        $("connectorStatus").innerHTML = data.connectors.map(c =>
          `<span class="mono-pill">${escapeHtml(names[c.platform])} · ${c.available ? "可同步" : "仅 JSON"}</span>`).join("");
        status.textContent = "留存率和完播率使用 0 到 1 的小数。";
      });
    };
    for (const el of [platform, input, board, $("reviewLlm")]) el.oninput = reset;
    category.oninput = choices.onchange = updateCommit;
    $("loadTelemetryDemo").onclick = () => {
      if (sample) load(sample);
      else status.textContent = "未获取样例，请重新打开复盘。";
    };
    $("reviewFile").onchange = e => {
      const file = e.target.files[0];
      e.target.value = "";
      if (!file) return;
      reset();
      run("正在导入...", async () => load(JSON.parse((await file.text()).replace(/^\uFEFF/, ""))));
    };
    $("reviewVideo").oninput = reset;
    $("syncTelemetry").onclick = () => {
      reset();
      run("正在只读同步...", async () =>
        load(await request("/api/telemetry/sync", {platform:platform.value, video_id:$("reviewVideo").value.trim()})));
    };
    $("analyzeTelemetry").onclick = () => {
      reset();
      run("正在分析...", async () => {
        const metrics = JSON.parse(input.value);
        if (!metrics || typeof metrics !== "object" || Array.isArray(metrics)) throw new Error("请填写 JSON 对象");
        metrics.platform = platform.value;
        const data = await request("/api/telemetry/analyze", {metrics,
          storyboard:board.checked ? getActiveProject().storyboard : null, use_llm:$("reviewLlm").checked});
        analysis = data;
        category.value = data.category || getActiveProject()?.category || "";
        findings.innerHTML = `<strong>${escapeHtml(data.title)}</strong>` +
          data.warnings.map(w => `<p>${escapeHtml(w)}</p>`).join("") +
          (data.findings.map(f => `<article class="review-card">
            <b>${escapeHtml(f.title)}</b> · ${escapeHtml(evidence[f.evidence_strength])}
            <p>${escapeHtml(f.detail)} ${escapeHtml(f.matched_shot_ids.join(" · "))}</p></article>`).join("")
            || "<p>现有指标未触发诊断，请核对留存、完播或评论数据。</p>") +
          (data.llm_notes ? `<p>${escapeHtml(data.llm_notes)}</p>` : "");
        choices.innerHTML = data.candidates.map(c => `<label class="review-card">
          <input type="checkbox" value="${escapeHtml(c.candidate_id)}" ${c.persistable ? "" : "disabled"}>
          ${escapeHtml(c.description)}</label>`).join("") || "暂无候选规则";
        status.textContent = data.is_demo ? "演练模式，禁止写入。" : "确认后将保存所选规则。";
        findings.parentElement.scrollIntoView({block:"nearest"});
      });
    };
    commit.onclick = () => run("正在保存...", async () => {
      const result = await request("/api/telemetry/commit", {analysis_id:analysis.analysis_id,
        category_override:category.value.trim(),
        candidate_ids:[...choices.querySelectorAll("input:checked")].map(el => el.value)});
      status.textContent = `已写入 ${result.committed_count} 条，重复跳过 ${result.skipped_duplicate_count} 条。`;
      choices.querySelectorAll("input").forEach(el => el.checked = false);
    });
  }

  async function productionRequest(action) {
    const board = getActiveProject()?.storyboard;
    if (!board?.shots?.length) throw new Error("请先添加分镜");
    const response = await fetch("/api/production/" + action, {
      method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({storyboard: board, category: getActiveProject()?.category || ""}),
    });
    if (!response.ok) throw new Error(await extractErrorMessage(response, "制片失败"));
    return response;
  }

  async function downloadBundle() {
    try {
      const blob = await (await productionRequest("bundle")).blob();
      const link = document.createElement("a");
      link.href = URL.createObjectURL(blob);
      link.download = "production.zip";
      link.click();
      setTimeout(() => URL.revokeObjectURL(link.href), 30000);
    } catch (error) {
      if ($("productionDrawer").open) $("productionStatus").textContent = error.message;
      else showToast(error.message);
    }
  }

  let previewSequence = 0;

  async function previewProduction(idx) {
    const drawer = $("productionDrawer");
    drawer.showModal();
    $("productionStatus").textContent = "正在编译...";
    $("productionGuidance").hidden = true;
    $("copyProduction").disabled = true;
    for (const id of ["productionSpec", "productionRoute", "productionCue"]) $(id).textContent = "";
    const request = ++previewSequence;
    try {
      const result = await (await productionRequest("preview")).json();
      if (request !== previewSequence || !drawer.open) return;
      const shot = result.ir.shots[idx];
      const instruction = shot.compiled_prompt || shot.motion_spec;
      $("productionRoute").textContent = `#${idx + 1} · ${routes[shot.asset_type][0]} · ${engines[shot.target_engine]}`;
      $("productionSpec").textContent = instruction ? JSON.stringify(instruction, null, 2)
        : [shot.visual, shot.jingbie, shot.yunjing, shot.lighting, shot.notes].filter(Boolean).join("\n") || "实拍口播";
      const cueIndex = result.ir.shots.slice(0, idx).filter(s => s.voiceover.trim()).length;
      $("productionCue").textContent = shot.voiceover.trim()
        ? result.subtitles.split(/\r?\n\r?\n/)[cueIndex] : "本镜无口播";
      $("guidanceCards").innerHTML = (result.guidance || []).map(rule =>
        `<article class="review-card"><b>${escapeHtml(rule.rule_name)}</b><p>${escapeHtml(rule.description)}</p></article>`).join("");
      $("productionGuidance").hidden = !result.guidance?.length;
      $("copyProduction").disabled = false;
      $("productionStatus").textContent = "";
    } catch (error) {
      if (request === previewSequence) $("productionStatus").textContent = error.message;
    }
  }

  function renderStoryboardView(sb) {
    const normalized = normalizeClientStoryboard(sb);
    const proj = getActiveProject();
    if (proj) proj.storyboard = normalized;

    if (!normalized || !normalized.shots || normalized.shots.length === 0) {
      renderStoryboardEmpty();
      return;
    }

    $("sbEmptyState").classList.add("hidden");
    $("sbTableCard").classList.remove("hidden");

    const m = normalized.metadata || {};
    $("sbTitleHeading").textContent = `${m.product_name || proj?.title || "当前项目"} · 拍摄执行分镜表`;
    $("sbSubHeading").textContent = `创作母体：${m.archetype_title || ""} · 执笔人设：${m.persona || proj?.persona || ""}`;
    $("sbStatShots").textContent = `${m.shot_count} 镜`;
    $("sbStatDur").textContent = `${m.total_duration_sec} 秒`;
    $("sbLightingDesc").textContent = m.lighting_setup || "主灯:右前45°柔光箱 | 辅灯:左侧补光(主辅比3:1) | 色温:5600K";

    let cursor = 0;
    $("sbTableBody").innerHTML = normalized.shots.map((s, idx) => {
      const start = fmtTime(cursor);
      cursor += Number(s.duration || 0);
      const end = fmtTime(cursor);
      const numStr = String(idx + 1).padStart(2, "0");

      return `
        <tr data-shot-idx="${idx}">
          <td>
            <div class="sb-shot-id tabular">#${numStr}</div>
            <div class="sb-timecode tabular">${start} - ${end}</div>
            <label class="sb-dur-wrap">
              <input type="number" step="0.5" min="0.5" max="60"
                     class="sb-dur-input tabular"
                     data-field="duration"
                     value="${escapeHtml(s.duration)}"
                     aria-label="镜头 ${numStr} 时长(秒)" />
              <span>s</span>
            </label>
          </td>
          <td>
            <div class="sb-cell-stack">
              <span class="sb-mini-label">景别 · 运镜</span>
              <input type="text"
                     class="sb-input sb-input-shot"
                     list="shotTypePresets"
                     data-field="shot_type"
                     value="${escapeHtml(s.shot_type)}"
                     placeholder="如：特写·推" />
            </div>
          </td>
          <td>
            <div class="sb-cell-stack">
              <textarea class="sb-textarea" rows="3"
                        data-field="visual"
                        placeholder="画面拍摄指导...">${escapeHtml(s.visual)}</textarea>
              <input type="text"
                     class="sb-input sb-input-hook"
                     data-field="ai_hook_prompt"
                     value="${escapeHtml(s.ai_hook_prompt)}"
                     placeholder="AI视觉钩子 / 切镜锚点..." />
              ${productionControls(s)}
            </div>
          </td>
          <td>
            <div class="sb-cell-stack">
              <textarea class="sb-textarea" rows="3"
                        data-field="voiceover"
                        placeholder="对应口播台词...">${escapeHtml(s.voiceover)}</textarea>
              <input type="text"
                     class="sb-input sb-input-huazi"
                     data-field="huazi"
                     value="${escapeHtml(s.huazi)}"
                     placeholder="屏幕花字（选填）" />
            </div>
          </td>
          <td>
            <div class="sb-cell-stack">
              <input type="text"
                     class="sb-input sb-input-meta"
                     data-field="audio"
                     value="${escapeHtml(s.audio)}"
                     placeholder="音效 / 声画提示" />
              <input type="text"
                     class="sb-input sb-input-meta"
                     data-field="lighting"
                     value="${escapeHtml(s.lighting)}"
                     placeholder="灯光 / 机位说明" />
              <input type="text"
                     class="sb-input sb-input-meta"
                     data-field="notes"
                     value="${escapeHtml(s.notes)}"
                     placeholder="拍摄备注" />
            </div>
          </td>
          <td>
            <div class="sb-ops-grid">
              <button type="button" class="sb-op-btn" data-op="up" title="上移镜头" aria-label="上移镜头">${SVG.arrowUp}</button>
              <button type="button" class="sb-op-btn" data-op="down" title="下移镜头" aria-label="下移镜头">${SVG.arrowDown}</button>
              <button type="button" class="sb-op-btn" data-op="insert" title="在下方插入镜头" aria-label="在下方插入镜头">${SVG.plus}</button>
              <button type="button" class="sb-op-btn danger" data-op="delete" title="删除镜头" aria-label="删除镜头">${SVG.x}</button>
            </div>
          </td>
        </tr>
      `;
    }).join("");
  }

  function handleStoryboardFieldEdit(idx, field, value) {
    const proj = getActiveProject();
    if (!proj || !proj.storyboard || !proj.storyboard.shots[idx]) return;
    const shot = proj.storyboard.shots[idx];

    if (field === "asset_type") {
      shot.asset_type = value || undefined;
      shot.target_engine = routes[value]?.[1][0];
      renderStoryboardView(proj.storyboard);
    } else if (field === "duration") {
      const parsed = Math.max(0.5, Math.round((parseFloat(value) || 0.5) * 10) / 10);
      shot.duration = parsed;
      updateStoryboardSummaryOnly(proj.storyboard);
    } else if (field === "shot_type") {
      const sp = splitShotType(value);
      shot.shot_type = value;
      shot.jingbie = sp.jingbie;
      shot.yunjing = sp.yunjing;
    } else if (field === "visual") {
      shot.visual = value;
      shot.visual_description = value;
    } else if (field === "ai_hook_prompt") {
      shot.ai_hook_prompt = value;
      shot.visual_hook = value;
    } else if (field === "huazi") {
      shot.huazi = value;
      shot.on_screen_text = value;
    } else if (field === "audio") {
      shot.audio = value;
      shot.sound_effects = value;
    } else {
      shot[field] = value;
    }

    proj.storyboardDirty = true;
    scheduleSave();
  }

  function makeBlankShot(idx) {
    return normalizeClientShot({
      shot_number: idx,
      jingbie: "中近景",
      yunjing: "定",
      shot_type: "中近景·定",
      visual: "展示核心主体细节或主讲人正面清晰出镜",
      ai_hook_prompt: "平滑动作切镜",
      voiceover: "",
      duration: 3.0,
      huazi: "",
      audio: "",
      lighting: "",
      notes: "",
    }, idx);
  }

  function ensureStoryboardObject(proj) {
    if (!proj.storyboard) {
      const arch = getCurrentArchetype();
      proj.storyboard = {
        metadata: {
          product_name: proj.productName || proj.title || "未命名项目",
          title: proj.cover || proj.productName || proj.title || "未命名项目",
          archetype: proj.archetypeId,
          archetype_title: arch?.title || "",
          persona: proj.persona,
          lighting_setup: arch?.storyboard_preset?.lighting_default || "主灯:右前45°柔光箱 | 辅灯:左侧补光(主辅比3:1) | 色温:5600K",
        },
        shots: [],
      };
    }
    return proj.storyboard;
  }

  function addShotAt(insertIndex) {
    const proj = getActiveProject();
    if (!proj) return;
    const sb = ensureStoryboardObject(proj);
    const pos = typeof insertIndex === "number" ? insertIndex : sb.shots.length;
    sb.shots.splice(pos, 0, makeBlankShot(pos + 1));
    proj.storyboardDirty = true;
    renderStoryboardView(sb);
    scheduleSave();
    showToast(`已新增镜头 #${String(pos + 1).padStart(2, "0")}`);
  }

  function handleShotRowOp(idx, op) {
    const proj = getActiveProject();
    if (!proj || !proj.storyboard) return;
    const shots = proj.storyboard.shots;
    if (op === "up" && idx > 0) {
      [shots[idx - 1], shots[idx]] = [shots[idx], shots[idx - 1]];
    } else if (op === "down" && idx < shots.length - 1) {
      [shots[idx + 1], shots[idx]] = [shots[idx], shots[idx + 1]];
    } else if (op === "insert") {
      addShotAt(idx + 1);
      return;
    } else if (op === "delete") {
      shots.splice(idx, 1);
    } else {
      return;
    }
    proj.storyboardDirty = true;
    renderStoryboardView(proj.storyboard);
    scheduleSave();
  }

  async function resyncStoryboardFromScript() {
    const proj = getActiveProject();
    if (!proj) return;
    if (!(proj.voiceover || "").trim()) {
      showToast("当前口播稿为空，无法同步分镜");
      return;
    }
    if (proj.storyboardDirty && !window.confirm("重新同步将替换现有手工分镜（含编辑、排序及增删）。确定继续？建议先导出备份。")) return;
    if (await runAudit(false, { forceResync: true })) {
      STATE.lastAutoFixSnapshot = null;
      hideAutoFixBanner();
      showToast("已按当前口播稿重新同步分镜表");
    }
  }

  async function exportDeliverable(kind) {
    const proj = getActiveProject();
    if (!proj) return;
    const fullText = assembleStructuredScript(proj);
    if (!fullText.trim()) {
      showToast("文稿为空，请先完成口播编写");
      return;
    }

    if (kind === "xlsx" && proj.storyboardDirty && !proj.storyboard?.shots?.length) {
      showToast("手工分镜为空，请先新增镜头或主动重新同步后再导出");
      return;
    }
    const sbPayload = proj.storyboard && proj.storyboard.shots?.length
      ? normalizeClientStoryboard(proj.storyboard)
      : null;

    showToast(kind === "xlsx" ? "正在生成 10 列 .xlsx 分镜表..." : "正在生成排版 .docx 脚本...");

    try {
      const res = await fetch("/api/export", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          script_text: fullText,
          product_name: proj.productName || proj.title || "赛博瑞项目",
          archetype_id: proj.archetypeId,
          persona: proj.persona,
          key_points: proj.keyPoints,
          storyboard: sbPayload,
        }),
      });
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      const url = kind === "xlsx" ? data.xlsx_url : data.docx_url;
      const filename = kind === "xlsx" ? data.xlsx_filename : data.docx_filename;
      window.location.href = url;
      showToast(`已触发下载：${filename}`);
    } catch (err) {
      showToast(`导出失败：${err.message || "请检查后端服务"}`);
    }
  }

  /* ------------------------------------------------------------------------
     Presets & Stress-Test AI Draft
     ------------------------------------------------------------------------ */
  async function loadPreset(archId) {
    const p = STATE.meta?.demo_presets?.[archId];
    if (!p) return;

    // Reuse existing draft for this preset if present, or create a clean local draft
    let proj = STATE.projects.find((item) => item.presetId === archId);
    if (!proj) {
      const parsed = parseRawScript(p.demo_script);
      proj = createEmptyProject({
        title: p.product_name,
        presetId: archId,
        archetypeId: archId,
        domainId: p.domain,
        category: p.category,
        persona: p.persona,
        productName: p.product_name,
        keyPoints: p.key_points,
        price: p.price,
        durationMinutes: p.duration_minutes || 1.0,
        cover: parsed.cover,
        summary: parsed.summary,
        voiceover: parsed.voiceover,
        huaziChips: parsed.huaziChips,
      });
      STATE.projects.unshift(proj);
    }

    STATE.activeProjectId = proj.id;
    STATE.lastAutoFixSnapshot = null;
    hideAutoFixBanner();
    hydrateUiFromProject(proj);
    goStep(2);
    persistProjectsNow();
    await Promise.all([
      fetchRagChunksForProject(proj),
      runAudit(false, { preserveStoryboard: Boolean(proj.storyboardDirty) }),
    ]);
    showToast(`已切换至范本「${p.product_name}」`);
  }

  function startNewBlankProject() {
    const fresh = createEmptyProject();
    STATE.projects.unshift(fresh);
    STATE.activeProjectId = fresh.id;
    STATE.lastAutoFixSnapshot = null;
    hideAutoFixBanner();
    hydrateUiFromProject(fresh);
    goStep(1);
    persistProjectsNow();
    $("productInput").focus();
    showToast("已新建创作项目");
  }

  async function injectBadAiDraft() {
    const badScript = [
      "封面：全网第一磁轴键盘震撼上市",
      "简介：全方位赋能你的极致电竞体验",
      "家人们谁懂啊，有一说一今天给大家带来一款全新升级、震撼上市的全网第一磁轴键盘，售价只要399元！",
      "首先，它采用了先进的霍尔传感器技术，配备了全铝机身，为用户带来前所未有的体验与极致体验。",
      "此外，在日常使用的同时，这一设计标志着国产外设的至关重要突破，真就绝了，闭眼入包不后悔！",
      "总而言之，综上所述，这款键盘非常出色，完美无缺，不容错过！",
      "花字：全铝磁轴键盘",
    ].join("\n");

    const parsed = parseRawScript(badScript);
    const proj = createEmptyProject({
      title: "AI 烂稿质检对比实验",
      archetypeId: "review_commercial",
      domainId: "tech_digital",
      category: "keyboard",
      persona: "硬核实测派",
      productName: "极光 K75 磁轴键盘（质检实验）",
      keyPoints: "0.02mm急停触发, 全铝机身, 网页驱动免安装",
      price: "399元",
      durationMinutes: 1.0,
      cover: parsed.cover,
      summary: parsed.summary,
      voiceover: parsed.voiceover,
      huaziChips: parsed.huaziChips,
    });

    STATE.projects.unshift(proj);
    STATE.activeProjectId = proj.id;
    STATE.lastAutoFixSnapshot = null;
    hideAutoFixBanner();
    hydrateUiFromProject(proj);
    goStep(2);
    persistProjectsNow();
    await runAudit(false, { preserveStoryboard: false });
    showToast("已注入典型 AI 八股软广稿，可点击定位芯片或右侧「一键去 AI 味」");
  }

  /* ------------------------------------------------------------------------
     Full-Screen Teleprompter Overlay
     ------------------------------------------------------------------------ */
  function openTeleprompter() {
    const proj = getActiveProject();
    const rawVo = proj ? (proj.voiceover || "") : "";
    const sentences = computeSentencesWithOffsets(rawVo);
    if (sentences.length === 0) {
      showToast("当前口播正文为空，请先编写文稿再打开提词器");
      return;
    }

    const arch = getCurrentArchetype();
    STATE.tp.rateCpm = arch ? arch.speaking_rate_cpm : 285;
    $("tpRateSlider").value = String(STATE.tp.rateCpm);
    $("tpRateValue").textContent = `${STATE.tp.rateCpm} 字/分`;

    const chips = proj.huaziChips || [];
    const stepStride = chips.length > 0 ? Math.max(1, Math.floor(sentences.length / chips.length)) : 0;

    $("tpContent").innerHTML = sentences.map((s, idx) => {
      let matchedCue = "";
      if (proj.storyboard && proj.storyboard.shots && proj.storyboard.shots[idx]?.huazi) {
        matchedCue = proj.storyboard.shots[idx].huazi;
      } else if (chips.length > 0 && stepStride > 0 && idx % stepStride === 0) {
        matchedCue = chips[Math.floor(idx / stepStride)] || "";
      }
      const cueHtml = matchedCue
        ? `<div><span class="tp-huazi-cue">花字提示 · ${escapeHtml(matchedCue)}</span></div>`
        : "";
      return `
        <div class="tp-sentence ${idx === 0 ? "active" : ""}" data-tp-idx="${idx}">
          <div>${escapeHtml(s.text)}</div>
          ${cueHtml}
        </div>
      `;
    }).join("");

    STATE.tp.open = true;
    STATE.tp.playing = false;
    STATE.tp.elapsedSec = 0;
    STATE.tp.lastTs = 0;
    updateTpPlayUi();
    $("tpProgressInfo").textContent = "00:00";
    $("teleprompterOverlay").classList.remove("hidden");
    $("tpScroller").scrollTop = 0;
    highlightActiveTpSentence();
  }

  function closeTeleprompter() {
    STATE.tp.open = false;
    stopTpPlayback();
    $("teleprompterOverlay").classList.add("hidden");
  }

  function updateTpPlayUi() {
    $("tpIconPlay").classList.toggle("hidden", STATE.tp.playing);
    $("tpIconPause").classList.toggle("hidden", !STATE.tp.playing);
    $("tpPlayLabel").textContent = STATE.tp.playing ? "暂停滚动" : "开始滚动";
  }

  function toggleTpPlayback() {
    if (!STATE.tp.open) return;
    if (STATE.tp.playing) {
      stopTpPlayback();
    } else {
      STATE.tp.playing = true;
      STATE.tp.lastTs = performance.now();
      updateTpPlayUi();
      STATE.tp.rafId = requestAnimationFrame(tpTick);
    }
  }

  function stopTpPlayback() {
    STATE.tp.playing = false;
    if (STATE.tp.rafId) {
      cancelAnimationFrame(STATE.tp.rafId);
      STATE.tp.rafId = null;
    }
    updateTpPlayUi();
  }

  function resetTeleprompter() {
    stopTpPlayback();
    STATE.tp.elapsedSec = 0;
    $("tpScroller").scrollTop = 0;
    $("tpProgressInfo").textContent = "00:00";
    highlightActiveTpSentence();
  }

  function tpTick(now) {
    if (!STATE.tp.playing) return;
    const dt = Math.min(0.1, (now - STATE.tp.lastTs) / 1000);
    STATE.tp.lastTs = now;
    STATE.tp.elapsedSec += dt;

    const scroller = $("tpScroller");
    const fontScale = STATE.tp.fontSize === "lg" ? 1.25 : STATE.tp.fontSize === "sm" ? 0.8 : 1.0;
    const pxPerSec = (STATE.tp.rateCpm / 285) * 62 * fontScale;
    scroller.scrollTop += pxPerSec * dt;

    $("tpProgressInfo").textContent = fmtTime(STATE.tp.elapsedSec);
    highlightActiveTpSentence();

    if (scroller.scrollTop + scroller.clientHeight >= scroller.scrollHeight - 2) {
      stopTpPlayback();
      return;
    }
    STATE.tp.rafId = requestAnimationFrame(tpTick);
  }

  function highlightActiveTpSentence() {
    const stageRect = $("tpStage").getBoundingClientRect();
    const eyelineY = stageRect.top + stageRect.height * 0.38;
    const nodes = $("tpContent").querySelectorAll(".tp-sentence");
    let bestNode = null;
    let bestDist = Infinity;
    nodes.forEach((node) => {
      const r = node.getBoundingClientRect();
      const center = r.top + Math.min(r.height * 0.4, 40);
      const dist = Math.abs(center - eyelineY);
      if (dist < bestDist) {
        bestDist = dist;
        bestNode = node;
      }
    });
    nodes.forEach((n) => n.classList.toggle("active", n === bestNode));
  }

  /* ------------------------------------------------------------------------
     Modals: Knowledge Base & MCP Status / RAG Methodology Drawer
     ------------------------------------------------------------------------ */
  function openModal(title, htmlContent) {
    $("modalTitle").textContent = title;
    $("modalBody").innerHTML = htmlContent;
    $("modalBackdrop").classList.remove("hidden");
  }

  function closeModal() {
    $("modalBackdrop").classList.add("hidden");
  }

  function openEngineStatusModal() {
    const m = STATE.meta || {};
    const html = `
      <div class="kv-grid">
        <div class="kv-card">
          <span>Studio 版本</span>
          <strong class="tabular">v${escapeHtml(m.version || "2.0.0")}</strong>
        </div>
        <div class="kv-card">
          <span>LanceDB 知识切片</span>
          <strong class="tabular">${m.kb_chunks ?? 0} 条</strong>
        </div>
        <div class="kv-card">
          <span>大语言模型状态</span>
          <strong>${m.llm_configured ? escapeHtml(m.llm_model || "DeepSeek") : "本地离线演示模式"}</strong>
        </div>
        <div class="kv-card">
          <span>向量检索后端</span>
          <strong class="tabular">${escapeHtml(m.embedding_provider || "lexical")} (${m.embedding_dim || 0}d)</strong>
        </div>
      </div>
      <div class="rag-chunk-card">
        <div class="rag-chunk-head">
          <strong>MCP Server 协议就绪 (saiborui-mcp)</strong>
          <span class="mono-pill">8 Tools</span>
        </div>
        <div class="rag-chunk-body">
          已注册工具：<code>list_content_packs</code> · <code>search_knowledge</code> · <code>generate_video_script</code> · <code>audit_video_script</code> · <code>export_video_deliverables</code> · <code>record_creator_feedback</code> · <code>compile_production_bundle</code> · <code>analyze_publish_telemetry</code>。可在 Claude Desktop / Cursor 中直接调用本地知识库与质检引擎。
        </div>
      </div>
    `;
    openModal("本地知识库 & MCP 服务状态", html);
  }

  function openRagDrawerModal() {
    const proj = getActiveProject();
    const chunks = proj?.ragChunks || [];
    if (chunks.length === 0) {
      openModal("引用的知识库方法论", `<div class="draft-empty-hint">当前项目尚未触发知识库检索，请先生成初稿或切换预设范本。</div>`);
      return;
    }
    const html = chunks.map((c) => `
      <div class="rag-chunk-card">
        <div class="rag-chunk-head">
          <strong>${escapeHtml(c.source_file || "知识库文档")}</strong>
          <span class="mono-pill tabular">相关度 ${(Number(c.score || 0) * 100).toFixed(0)}%</span>
        </div>
        <div class="rag-chunk-body">${escapeHtml(c.snippet || "")}</div>
      </div>
    `).join("");
    openModal(`引用的知识库方法论 (${chunks.length})`, html);
  }

  /* ------------------------------------------------------------------------
     Event Wiring & Global Keyboard Shortcuts
     ------------------------------------------------------------------------ */
  function bindEvents() {
    bindTelemetry();
    // Sidebar controls
    $("btnToggleSidebar").addEventListener("click", toggleSidebar);
    $("btnThemeToggle").addEventListener("click", toggleTheme);
    $("btnNewProject").addEventListener("click", startNewBlankProject);
    $("btnInjectBadDraft").addEventListener("click", injectBadAiDraft);
    $("btnEngineModal").addEventListener("click", openEngineStatusModal);

    // Local Drafts click & delete delegation
    $("localDraftList").addEventListener("click", (e) => {
      const delBtn = e.target.closest("[data-delete-id]");
      if (delBtn) {
        e.stopPropagation();
        deleteProject(delBtn.dataset.deleteId);
        return;
      }
      const item = e.target.closest("[data-draft-id]");
      if (item) {
        switchProject(item.dataset.draftId);
      }
    });

    // Presets click delegation
    $("presetNavList").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-preset-id]");
      if (btn) loadPreset(btn.dataset.presetId);
    });

    // Topbar project inline rename
    $("topProjectTitleInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.title = e.target.value;
      if (!proj.productName) {
        proj.productName = e.target.value;
        $("productInput").value = e.target.value;
      }
      scheduleSave();
    });

    // Mode Switcher
    [1, 2, 3].forEach((n) => {
      $(`tabStep${n}`).addEventListener("click", () => goStep(n));
    });

    $("btnOpenTeleprompter").addEventListener("click", openTeleprompter);
    $("btnSkipToEditor").addEventListener("click", () => goStep(2));

    // Mode 1: Brief inputs
    $("archetypeCards").addEventListener("click", (e) => {
      const card = e.target.closest("[data-arch-id]");
      if (!card) return;
      const proj = getActiveProject();
      if (!proj) return;
      proj.archetypeId = card.dataset.archId;
      const arch = STATE.meta?.packs?.archetypes?.find((a) => a.id === proj.archetypeId);
      if (arch) proj.persona = arch.default_persona;
      renderArchetypeCards();
      updateVoiceoverTelemetryAndPacing();
      scheduleSave();
    });

    $("personaPills").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-persona]");
      if (!btn) return;
      const proj = getActiveProject();
      if (!proj) return;
      proj.persona = btn.dataset.persona;
      renderPersonaPills();
      scheduleSave();
    });

    $("durationPills").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-dur]");
      if (!btn) return;
      const proj = getActiveProject();
      if (!proj) return;
      proj.durationMinutes = Number(btn.dataset.dur);
      selectDurationUi(proj.durationMinutes);
      scheduleSave();
    });

    $("productInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.productName = e.target.value;
      proj.title = e.target.value.trim() || "未命名创作项目";
      $("topProjectTitleInput").value = proj.title;
      scheduleSave();
    });

    $("keyPointsInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.keyPoints = e.target.value;
      scheduleSave();
    });

    $("priceInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.price = e.target.value;
      scheduleSave();
    });

    $("domainSelect").addEventListener("change", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.domainId = e.target.value;
      const dom = STATE.meta?.packs?.domains?.find((d) => d.id === proj.domainId);
      if (dom && dom.categories?.length) {
        proj.category = dom.categories[0];
        $("categoryInput").value = proj.category;
      }
      scheduleSave();
    });

    $("categoryInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.category = e.target.value;
      scheduleSave();
    });

    // Mode 1: Topic Radar filter & click
    $("radarFilterBar").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-group]");
      if (!btn) return;
      STATE.radarGroup = btn.dataset.group;
      document.querySelectorAll("#radarFilterBar .filter-chip").forEach((el) => {
        el.classList.toggle("active", el.dataset.group === STATE.radarGroup);
      });
      renderTopicRadar();
    });

    $("topicRadarList").addEventListener("click", (e) => {
      const card = e.target.closest("[data-topic-idx]");
      if (!card) return;
      const items = $("topicRadarList")._items || [];
      const topic = items[Number(card.dataset.topicIdx)];
      if (topic) applyTopicFromRadar(topic);
    });

    // Mode 2: Editorial Sheet inputs
    $("coverInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.cover = e.target.value;
      updateCoverCounter();
      scheduleSave();
      scheduleLiveAudit();
    });

    $("summaryInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.summary = e.target.value;
      scheduleSave();
      scheduleLiveAudit();
    });

    $("voBodyInput").addEventListener("input", (e) => {
      const proj = getActiveProject();
      if (!proj) return;
      proj.voiceover = e.target.value;
      updateVoiceoverTelemetryAndPacing();
      updateEmptyDraftBanner();
      scheduleSave();
      scheduleLiveAudit();
    });

    $("btnEmptyGoBrief").addEventListener("click", () => goStep(1));
    $("btnEmptyLoadSample").addEventListener("click", () => loadPreset("review_commercial"));

    // Click-to-locate violations
    $("violationBar").addEventListener("click", (e) => {
      const chip = e.target.closest("[data-phrase]");
      if (chip) locatePhraseInVoiceover(chip.dataset.phrase);
    });

    // Sentence pacing strip toggle & click-to-select
    $("btnTogglePacing").addEventListener("click", () => {
      const btn = $("btnTogglePacing");
      const expanded = btn.getAttribute("aria-expanded") === "true";
      btn.setAttribute("aria-expanded", expanded ? "false" : "true");
      $("pacingPills").classList.toggle("hidden", expanded);
    });

    $("pacingPills").addEventListener("click", (e) => {
      const pill = e.target.closest("[data-start]");
      if (!pill) return;
      selectRangeInVoiceover(Number(pill.dataset.start), Number(pill.dataset.end));
    });

    // Tokenized Huazi chips
    $("huaziChipInput").addEventListener("keydown", (e) => {
      if (e.key === "Enter" || e.key === "|") {
        e.preventDefault();
        addHuaziChipFromInput();
      } else if (e.key === "Backspace" && !$("huaziChipInput").value) {
        const proj = getActiveProject();
        if (proj && proj.huaziChips.length > 0) {
          proj.huaziChips.pop();
          renderHuaziChips();
          scheduleSave();
          scheduleLiveAudit();
        }
      }
    });

    $("huaziChipInput").addEventListener("blur", addHuaziChipFromInput);

    $("huaziChipList").addEventListener("click", (e) => {
      const rm = e.target.closest("[data-chip-idx]");
      if (!rm) return;
      const proj = getActiveProject();
      if (!proj) return;
      proj.huaziChips.splice(Number(rm.dataset.chipIdx), 1);
      renderHuaziChips();
      scheduleSave();
      scheduleLiveAudit();
    });

    $("btnOpenRagDrawer").addEventListener("click", openRagDrawerModal);

    // Inspector Auto-Fix & clickable failed checks
    $("btnAutoFix").addEventListener("click", () => runAudit(true));

    $("failedIssuesBox").addEventListener("click", (e) => {
      const item = e.target.closest("[data-check-name]");
      if (item) locateForCheckName(item.dataset.checkName);
    });

    // Mode 3: Storyboard actions & inline editing
    $("btnAddShot").addEventListener("click", () => addShotAt());
    $("btnEmptyAddShot").addEventListener("click", () => addShotAt(0));
    $("btnResyncStoryboard").addEventListener("click", resyncStoryboardFromScript);
    $("btnEmptySyncSb").addEventListener("click", resyncStoryboardFromScript);

    $("sbTableBody").addEventListener("input", (e) => {
      const fieldEl = e.target.closest("[data-field]");
      const row = e.target.closest("tr[data-shot-idx]");
      if (!fieldEl || !row) return;
      handleStoryboardFieldEdit(Number(row.dataset.shotIdx), fieldEl.dataset.field, fieldEl.value);
    });

    $("sbTableBody").addEventListener("click", (e) => {
      const opBtn = e.target.closest("[data-op]");
      const row = e.target.closest("tr[data-shot-idx]");
      if (!opBtn || !row) return;
      if (opBtn.dataset.op === "preview") return previewProduction(Number(row.dataset.shotIdx));
      handleShotRowOp(Number(row.dataset.shotIdx), opBtn.dataset.op);
    });

    $("downloadProduction").addEventListener("click", downloadBundle);
    $("copyProduction").addEventListener("click", async () => {
      try {
        await navigator.clipboard.writeText($("productionSpec").textContent);
        $("productionStatus").textContent = "已复制指令";
      } catch {
        $("productionStatus").textContent = "无法访问剪贴板，请手动复制";
      }
    });

    // Teleprompter controls
    $("btnTpPlayPause").addEventListener("click", toggleTpPlayback);
    $("btnTpReset").addEventListener("click", resetTeleprompter);
    $("btnTpClose").addEventListener("click", closeTeleprompter);

    $("tpRateSlider").addEventListener("input", (e) => {
      STATE.tp.rateCpm = Number(e.target.value);
      $("tpRateValue").textContent = `${STATE.tp.rateCpm} 字/分`;
    });

    $("tpFontGroup").addEventListener("click", (e) => {
      const btn = e.target.closest("[data-size]");
      if (!btn) return;
      STATE.tp.fontSize = btn.dataset.size;
      document.querySelectorAll("#tpFontGroup .tp-seg-btn").forEach((el) => {
        el.classList.toggle("active", el.dataset.size === STATE.tp.fontSize);
      });
      $("tpContent").classList.remove("size-sm", "size-md", "size-lg");
      $("tpContent").classList.add(`size-${STATE.tp.fontSize}`);
    });

    $("btnTpMirror").addEventListener("click", () => {
      STATE.tp.mirrored = !STATE.tp.mirrored;
      $("btnTpMirror").classList.toggle("active", STATE.tp.mirrored);
      $("btnTpMirror").setAttribute("aria-pressed", STATE.tp.mirrored ? "true" : "false");
      $("tpContent").classList.toggle("mirrored", STATE.tp.mirrored);
    });

    $("tpScroller").addEventListener("scroll", () => {
      if (STATE.tp.open) highlightActiveTpSentence();
    });

    $("tpContent").addEventListener("click", (e) => {
      const s = e.target.closest(".tp-sentence");
      if (!s) return;
      const stageRect = $("tpStage").getBoundingClientRect();
      const sRect = s.getBoundingClientRect();
      $("tpScroller").scrollTop += sRect.top - (stageRect.top + stageRect.height * 0.36);
      highlightActiveTpSentence();
    });

    // Modal close
    $("btnCloseModal").addEventListener("click", closeModal);
    $("modalBackdrop").addEventListener("click", (e) => {
      if (e.target === $("modalBackdrop")) closeModal();
    });

    // Global Keyboard Shortcuts
    document.addEventListener("keydown", (e) => {
      const mod = e.ctrlKey || e.metaKey;

      if (e.key === "Escape") {
        if (STATE.tp.open) {
          closeTeleprompter();
          return;
        }
        if (!$("modalBackdrop").classList.contains("hidden")) {
          closeModal();
          return;
        }
      }

      if (STATE.tp.open) {
        if (e.code === "Space") {
          e.preventDefault();
          toggleTpPlayback();
          return;
        }
        if (e.key === "r" || e.key === "R") {
          e.preventDefault();
          resetTeleprompter();
          return;
        }
        return;
      }

      if (mod && (e.key === "b" || e.key === "B")) {
        e.preventDefault();
        toggleSidebar();
        return;
      }

      if (mod && (e.key === "s" || e.key === "S")) {
        e.preventDefault();
        persistProjectsNow();
        const proj = getActiveProject();
        if (proj && (proj.voiceover || "").trim()) {
          runAudit(false, { preserveStoryboard: Boolean(proj.storyboardDirty) });
        }
        showToast("已保存本地草稿并刷新质检");
        return;
      }

      if (mod && e.key === "Enter") {
        e.preventDefault();
        if (STATE.currentStep === 1) {
          generateAndGoStep2();
        } else if (STATE.currentStep === 2) {
          goStep(3);
        } else if (STATE.currentStep === 3) {
          exportDeliverable("xlsx");
        }
      }
    });
  }

  /* ------------------------------------------------------------------------
     Bootstrap
     ------------------------------------------------------------------------ */
  async function initApp() {
    applyTheme(localStorage.getItem(THEME_KEY) || "dark");
    applySidebarCollapsed(localStorage.getItem(SIDEBAR_KEY) === "1");
    bindEvents();

    try {
      const res = await fetch("/api/meta");
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      STATE.meta = await res.json();
    } catch (err) {
      showToast(`无法连接 Studio 后端：${err.message}`);
      return;
    }

    // Update engine status indicators
    const pill = $("llmStatusPill");
    if (STATE.meta.llm_configured) {
      pill.classList.remove("offline");
      $("llmStatusText").textContent = STATE.meta.llm_model || "在线模型";
    } else {
      pill.classList.add("offline");
      $("llmStatusText").textContent = "本地演示引擎";
    }
    $("sidebarKbLabel").textContent = `知识库 (${STATE.meta.kb_chunks ?? 0}) & MCP`;

    renderPresetSidebar();
    renderDomains();
    renderTopicRadar();

    const restored = loadStorage();
    if (!restored) {
      // Seed initial showcase draft from review_commercial preset so first launch feels immediately alive
      const preset = STATE.meta.demo_presets?.review_commercial;
      if (preset) {
        const parsed = parseRawScript(preset.demo_script);
        const initial = createEmptyProject({
          title: preset.product_name,
          presetId: "review_commercial",
          archetypeId: "review_commercial",
          domainId: preset.domain,
          category: preset.category,
          persona: preset.persona,
          productName: preset.product_name,
          keyPoints: preset.key_points,
          price: preset.price,
          durationMinutes: preset.duration_minutes || 1.0,
          cover: parsed.cover,
          summary: parsed.summary,
          voiceover: parsed.voiceover,
          huaziChips: parsed.huaziChips,
        });
        STATE.projects = [initial];
        STATE.activeProjectId = initial.id;
      } else {
        const blank = createEmptyProject();
        STATE.projects = [blank];
        STATE.activeProjectId = blank.id;
      }
      persistProjectsNow();
    }

    const active = getActiveProject();
    hydrateUiFromProject(active);
    goStep(1);
    if (active) {
      fetchRagChunksForProject(active);
    }
  }

  initApp();
})();
