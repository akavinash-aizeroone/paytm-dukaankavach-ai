const state = {
  scenarios: [],
  currentScenario: null,
  activeQuote: null,
  activePolicy: null,
  shopFile: null,
  claimFile: null,
  lastSoundboxText: "",
  lastRomanizedText: "",
  hasAiSoundboxOutput: false,
  mediaRecorder: null,
  audioChunks: [],
};

const LANG_LABELS = {
  kn: "Kannada",
  hi: "Hindi",
  ta: "Tamil",
  te: "Telugu",
  mr: "Marathi",
  en: "English",
};

const SPEECH_LOCALES = {
  kn: "kn-IN",
  hi: "hi-IN",
  ta: "ta-IN",
  te: "te-IN",
  mr: "mr-IN",
  en: "en-IN",
};

const DEFAULT_SOUNDBOX_TEXTS = {
  kn: "ಪೇಟಿಎಂ ದುಕಾನ್‌ಕವಚ್ ಸಿದ್ಧವಾಗಿದೆ. ನಿಮ್ಮ ಅಂಗಡಿ ಮತ್ತು ಸ್ಟಾಕ್ ಸುರಕ್ಷತೆಗಾಗಿ ಎಡಭಾಗದಲ್ಲಿ AI ಟ್ರಿಗರ್ ಅಥವಾ ಕೋಟ್ ಪರಿಶೀಲಿಸಿ.",
  hi: "पेटीएम दुकानकवच तैयार है। अपनी दुकान और स्टॉक की सुरक्षा के लिए बाईं ओर AI ट्रिगर या कोट चलाएं।",
  ta: "பேடிஎம் துகான்கவச் தயாராக உள்ளது. உங்கள் கடை மற்றும் சரக்குப் பாதுகாப்பிற்கு இடதுபுறத்தில் AI மேற்கோளை இயக்கவும்.",
  te: "పేటీఎం దుకాన్‌కవచ్ సిద్ధంగా ఉంది. మీ దుకాణం మరియు స్టాక్ రక్షణ కోసం ఎడమవైపు AI కోట్‌ను ప్రయత్నించండి.",
  mr: "पेटीएम दुकानकवच तयार आहे. तुमच्या दुकानाच्या आणि मालाच्या संरक्षणासाठी डावीकडे AI कोट तपासा.",
  en: "Paytm DukaanKavach is ready. Trigger an AI Moment, Quote, or Claim on the left to hear protection details.",
};

const inr = (n) => "₹" + Number(n || 0).toLocaleString("en-IN");

function qs(id) {
  return document.getElementById(id);
}

async function init() {
  bindTopLevelEvents();
  await Promise.all([checkHealth(), loadScenarios()]);
}

async function checkHealth() {
  const dot = qs("aiStatusDot");
  try {
    const res = await fetch("/api/health");
    const data = await res.json();
    const ps = data.provider_status || {};
    const active = ps.active_providers || [];
    if (active.length >= 2) {
      dot.textContent = `${active.length} AI Live`;
    } else if (active[0] === "gemini") {
      dot.textContent = "Gemini Live";
    } else if (active[0] === "mistral") {
      dot.textContent = "Mistral Live";
    } else {
      dot.textContent = data.ai_ready ? "AI Live" : "Key Missing";
    }
  } catch {
    dot.textContent = "Offline";
  }
}

async function loadScenarios() {
  const res = await fetch("/api/scenarios");
  const data = await res.json();
  state.scenarios = data.scenarios || [];
  const select = qs("merchantSelect");
  select.innerHTML = state.scenarios
    .map((s) => `<option value="${s.id}">${s.merchant_name} (${s.city})</option>`)
    .join("");
  if (state.scenarios.length > 0) {
    applyScenario(state.scenarios[0].id);
  }
}

function applyScenario(scenarioId) {
  const s = state.scenarios.find((x) => x.id === scenarioId) || state.scenarios[0];
  state.currentScenario = s;
  state.shopFile = null;
  state.claimFile = null;
  state.activeQuote = null;

  qs("mName").textContent = s.merchant_name;
  qs("mMeta").textContent = `${s.city} · ${s.soundbox_id}`;
  qs("mDailyUpi").textContent = `${inr(s.daily_avg_upi_inr)}/day`;
  qs("mActiveDays").textContent = `${s.active_days_30d} / 30`;
  qs("languageSelect").value = s.language;
  qs("sbLangPill").textContent = `Language: ${LANG_LABELS[s.language] || s.language}`;
  state.hasAiSoundboxOutput = false;
  state.lastSoundboxText = DEFAULT_SOUNDBOX_TEXTS[s.language] || DEFAULT_SOUNDBOX_TEXTS.en;
  state.lastRomanizedText = "";
  qs("soundboxScript").textContent = state.lastSoundboxText;

  qs("shopPreviewImg").src = s.sample_image;
  qs("shopPhotoTag").textContent = "Sample Shop Preset";
  qs("claimPreviewImg").src = s.sample_claim_image;
  qs("claimPhotoTag").textContent = "Sample Damage Preset";
  qs("claimNote").value = s.sample_claim_note;
  qs("merchantNote").value = "";

  qs("quoteCard").classList.add("hidden");
  qs("underwriteError").classList.add("hidden");
  qs("momentResultCard").classList.add("hidden");
  qs("claimResultCard").classList.add("hidden");
  qs("claimError").classList.add("hidden");

  renderEvents(s);
}

function renderEvents(scenario) {
  const container = qs("eventsList");
  container.innerHTML = scenario.recent_events
    .map(
      (ev, idx) => `
      <div class="event-item">
        <div class="event-top">
          <span class="event-badge">${ev.badge}</span>
          <span class="mono" style="font-size:11px;color:var(--muted)">${ev.type}</span>
        </div>
        <h4>${ev.title}</h4>
        <p>${ev.detail}</p>
        <button type="button" class="btn-primary btn-sm trigger-moment-btn" data-idx="${idx}">
          Evaluate Moment with AI
        </button>
      </div>
    `
    )
    .join("");

  container.querySelectorAll(".trigger-moment-btn").forEach((btn) => {
    btn.addEventListener("click", () => runMomentTrigger(Number(btn.dataset.idx), btn));
  });
}

function showInlineError(elementId, message) {
  const box = qs(elementId);
  if (!box) return;
  box.textContent = message;
  box.classList.remove("hidden");
}

async function runMomentTrigger(eventIdx, btn) {
  const s = state.currentScenario;
  const ev = s.recent_events[eventIdx];
  const lang = qs("languageSelect").value;
  const origText = btn.textContent;
  qs("momentError").classList.add("hidden");
  btn.disabled = true;
  btn.textContent = "Evaluating Trigger…";

  try {
    const res = await fetch("/api/moment-trigger", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        merchant_id: s.id,
        event_title: ev.title,
        event_detail: ev.detail,
        daily_avg_upi_inr: s.daily_avg_upi_inr,
        restock_amount_inr: ev.restock_amount_inr || 0,
        imd_alert: ev.imd_alert,
        language: lang,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Trigger failed");

    const t = data.trigger;
    const card = qs("momentResultCard");
    card.classList.remove("hidden");
    card.innerHTML = `
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:6px;">
        <span class="event-badge" style="background:var(--paytm-cyan-soft);color:var(--paytm-navy)">
          ${t.should_trigger ? "AI Nudge Fired" : "Suppressed (No Fatigue)"} · ${String(t.urgency || "").toUpperCase()}
        </span>
        <span class="mono" style="font-size:11px;color:var(--muted)">+${inr(t.sachet_addon_inr_per_day)}/day</span>
      </div>
      <h4>${t.recommended_action_title}</h4>
      <p style="margin:0 0 8px;font-size:12.5px;color:var(--text-soft)">${t.recommended_action_subtitle}</p>
      <p style="margin:0 0 10px;font-size:12px;"><strong>Why AI triggered:</strong> ${t.trigger_reason}</p>
      <button type="button" class="btn-cyan btn-sm btn-full" id="jumpToCoverBtn">
        Protect Now in 2 Taps (Open AI Underwriting)
      </button>
    `;
    qs("jumpToCoverBtn").addEventListener("click", () => switchPhoneTab("underwrite"));

    updateSoundbox(t.soundbox_nudge_script, lang);
    renderMomentTelemetry(t, ev, data.inference_meta, data.routing_meta);
  } catch (err) {
    showInlineError("momentError", err.message);
  } finally {
    btn.disabled = false;
    btn.textContent = origText;
  }
}

async function runUnderwriting() {
  const s = state.currentScenario;
  const lang = qs("languageSelect").value;
  const consent = qs("dpdpConsent").checked;
  const errBox = qs("underwriteError");
  const btn = qs("runUnderwriteBtn");

  errBox.classList.add("hidden");
  btn.disabled = true;
  btn.textContent = "Inspecting Shop Photo…";

  const primaryEvent = s.recent_events[0] || {};
  const fd = new FormData();
  fd.append("dpdp_consent", consent ? "true" : "false");
  fd.append("merchant_id", s.id);
  fd.append("language", lang);
  fd.append("daily_avg_upi_inr", String(s.daily_avg_upi_inr));
  fd.append("restock_surge_inr", String(primaryEvent.restock_amount_inr || 0));
  fd.append("imd_alert", primaryEvent.imd_alert || "");
  fd.append("merchant_note", qs("merchantNote").value.trim());

  if (state.shopFile) {
    fd.append("image", state.shopFile);
  } else {
    fd.append("sample_image_path", s.sample_image);
  }

  try {
    const res = await fetch("/api/underwrite", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Underwriting failed");

    state.activeQuote = data;
    renderQuoteCard(data);
    renderUnderwriteTelemetry(data);
    updateSoundbox(data.ai_assessment.soundbox_vernacular_pitch, lang);
  } catch (err) {
    errBox.textContent = err.message;
    errBox.classList.remove("hidden");
  } finally {
    btn.disabled = false;
    btn.textContent = "Analyze Shop & Generate Quote";
  }
}

function renderQuoteCard(data) {
  const q = data.regulated_quote;
  const a = data.ai_assessment;
  const bd = q.sum_insured_breakdown_inr;
  const card = qs("quoteCard");
  card.classList.remove("hidden");
  card.innerHTML = `
    <span class="event-badge" style="background:var(--success-soft);color:var(--success)">
      ${a.shop_category} · Risk ${a.risk_score_0_to_100}/100
    </span>
    <h4 style="margin-top:6px;">${q.product_name}</h4>
    <p style="margin:0;font-size:11.5px;color:var(--muted)">Underwritten by ${q.insurer_partner} via ${q.broker_entity}</p>

    <div class="sachet-pill">
      <div>
        <span style="display:block;font-size:11px;opacity:0.8">Active Trading Days Only</span>
        <strong>${inr(q.daily_micro_deduction_inr)} / day</strong>
      </div>
      <span class="mono" style="font-size:11.5px;">${q.pct_of_daily_upi_turnover}% of UPI</span>
    </div>

    <div class="quote-rows">
      <div class="quote-row"><span>Stock &amp; Shop Cover</span><strong>${inr(bd.stock_and_shop)}</strong></div>
      <div class="quote-row"><span>Soundbox &amp; POS Hardware</span><strong>${inr(bd.soundbox_and_pos_device)}</strong></div>
      <div class="quote-row"><span>Staff Personal Accident</span><strong>${inr(bd.staff_personal_accident)}</strong></div>
      <div class="quote-row total"><span>Total Sum Insured</span><span>${inr(bd.total)}</span></div>
    </div>

    <button type="button" id="bindPolicyBtn" class="btn-cyan btn-full btn-sm" style="padding:10px;">
      Activate Cover via Daily Settlement (1-Tap Bind)
    </button>
    <div id="bindResultBox" class="hidden" style="margin-top:10px;font-size:12px;color:var(--success);font-weight:700;"></div>
  `;

  qs("bindPolicyBtn").addEventListener("click", bindActivePolicy);
}

async function bindActivePolicy() {
  const s = state.currentScenario;
  const q = state.activeQuote.regulated_quote;
  const btn = qs("bindPolicyBtn");
  btn.disabled = true;
  btn.textContent = "Issuing Sandbox Policy…";

  try {
    const res = await fetch("/api/bind-policy", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        merchant_id: s.id,
        merchant_name: s.merchant_name,
        insurer_partner: q.insurer_partner,
        product_name: q.product_name,
        sum_insured_inr: q.sum_insured_breakdown_inr.total,
        daily_micro_deduction_inr: q.daily_micro_deduction_inr,
      }),
    });
    const policy = await res.json();
    if (!res.ok) throw new Error(policy.detail || "Bind failed");
    state.activePolicy = policy;

    const badge = qs("policyBadge");
    badge.textContent = `Protected · ${policy.policy_number}`;
    badge.className = "policy-badge protected";

    const box = qs("bindResultBox");
    box.classList.remove("hidden");
    box.textContent = `Policy ${policy.policy_number} ACTIVE! Daily deduction: ${inr(policy.daily_micro_deduction_inr)}/active day.`;
    btn.textContent = "Policy Active";
  } catch (err) {
    showInlineError("underwriteError", err.message);
    btn.disabled = false;
    btn.textContent = "Activate Cover via Daily Settlement (1-Tap Bind)";
  }
}

async function runClaimAssessment() {
  const s = state.currentScenario;
  const lang = qs("languageSelect").value;
  const errBox = qs("claimError");
  const btn = qs("runClaimBtn");
  const note = qs("claimNote").value.trim();

  if (!note) {
    errBox.textContent = "Please speak or type what happened to your shop/stock.";
    errBox.classList.remove("hidden");
    return;
  }

  errBox.classList.add("hidden");
  btn.disabled = true;
  btn.textContent = "Verifying Damage & Weather…";

  const primaryEvent = s.recent_events[0] || {};
  const fd = new FormData();
  fd.append("merchant_id", s.id);
  fd.append("language", lang);
  fd.append("claim_note", note);
  fd.append("policy_sum_insured_inr", String(state.activePolicy?.sum_insured_inr || 450000));
  fd.append("imd_alert", primaryEvent.imd_alert || "Heavy Rainfall Alert (65mm/12h)");
  if (state.claimFile) {
    fd.append("image", state.claimFile);
  } else {
    fd.append("sample_image_path", s.sample_claim_image);
  }

  try {
    const res = await fetch("/api/claim-assess", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Claim check failed");

    renderClaimResultCard(data);
    renderClaimTelemetry(data);
    updateSoundbox(data.claim_assessment.merchant_voice_confirmation, lang);
  } catch (err) {
    errBox.textContent = err.message;
    errBox.classList.remove("hidden");
  } finally {
    btn.disabled = false;
    btn.textContent = "Verify Damage & Run Triage";
  }
}

function renderClaimResultCard(data) {
  const c = data.claim_assessment;
  const card = qs("claimResultCard");
  card.classList.remove("hidden");
  card.innerHTML = `
    <span class="event-badge" style="background:var(--success-soft);color:var(--success)">
      ${c.triage_decision} · ${data.policy_number}
    </span>
    <h4 style="margin-top:6px;">${c.damage_type}</h4>
    <div class="quote-rows">
      <div class="quote-row"><span>Estimated Loss</span><strong>${inr(c.estimated_loss_inr)}</strong></div>
      <div class="quote-row total"><span>Fast-Track Eligible Payout</span><span>${inr(c.recommended_fast_track_payout_inr)}</span></div>
    </div>
    <p style="margin:8px 0 0;font-size:12px;color:var(--text-soft)">${c.tpa_summary}</p>
  `;
}

function renderMomentTelemetry(trigger, event, meta, routing) {
  qs("telemetryTitle").textContent = "Moment-of-Need AI Decision";
  const tierLabel = routing ? `${routing.tier_used} · ${routing.llm_called ? "LLM" : "$0 LLM"}` : `${meta.provider} · ${meta.model}`;
  qs("modelPill").textContent = tierLabel;
  qs("telemetryEmpty").classList.add("hidden");
  const container = qs("telemetryContent");
  container.classList.remove("hidden");
  container.innerHTML = `
    <div class="telemetry-metrics">
      <div class="metric-tile">
        <span>Trigger Decision</span>
        <strong>${trigger.should_trigger ? "FIRE NUDGE" : "SUPPRESS"}</strong>
      </div>
      <div class="metric-tile">
        <span>Incremental Cover</span>
        <strong>${inr(trigger.incremental_cover_inr)}</strong>
      </div>
      <div class="metric-tile">
        <span>Sachet Add-On</span>
        <strong>${inr(trigger.sachet_addon_inr_per_day)} / day</strong>
      </div>
    </div>
    <div class="sub-section" style="padding-top:10px;border-top:1px solid var(--border);">
      <h4>Event Signal Evaluated</h4>
      <p style="margin:0;font-size:13px;color:var(--text-soft)"><strong>${event.title}:</strong> ${trigger.trigger_reason}</p>
      ${routing ? `<p style="margin:6px 0 0;font-size:12px;color:var(--muted)">Routing: ${routing.tier_used} · ${routing.reason}</p>` : ""}
    </div>
  `;
}

function renderUnderwriteTelemetry(data) {
  const a = data.ai_assessment;
  const meta = data.inference_meta;
  qs("telemetryTitle").textContent = "AI Vision Risk, Asset & Hazard Breakdown";
  qs("modelPill").textContent = `${meta.provider} · ${meta.model}`;
  qs("telemetryEmpty").classList.add("hidden");

  const container = qs("telemetryContent");
  container.classList.remove("hidden");
  container.innerHTML = `
    <div class="telemetry-metrics">
      <div class="metric-tile">
        <span>AI Stock Valuation</span>
        <strong>${inr(a.estimated_stock_value_inr)}</strong>
      </div>
      <div class="metric-tile">
        <span>Confidence Band</span>
        <strong>${a.stock_confidence_band}</strong>
      </div>
      <div class="metric-tile">
        <span>Composite Risk Score</span>
        <strong>${a.risk_score_0_to_100} / 100</strong>
      </div>
    </div>

    <div class="detail-split">
      <div class="sub-section">
        <h4>Vision-Detected Shop Assets</h4>
        <div class="tag-list">
          ${(a.visible_assets || []).map((x) => `<span class="asset-tag">${x}</span>`).join("")}
        </div>
        <h4 style="margin-top:12px;">Recommended Riders</h4>
        <div class="tag-list">
          ${(a.recommended_riders || []).map((r) => `<span class="asset-tag" style="border-color:var(--paytm-cyan)">${r}</span>`).join("")}
        </div>
      </div>

      <div class="sub-section">
        <h4>Detected Hazards &amp; Loss-Prevention Tips</h4>
        ${(a.detected_hazards || [])
          .map(
            (h) => `
          <div class="hazard-row">
            <div><span class="sev-pill sev-${h.severity}">${h.severity}</span><strong>${h.hazard}</strong></div>
            <div style="color:var(--text-soft);margin-top:2px;">Tip: ${h.mitigation_tip}</div>
          </div>
        `
          )
          .join("")}
      </div>
    </div>

    <div class="proof-banner">
      <strong>"Remove AI" Test Proof:</strong> ${a.remove_ai_test_proof}
      ${data.clarifying_question?.triggered ? `<br/><strong>Clarifying Question (hidden risk):</strong> ${data.clarifying_question.question}` : ""}
      ${data.claim_first_readiness ? `<br/><strong>Claim-First Readiness:</strong> ${data.claim_first_readiness.claim_readiness_score_0_to_100}/100 · SI/Stock ${data.claim_first_readiness.average_clause_protection.si_to_stock_ratio}x (${data.claim_first_readiness.average_clause_protection.status}) · Baseline SHA-256 vaulted` : ""}
      ${data.integrity_audit ? `<br/><span class="mono" style="font-size:11px;">Decision SHA-256: ${data.integrity_audit.decision_hash.slice(0, 20)}…</span>` : ""}
    </div>
    ${
      data.claim_first_readiness?.plain_language_exclusions_top3
        ? `<div class="sub-section" style="margin-top:10px;">
            <h4>Top 3 Plain-Language Exclusions (Disclosed BEFORE Bind)</h4>
            <ul class="clean-list" style="margin-top:4px;">
              ${data.claim_first_readiness.plain_language_exclusions_top3.map((e) => `<li>${e}</li>`).join("")}
            </ul>
          </div>`
        : ""
    }
  `;

  qs("dpdpAuditValue").textContent = `Consent verified · Scrubbed: ${(data.dpdp_audit.pii_masked_before_inference || []).join(", ")}`;
}

function renderClaimTelemetry(data) {
  const c = data.claim_assessment;
  const meta = data.inference_meta;
  qs("telemetryTitle").textContent = "AI Instant Claims Triage & Fraud Audit";
  qs("modelPill").textContent = `${meta.provider} · ${meta.model}`;
  qs("telemetryEmpty").classList.add("hidden");

  const container = qs("telemetryContent");
  container.classList.remove("hidden");
  container.innerHTML = `
    <div class="telemetry-metrics">
      <div class="metric-tile">
        <span>Triage Status</span>
        <strong>${c.triage_decision}</strong>
      </div>
      <div class="metric-tile">
        <span>Estimated Damage</span>
        <strong>${inr(c.estimated_loss_inr)}</strong>
      </div>
      <div class="metric-tile">
        <span>Fast-Track Payout</span>
        <strong>${inr(c.recommended_fast_track_payout_inr)}</strong>
      </div>
    </div>

    <div class="detail-split">
      <div class="sub-section">
        <h4>Visual Damage Findings</h4>
        <ul class="clean-list" style="margin-top:0;">
          ${(c.visual_findings || []).map((f) => `<li>${f}</li>`).join("")}
        </ul>
      </div>
      <div class="sub-section">
        <h4>Fraud &amp; Consistency Checks</h4>
        ${(c.fraud_and_consistency_checks || [])
          .map(
            (chk) => `
          <div class="hazard-row">
            <div><span class="sev-pill ${chk.status === "PASS" ? "sev-low" : "sev-medium"}">${chk.status}</span><strong>${chk.check}</strong></div>
            <div style="color:var(--text-soft);margin-top:2px;">${chk.note}</div>
          </div>
        `
          )
          .join("")}
      </div>
    </div>

    <div class="proof-banner">
      <strong>TPA Packet Summary:</strong> ${c.tpa_summary}
      ${data.guardrail_audit?.corroboration ? `<br/><strong>Corroboration Score:</strong> ${data.guardrail_audit.corroboration.corroboration_score_0_to_100}/100 · Window: ${data.guardrail_audit.corroboration.temporal_context.window} · AI access: ${data.guardrail_audit.corroboration.ai_write_access}` : ""}
      ${data.claim_preflight ? `<br/><strong>Pre-Flight Claimability:</strong> ${data.claim_preflight.claimability_score_0_to_100}/100 (${data.claim_preflight.preflight_status})` : ""}
      ${data.integrity_audit ? `<br/><span class="mono" style="font-size:11px;">Decision SHA-256: ${data.integrity_audit.decision_hash.slice(0, 20)}…</span>` : ""}
    </div>
  `;

  qs("dpdpAuditValue").textContent = `Claim PII scrubbed: ${(data.dpdp_audit.pii_masked_before_inference || []).join(", ")}`;
}

function updateSoundbox(text, lang, isAi = true, romanized = "") {
  resetSoundboxAudio();
  state.lastSoundboxText = text;
  state.lastRomanizedText = romanized || "";
  state.hasAiSoundboxOutput = isAi;
  qs("soundboxScript").textContent = text;
  qs("sbLangPill").textContent = `Language: ${LANG_LABELS[lang] || lang}`;
  qs("sbAudioStatus").textContent = "Ready to play";
}

async function handleLanguageChange(newLang) {
  qs("sbLangPill").textContent = `Language: ${LANG_LABELS[newLang] || newLang}`;
  if (!state.hasAiSoundboxOutput || !state.lastSoundboxText) {
    const starter = DEFAULT_SOUNDBOX_TEXTS[newLang] || DEFAULT_SOUNDBOX_TEXTS.en;
    updateSoundbox(starter, newLang, false, "");
    return;
  }

  const status = qs("sbAudioStatus");
  status.textContent = `Translating script to ${LANG_LABELS[newLang] || newLang}…`;
  try {
    const res = await fetch("/api/translate-soundbox", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        text: state.lastSoundboxText,
        target_language: newLang,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Translation failed");
    const tr = data.translation || {};
    updateSoundbox(
      tr.translated_script || state.lastSoundboxText,
      newLang,
      true,
      tr.romanized_pronunciation || ""
    );
    status.textContent = `Translated to ${LANG_LABELS[newLang] || newLang}`;
  } catch (err) {
    status.textContent = "Translation unavailable";
  }
}

function setPlayBtnState(mode) {
  const btn = qs("playSoundboxBtn");
  if (!btn) return;
  if (mode === "loading") {
    btn.textContent = "Loading…";
    btn.setAttribute("aria-pressed", "true");
  } else if (mode === "playing") {
    btn.textContent = "Pause";
    btn.setAttribute("aria-pressed", "true");
  } else if (mode === "paused") {
    btn.textContent = "Resume";
    btn.setAttribute("aria-pressed", "false");
  } else {
    btn.textContent = "Play Voice";
    btn.setAttribute("aria-pressed", "false");
  }
}

function resetSoundboxAudio() {
  state.sbRequestId = (state.sbRequestId || 0) + 1;
  if (state.sbAudio) {
    try {
      state.sbAudio.pause();
      state.sbAudio.onended = null;
      state.sbAudio.onerror = null;
    } catch {
      // ignore
    }
    state.sbAudio = null;
  }
  if (state.sbAudioUrl) {
    URL.revokeObjectURL(state.sbAudioUrl);
    state.sbAudioUrl = null;
  }
  state.sbAudioKey = null;
  state.sbAudioLabel = "";
  state.sbSpeechActive = false;
  if ("speechSynthesis" in window) {
    try {
      window.speechSynthesis.cancel();
    } catch {
      // ignore
    }
  }
  const device = qs("soundboxDevice");
  if (device) device.classList.remove("speaking");
  setPlayBtnState("idle");
}

async function playSoundbox() {
  const text = state.lastSoundboxText || qs("soundboxScript").textContent;
  const lang = qs("languageSelect").value;
  const device = qs("soundboxDevice");
  const status = qs("sbAudioStatus");
  if (!text) return;

  const key = `${lang}::${text}`;

  // Handle browser speechSynthesis fallback toggle
  if (state.sbSpeechActive && "speechSynthesis" in window) {
    if (window.speechSynthesis.speaking && !window.speechSynthesis.paused) {
      window.speechSynthesis.pause();
      device.classList.remove("speaking");
      status.textContent = "Paused";
      setPlayBtnState("paused");
      return;
    }
    if (window.speechSynthesis.paused) {
      window.speechSynthesis.resume();
      device.classList.add("speaking");
      status.textContent = "Speaking via Browser";
      setPlayBtnState("playing");
      return;
    }
  }

  // Handle HTML Audio play / pause / resume toggle
  if (state.sbAudio && state.sbAudioKey === key) {
    if (!state.sbAudio.paused && !state.sbAudio.ended) {
      state.sbAudio.pause();
      device.classList.remove("speaking");
      status.textContent = `Paused · ${state.sbAudioLabel || "Local Neural TTS"}`;
      setPlayBtnState("paused");
      return;
    }
    try {
      if (state.sbAudio.ended) state.sbAudio.currentTime = 0;
      await state.sbAudio.play();
      device.classList.add("speaking");
      status.textContent = `Speaking via ${state.sbAudioLabel || "Local Neural TTS"}`;
      setPlayBtnState("playing");
      return;
    } catch {
      resetSoundboxAudio();
    }
  }

  // Cancel any in-flight load if clicked while loading
  if (qs("playSoundboxBtn")?.textContent === "Loading…") {
    resetSoundboxAudio();
    status.textContent = "Cancelled";
    return;
  }

  resetSoundboxAudio();
  const reqId = state.sbRequestId;
  device.classList.add("speaking");
  status.textContent = "Generating local neural voice...";
  setPlayBtnState("loading");

  try {
    const res = await fetch("/api/soundbox-tts", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text, language: lang }),
    });
    if (reqId !== state.sbRequestId) return;
    if (!res.ok) throw new Error("TTS failed");
    const provider = res.headers.get("X-TTS-Provider") || "Local Neural TTS";
    const model = res.headers.get("X-TTS-Model") || "";
    const label = `${provider}${model ? ` · ${model}` : ""}`;
    const blob = await res.blob();
    if (reqId !== state.sbRequestId) return;
    const audioUrl = URL.createObjectURL(blob);
    const audio = new Audio(audioUrl);
    state.sbAudio = audio;
    state.sbAudioUrl = audioUrl;
    state.sbAudioKey = key;
    state.sbAudioLabel = label;
    audio.onended = () => {
      if (reqId !== state.sbRequestId) return;
      device.classList.remove("speaking");
      status.textContent = `Played via ${label}`;
      setPlayBtnState("idle");
    };
    audio.onerror = () => {
      if (reqId !== state.sbRequestId) return;
      resetSoundboxAudio();
      playBrowserSpeechFallback(text, lang, device, status);
    };
    status.textContent = `Speaking via ${label}`;
    setPlayBtnState("playing");
    await audio.play();
    return;
  } catch {
    if (reqId !== state.sbRequestId) return;
    resetSoundboxAudio();
    playBrowserSpeechFallback(text, lang, device, status);
  }
}

function playBrowserSpeechFallback(text, lang, device, status) {
  if ("speechSynthesis" in window) {
    try {
      window.speechSynthesis.cancel();
      const voices = window.speechSynthesis.getVoices();
      const exactVoice = voices.find((v) => v.lang.toLowerCase().startsWith(lang.toLowerCase()));
      const utter = new SpeechSynthesisUtterance(
        exactVoice || lang === "en" ? text : state.lastRomanizedText || text
      );
      if (exactVoice) utter.voice = exactVoice;
      utter.lang = exactVoice ? exactVoice.lang : SPEECH_LOCALES[lang] || "en-IN";
      utter.rate = 0.96;
      state.sbSpeechActive = true;
      setPlayBtnState("playing");
      device.classList.add("speaking");
      utter.onend = () => {
        state.sbSpeechActive = false;
        device.classList.remove("speaking");
        setPlayBtnState("idle");
        status.textContent = exactVoice
          ? `Played via Browser (${exactVoice.lang})`
          : `Played via Browser (${LANG_LABELS[lang] || lang})`;
      };
      utter.onerror = () => {
        state.sbSpeechActive = false;
        device.classList.remove("speaking");
        setPlayBtnState("idle");
        status.textContent = "Audio playback unavailable";
      };
      window.speechSynthesis.speak(utter);
      return;
    } catch {
      // fall through
    }
  }
  state.sbSpeechActive = false;
  device.classList.remove("speaking");
  setPlayBtnState("idle");
  status.textContent = "Audio playback unavailable";
}

async function toggleRecording(targetTextareaId, btn) {
  if (state.mediaRecorder && state.mediaRecorder.state === "recording") {
    state.mediaRecorder.stop();
    btn.classList.remove("recording");
    btn.innerHTML = '<span class="mic-dot"></span> Speak';
    return;
  }

  if (!navigator.mediaDevices?.getUserMedia) {
    showInlineError(
      targetTextareaId === "claimNote" ? "claimError" : "underwriteError",
      "Microphone capture is not supported in this browser."
    );
    return;
  }

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: true });
    state.audioChunks = [];
    const recorder = new MediaRecorder(stream);
    state.mediaRecorder = recorder;

    recorder.ondataavailable = (e) => {
      if (e.data.size > 0) state.audioChunks.push(e.data);
    };

    recorder.onstop = async () => {
      stream.getTracks().forEach((t) => t.stop());
      const blob = new Blob(state.audioChunks, { type: "audio/webm" });
      const fd = new FormData();
      fd.append("audio", blob, "voice.webm");
      const box = qs(targetTextareaId);
      const prev = box.value;
      box.value = "Transcribing voice note…";
      try {
        const res = await fetch("/api/transcribe", { method: "POST", body: fd });
        const data = await res.json();
        if (!res.ok) throw new Error(data.detail || "Transcribe failed");
        box.value = data.transcript || prev;
      } catch (err) {
        box.value = prev;
        showInlineError(
          targetTextareaId === "claimNote" ? "claimError" : "underwriteError",
          err.message
        );
      }
    };

    recorder.start();
    btn.classList.add("recording");
    btn.innerHTML = '<span class="mic-dot"></span> Stop';
  } catch (err) {
    showInlineError(
      targetTextareaId === "claimNote" ? "claimError" : "underwriteError",
      "Microphone permission needed: " + err.message
    );
  }
}

function switchPhoneTab(tabKey) {
  document.querySelectorAll(".phone-tab").forEach((b) => b.classList.toggle("active", b.dataset.ptab === tabKey));
  document.querySelectorAll(".phone-panel").forEach((p) => p.classList.toggle("active", p.id === `ptab-${tabKey}`));
}

async function runClaimPreflight() {
  const s = state.currentScenario;
  const errBox = qs("claimError");
  const btn = qs("runPreflightBtn");
  const note = qs("claimNote").value.trim();
  errBox.classList.add("hidden");
  btn.disabled = true;
  btn.textContent = "Checking 7 Rejection Gates…";

  const primaryEvent = s.recent_events[0] || {};
  const fd = new FormData();
  fd.append("merchant_id", s.id);
  fd.append("claim_note", note);
  fd.append("policy_sum_insured_inr", String(state.activePolicy?.sum_insured_inr || 450000));
  fd.append("imd_alert", primaryEvent.imd_alert || "Heavy Rainfall Alert (65mm/12h)");
  if (state.claimFile) {
    fd.append("image", state.claimFile);
  } else {
    fd.append("sample_image_path", s.sample_claim_image);
  }

  try {
    const res = await fetch("/api/claim-preflight", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Pre-flight failed");
    const box = qs("claimResultCard");
    box.classList.remove("hidden");
    const ready = data.preflight_status === "READY_FOR_ZERO_REJECTION_SUBMISSION";
    box.innerHTML = `
      <span class="event-badge" style="background:${ready ? "var(--success-soft)" : "var(--warn-soft)"};color:${ready ? "var(--success)" : "var(--warn)"}">
        ${data.preflight_status} · ${data.claimability_score_0_to_100}/100
      </span>
      <p style="margin:6px 0 4px;font-size:12.5px;color:var(--text-soft)">${data.estimated_valid_claim_approval_outlook}</p>
      ${
        (data.rejection_risk_blockers || []).length
          ? data.rejection_risk_blockers.map((b) => `<div style="font-size:12px;margin-top:4px;color:var(--danger);"><strong>Fix:</strong> ${b.exact_fix_step}</div>`).join("")
          : `<div style="font-size:12px;margin-top:4px;color:var(--success);">All 7 preventable rejection checks clear ($0 LLM cost).</div>`
      }
      <div class="mono" style="font-size:11px;margin-top:6px;color:var(--muted);">Bundle SHA-256: ${data.tpa_ready_evidence_bundle_hash.slice(0, 20)}…</div>
    `;
  } catch (err) {
    errBox.textContent = err.message;
    errBox.classList.remove("hidden");
  } finally {
    btn.disabled = false;
    btn.textContent = "Pre-Flight Claimability Check ($0 · Before TPA)";
  }
}

async function runGuardProofPanel(mode) {
  const box = qs("guardProofBox");
  box.classList.remove("hidden");
  box.textContent = "Running live check…";
  try {
    if (mode === "redteam") {
      const data = await (await fetch("/api/eval-redteam")).json();
      box.innerHTML = `<strong>Red-Team Eval: ${data.passed}/${data.total} PASSED (${data.elapsed_ms}ms)</strong><br/>` +
        data.results.map((r) => `${r.passed ? "PASS" : "FAIL"} · <span class="mono">${r.test}</span>: ${r.evidence}`).join("<br/>");
    } else if (mode === "taxonomy") {
      const data = await (await fetch("/api/rejection-taxonomy")).json();
      box.innerHTML = `<strong>${data.north_star_metric}</strong><br/>` +
        data.taxonomy.map((t) => `<strong>${t.id}:</strong> ${t.cause} → ${t.eliminator}`).join("<br/>");
    } else {
      const data = await (await fetch("/api/counterfactual")).json();
      box.innerHTML = `<strong>${data.title}</strong><br/>Without AI: ${data.without_ai.form_fields} fields, ${data.without_ai.onboarding_time}, ${data.without_ai.claim_turnaround}.<br/>With AI Engine: ${data.with_ai_engine.form_fields} fields, ${data.with_ai_engine.onboarding_time}, ${data.with_ai_engine.claim_turnaround}.`;
    }
  } catch (err) {
    box.textContent = `Check failed: ${err.message}`;
  }
}

function bindTopLevelEvents() {
  qs("merchantSelect").addEventListener("change", (e) => applyScenario(e.target.value));
  qs("languageSelect").addEventListener("change", (e) => handleLanguageChange(e.target.value));

  document.querySelectorAll(".view-tab").forEach((btn) => {
    btn.addEventListener("click", () => {
      const target = btn.dataset.view;
      document.querySelectorAll(".view-tab").forEach((b) => {
        b.classList.toggle("active", b === btn);
        b.setAttribute("aria-selected", String(b === btn));
      });
      qs("view-demo").classList.toggle("hidden", target !== "demo");
      qs("view-casestudy").classList.toggle("hidden", target !== "casestudy");
    });
  });

  document.querySelectorAll(".phone-tab").forEach((btn) => {
    btn.addEventListener("click", () => switchPhoneTab(btn.dataset.ptab));
  });

  qs("shopImageInput").addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    state.shopFile = file;
    qs("shopPreviewImg").src = URL.createObjectURL(file);
    qs("shopPhotoTag").textContent = `Live Upload: ${file.name}`;
  });

  qs("resetSampleShopBtn").addEventListener("click", () => {
    state.shopFile = null;
    qs("shopPreviewImg").src = state.currentScenario.sample_image;
    qs("shopPhotoTag").textContent = "Sample Shop Preset";
  });

  qs("claimImageInput").addEventListener("change", (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    state.claimFile = file;
    qs("claimPreviewImg").src = URL.createObjectURL(file);
    qs("claimPhotoTag").textContent = `Live Upload: ${file.name}`;
  });

  qs("resetSampleClaimBtn").addEventListener("click", () => {
    state.claimFile = null;
    qs("claimPreviewImg").src = state.currentScenario.sample_claim_image;
    qs("claimPhotoTag").textContent = "Sample Damage Preset";
  });

  qs("runUnderwriteBtn").addEventListener("click", runUnderwriting);
  qs("runPreflightBtn").addEventListener("click", runClaimPreflight);
  qs("runClaimBtn").addEventListener("click", runClaimAssessment);
  qs("runRedteamBtn").addEventListener("click", () => runGuardProofPanel("redteam"));
  qs("showTaxonomyBtn").addEventListener("click", () => runGuardProofPanel("taxonomy"));
  qs("showCounterfactualBtn").addEventListener("click", () => runGuardProofPanel("counterfactual"));
  qs("playSoundboxBtn").addEventListener("click", playSoundbox);
  qs("recordUnderwriteBtn").addEventListener("click", (e) => toggleRecording("merchantNote", e.currentTarget));
  qs("recordClaimBtn").addEventListener("click", (e) => toggleRecording("claimNote", e.currentTarget));
}

init();
