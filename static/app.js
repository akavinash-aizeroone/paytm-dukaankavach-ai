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
  kn: "ಪೇಟಿಎಂ ಕೋಶ್‌ಗಾರ್ಡ್ ಸಿದ್ಧವಾಗಿದೆ. ನಿಮ್ಮ ಅಂಗಡಿ ಮತ್ತು ಸ್ಟಾಕ್ ಸುರಕ್ಷತೆಗಾಗಿ ಎಡಭಾಗದಲ್ಲಿ ಅಲರ್ಟ್ ಅಥವಾ ಕೋಟ್ ಪರಿಶೀಲಿಸಿ.",
  hi: "पेटीएम कोशगार्ड तैयार है। अपनी दुकान और स्टॉक की सुरक्षा के लिए बाईं ओर अलर्ट या कोट चलाएं।",
  ta: "பேடிஎம் கோஷ்கார்ட் தயாராக உள்ளது. உங்கள் கடை மற்றும் சரக்குப் பாதுகாப்பிற்கு இடதுபுறத்தில் கோட் பார்க்கவும்.",
  te: "పేటీఎం కోష్‌గార్డ్ సిద్ధంగా ఉంది. మీ దుకాణం మరియు స్టాక్ రక్షణ కోసం ఎడమవైపు కోట్‌ను ప్రయత్నించండి.",
  mr: "पेटीएम कोशगार्ड तयार आहे. तुमच्या दुकानाच्या आणि मालाच्या संरक्षणासाठी डावीकडे कोट तपासा.",
  en: "Paytm KoshGuard is ready. Check an alert, quote, or claim on the left to hear protection details.",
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

const HUMAN_LABELS = {
  SUPPLIER_RESTOCK_SURGE: "Large Supplier Payout",
  IMD_WEATHER_ALERT: "Local Weather Alert",
  COLD_CHAIN_OUTAGE: "Power Cut Risk",
  FESTIVAL_INVENTORY: "Peak Season Stock-Up",
  ROUTINE_PAYOUT: "Routine Payout",
  FAST_TRACK_AUTO_ELIGIBLE: "Eligible for Fast-Track",
  SURVEYOR_VIDEO_VERIFY: "Needs Video Survey",
  MANUAL_AUDIT_REQUIRED: "Manual Review Needed",
  BLOCKED_POLICY_GUARD: "Blocked by Safety Rule",
  DUPLICATE_IMAGE_REPLAY: "Duplicate Photo Detected",
  READY_FOR_ZERO_REJECTION_SUBMISSION: "Ready to Submit",
  FIX_BEFORE_SUBMIT: "Needs More Evidence",
  OVERNIGHT_MONSOON_PEAK: "Overnight Rain Window",
  GRID_OUTAGE_WINDOW: "Outage Window",
  FESTIVAL_PEAK_INVENTORY: "Peak Festival Window",
  READ_ONLY_SIGNALS_ONLY: "Read-Only",
};

function humanize(code) {
  if (!code) return "";
  if (HUMAN_LABELS[code]) return HUMAN_LABELS[code];
  return String(code)
    .toLowerCase()
    .replace(/_/g, " ")
    .replace(/\b\w/g, (m) => m.toUpperCase());
}

function stripMd(text) {
  return String(text || "")
    .replace(/\*\*/g, "")
    .replace(/\*/g, "")
    .replace(/\s+/g, " ")
    .trim();
}

function renderEvents(scenario) {
  const container = qs("eventsList");
  container.innerHTML = scenario.recent_events
    .map(
      (ev, idx) => `
      <div class="event-item">
        <div class="event-top">
          <span class="event-badge">${ev.badge}</span>
          <span style="font-size:11px;color:var(--muted)">${humanize(ev.type)}</span>
        </div>
        <h4>${stripMd(ev.title)}</h4>
        <p>${stripMd(ev.detail)}</p>
        <button type="button" class="btn-primary btn-sm trigger-moment-btn" data-idx="${idx}">
          Check This Alert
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
  btn.textContent = "Checking alert…";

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
          ${t.should_trigger ? "Prompt Recommended" : "Quiet · No Alert"}
        </span>
        <span class="tnum" style="font-size:11.5px;color:var(--muted)">+${inr(t.sachet_addon_inr_per_day)}/day</span>
      </div>
      <h4>${stripMd(t.recommended_action_title)}</h4>
      <p style="margin:0 0 8px;font-size:12.5px;color:var(--text-soft)">${stripMd(t.recommended_action_subtitle)}</p>
      <p style="margin:0 0 10px;font-size:12px;"><strong>Why:</strong> ${stripMd(t.trigger_reason)}</p>
      <button type="button" class="btn-cyan btn-sm btn-full" id="jumpToCoverBtn">
        Get a Quote from 1 Photo
      </button>
    `;
    qs("jumpToCoverBtn").addEventListener("click", () => switchPhoneTab("underwrite"));

    updateSoundbox(stripMd(t.soundbox_nudge_script), lang);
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
    updateSoundbox(stripMd(data.ai_assessment.soundbox_vernacular_pitch), lang);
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
  btn.textContent = "Activating cover…";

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
    box.textContent = `Active · ${policy.policy_number} (${inr(policy.daily_micro_deduction_inr)}/active day)`;
    btn.textContent = "Cover Active";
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
    updateSoundbox(stripMd(data.claim_assessment.merchant_voice_confirmation), lang);
  } catch (err) {
    errBox.textContent = err.message;
    errBox.classList.remove("hidden");
  } finally {
    btn.disabled = false;
    btn.textContent = "Check & Review Claim";
  }
}

function renderClaimResultCard(data) {
  const c = data.claim_assessment;
  const card = qs("claimResultCard");
  card.classList.remove("hidden");
  card.innerHTML = `
    <span class="event-badge" style="background:var(--success-soft);color:var(--success)">
      ${humanize(c.triage_decision)} · ${data.policy_number}
    </span>
    <h4 style="margin-top:6px;">${stripMd(c.damage_type)}</h4>
    <div class="quote-rows">
      <div class="quote-row"><span>Estimated Loss</span><strong>${inr(c.estimated_loss_inr)}</strong></div>
      <div class="quote-row total"><span>Fast-Track Eligible Payout</span><span>${inr(c.recommended_fast_track_payout_inr)}</span></div>
    </div>
    <p style="margin:8px 0 0;font-size:12px;color:var(--text-soft)">${stripMd(c.tpa_summary)}</p>
  `;
}

function renderMomentTelemetry(trigger, event, meta, routing) {
  qs("telemetryTitle").textContent = "Alert Decision Summary";
  const tierLabel = routing ? (routing.llm_called ? "Vision/Text AI" : "Rule Check · $0 AI") : `${meta.provider}`;
  qs("modelPill").textContent = tierLabel;
  qs("telemetryEmpty").classList.add("hidden");
  const container = qs("telemetryContent");
  container.classList.remove("hidden");
  container.innerHTML = `
    <div class="telemetry-metrics">
      <div class="metric-tile">
        <span>Decision</span>
        <strong>${trigger.should_trigger ? "Send Prompt" : "Stay Quiet"}</strong>
      </div>
      <div class="metric-tile">
        <span>Suggested Top-Up</span>
        <strong>${inr(trigger.incremental_cover_inr)}</strong>
      </div>
      <div class="metric-tile">
        <span>Daily Add-On</span>
        <strong>${inr(trigger.sachet_addon_inr_per_day)} / day</strong>
      </div>
    </div>
    <div class="sub-section" style="padding-top:10px;border-top:1px solid var(--border);">
      <h4>Why We Made This Call</h4>
      <p style="margin:0;font-size:13px;color:var(--text-soft)"><strong>${stripMd(event.title)}:</strong> ${stripMd(trigger.trigger_reason)}</p>
      ${routing ? `<p style="margin:6px 0 0;font-size:12px;color:var(--muted)">Handled by: ${routing.llm_called ? "AI review (ambiguous event)" : "Simple business rule (no AI call needed)"}</p>` : ""}
    </div>
  `;
}

function renderUnderwriteTelemetry(data) {
  const a = data.ai_assessment;
  const meta = data.inference_meta;
  qs("telemetryTitle").textContent = "Shop Photo Risk & Coverage Summary";
  qs("modelPill").textContent = `${meta.provider} · ${meta.model}`;
  qs("telemetryEmpty").classList.add("hidden");

  const container = qs("telemetryContent");
  container.classList.remove("hidden");
  container.innerHTML = `
    <div class="telemetry-metrics">
      <div class="metric-tile">
        <span>Estimated Stock Value</span>
        <strong>${inr(a.estimated_stock_value_inr)}</strong>
      </div>
      <div class="metric-tile">
        <span>Confidence</span>
        <strong>${a.stock_confidence_band}</strong>
      </div>
      <div class="metric-tile">
        <span>Risk Score</span>
        <strong>${a.risk_score_0_to_100} / 100</strong>
      </div>
    </div>

    <div class="detail-split">
      <div class="sub-section">
        <h4>Visible Stock &amp; Equipment</h4>
        <div class="tag-list">
          ${(a.visible_assets || []).map((x) => `<span class="asset-tag">${stripMd(x)}</span>`).join("")}
        </div>
        <h4 style="margin-top:12px;">Suggested Add-Ons</h4>
        <div class="tag-list">
          ${(a.recommended_riders || []).map((r) => `<span class="asset-tag" style="border-color:var(--paytm-cyan)">${stripMd(r)}</span>`).join("")}
        </div>
      </div>

      <div class="sub-section">
        <h4>Risks &amp; Practical Fixes</h4>
        ${(a.detected_hazards || [])
          .map(
            (h) => `
          <div class="hazard-row">
            <div><span class="sev-pill sev-${h.severity}">${h.severity}</span><strong>${stripMd(h.hazard)}</strong></div>
            <div style="color:var(--text-soft);margin-top:2px;">Fix: ${stripMd(h.mitigation_tip)}</div>
          </div>
        `
          )
          .join("")}
      </div>
    </div>

    <div class="proof-banner">
      <strong>Why AI helps here:</strong> ${stripMd(a.remove_ai_test_proof)}
      ${data.clarifying_question?.triggered ? `<br/><strong>Quick follow-up question:</strong> ${stripMd(data.clarifying_question.question)}` : ""}
      ${data.claim_first_readiness ? `<br/><strong>Claim Readiness:</strong> ${data.claim_first_readiness.claim_readiness_score_0_to_100}/100 · Cover/Stock ${data.claim_first_readiness.average_clause_protection.si_to_stock_ratio}x · Baseline photo saved` : ""}
      ${data.integrity_audit ? `<br/><span class="mono" style="font-size:11px;color:var(--muted);">Audit ref: ${data.integrity_audit.decision_hash.slice(0, 12)}…</span>` : ""}
    </div>
    ${
      data.claim_first_readiness?.plain_language_exclusions_top3
        ? `<div class="sub-section" style="margin-top:10px;">
            <h4>Top 3 Exclusions Read Aloud Before Buying</h4>
            <ul class="clean-list" style="margin-top:4px;">
              ${data.claim_first_readiness.plain_language_exclusions_top3.map((e) => `<li>${stripMd(e)}</li>`).join("")}
            </ul>
          </div>`
        : ""
    }
  `;

  const maskedList = data.dpdp_audit.pii_masked_before_inference || [];
  const piiText = maskedList.length && maskedList[0] !== "None detected" ? `Hidden: ${maskedList.join(", ")}` : "No personal IDs found (auto-masked when present)";
  qs("dpdpAuditValue").textContent = `Consent verified · ${piiText}`;
}

function renderClaimTelemetry(data) {
  const c = data.claim_assessment;
  const meta = data.inference_meta;
  qs("telemetryTitle").textContent = "Claim Review & Payout Summary";
  qs("modelPill").textContent = `${meta.provider} · ${meta.model}`;
  qs("telemetryEmpty").classList.add("hidden");

  const container = qs("telemetryContent");
  container.classList.remove("hidden");
  container.innerHTML = `
    <div class="telemetry-metrics">
      <div class="metric-tile">
        <span>Status</span>
        <strong>${humanize(c.triage_decision)}</strong>
      </div>
      <div class="metric-tile">
        <span>Estimated Damage</span>
        <strong>${inr(c.estimated_loss_inr)}</strong>
      </div>
      <div class="metric-tile">
        <span>Instant Payout Cap</span>
        <strong>${inr(c.recommended_fast_track_payout_inr)}</strong>
      </div>
    </div>

    <div class="detail-split">
      <div class="sub-section">
        <h4>What the Photo Shows</h4>
        <ul class="clean-list" style="margin-top:0;">
          ${(c.visual_findings || []).map((f) => `<li>${stripMd(f)}</li>`).join("")}
        </ul>
      </div>
      <div class="sub-section">
        <h4>Consistency &amp; Fraud Checks</h4>
        ${(c.fraud_and_consistency_checks || [])
          .map(
            (chk) => `
          <div class="hazard-row">
            <div><span class="sev-pill ${chk.status === "PASS" ? "sev-low" : "sev-medium"}">${chk.status}</span><strong>${stripMd(chk.check)}</strong></div>
            <div style="color:var(--text-soft);margin-top:2px;">${stripMd(chk.note)}</div>
          </div>
        `
          )
          .join("")}
      </div>
    </div>

    <div class="proof-banner">
      <strong>Insurer Summary:</strong> ${stripMd(c.tpa_summary)}
      ${data.guardrail_audit?.corroboration ? `<br/><strong>Evidence Match:</strong> ${data.guardrail_audit.corroboration.corroboration_score_0_to_100}/100 · ${humanize(data.guardrail_audit.corroboration.temporal_context.window)} · AI mode: ${humanize(data.guardrail_audit.corroboration.ai_write_access)}` : ""}
      ${data.claim_preflight ? `<br/><strong>Pre-Submit Check:</strong> ${data.claim_preflight.claimability_score_0_to_100}/100 (${humanize(data.claim_preflight.preflight_status)})` : ""}
      ${data.integrity_audit ? `<br/><span class="mono" style="font-size:11px;color:var(--muted);">Audit ref: ${data.integrity_audit.decision_hash.slice(0, 12)}…</span>` : ""}
    </div>
  `;

  const maskedList = data.dpdp_audit.pii_masked_before_inference || [];
  const piiText = maskedList.length && maskedList[0] !== "None detected" ? `Hidden: ${maskedList.join(", ")}` : "No personal IDs found";
  qs("dpdpAuditValue").textContent = `Claim privacy check complete · ${piiText}`;
}

function updateSoundbox(text, lang, isAi = true, romanized = "") {
  resetSoundboxAudio();
  const clean = stripMd(text);
  state.lastSoundboxText = clean;
  state.lastRomanizedText = stripMd(romanized || "");
  state.hasAiSoundboxOutput = isAi;
  qs("soundboxScript").textContent = clean;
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
      <div class="mono" style="font-size:11px;margin-top:6px;color:var(--muted);">Evidence ref: ${data.tpa_ready_evidence_bundle_hash.slice(0, 12)}…</div>
    `;
  } catch (err) {
    errBox.textContent = err.message;
    errBox.classList.remove("hidden");
  } finally {
    btn.disabled = false;
    btn.textContent = "Check Claim Before Submitting";
  }
}

async function runGuardProofPanel(mode) {
  const box = qs("guardProofBox");
  box.classList.remove("hidden");
  box.textContent = "Running live check…";
  try {
    if (mode === "redteam") {
      const data = await (await fetch("/api/eval-redteam")).json();
      box.innerHTML = `<strong>Safety Checks: ${data.passed}/${data.total} PASSED (${data.elapsed_ms}ms)</strong><br/>` +
        data.results.map((r) => `${r.passed ? "PASS" : "FAIL"} · <span class="mono">${r.test}</span>: ${r.evidence}`).join("<br/>");
    } else if (mode === "taxonomy") {
      const data = await (await fetch("/api/rejection-taxonomy")).json();
      box.innerHTML = `<strong>${data.north_star_metric}</strong><br/>` +
        data.taxonomy.map((t) => `<strong>${t.id}:</strong> ${t.cause} → ${t.eliminator}`).join("<br/>");
    } else if (mode === "graph") {
      const data = await (await fetch("/api/graph-summary")).json();
      const labels = Object.entries(data.nodes_by_label || {}).map(([k, v]) => `${k.replace("KG_", "")}: ${v}`).join(" · ");
      const edges = Object.entries(data.edges_by_type || {}).map(([k, v]) => `${humanize(k)}: ${v}`).join(" · ");
      const modeLbl = data.backend === "neo4j_bolt" ? "Neo4j Live (Bolt)" : "SQLite Property Graph (Neo4j-compatible)";
      box.innerHTML = `<strong>Knowledge Graph · ${modeLbl}</strong><br/>Nodes (${data.total_nodes}): ${labels || "None"}<br/>Links (${data.total_edges}): ${edges || "None"}`;
    } else if (mode === "multiangle") {
      const s = state.currentScenario;
      const res = await fetch("/api/multi-angle-assess", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ merchant_id: s.id, base_daily_inr: 14 }),
      });
      const data = await res.json();
      const items = (data.inventory.products || [])
        .map((p) => `• <strong>${p.sku_group}</strong> (${p.qty_est} units, ${inr(p.qty_est * p.unit_val_inr)}, ${p.elevation_in}" off floor · ${humanize(p.angle)})`)
        .join("<br/>");
      const alerts = (data.proactive_alerts || [])
        .map((a) => `<br/><span style="color:var(--warn);"><strong>Pre-Loss Alert:</strong> ${a.item} — ${a.action}</span>`)
        .join("");
      box.innerHTML = `<strong>Multi-Angle Shop Inventory (${data.inventory.angles_coverage_pct}% angles · ${inr(data.inventory.estimated_total_inventory_inr)} est.)</strong><br/>` +
        items +
        `<br/><strong>Trust Score:</strong> ${data.trust_score.trust_score_0_to_100}/100 (${data.trust_score.tier}) · <strong>Rate:</strong> ${inr(data.adjusted_daily_inr)}/active day (-${data.monitoring_discount.discount_pct}%)` +
        alerts;
    } else if (mode === "checkin" || mode === "camera") {
      const s = state.currentScenario;
      const isCam = mode === "camera";
      const res = await fetch("/api/monitoring-checkin", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          merchant_id: s.id,
          mode: isCam ? "live_camera_opt_in" : "photo_checkin",
          live_camera_opt_in: isCam,
          privacy_face_blur: true,
          hazard_fixed_item: isCam ? "Raised bottom sacks to 6\"+ pallet" : null,
          note: isCam ? "Opt-in camera enabled with customer face blur." : "Weekly shop condition check-in photo logged.",
          base_daily_inr: 14,
        }),
      });
      const data = await res.json();
      box.innerHTML = `<strong>${isCam ? "Opt-In Live Camera Connected (Faces Blurred)" : "Regular Check-In Photo Logged"}</strong><br/>` +
        `Monitoring Discount: <strong>-${data.monitoring_discount.discount_pct}%</strong> → <strong>${inr(data.adjusted_daily_inr)}/active day</strong> (from ${inr(data.base_daily_inr)})<br/>` +
        `Trust Score: <strong>${data.trust_score.trust_score_0_to_100}/100 (${data.trust_score.tier})</strong> · ${data.trust_score.claim_approval_impact}`;
    } else if (mode === "lifecycle") {
      const s = state.currentScenario;
      const res = await fetch("/api/lifecycle/run", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          merchant_id: s.id,
          live_camera_opt_in: true,
          privacy_face_blur: true,
          hazard_fixed: true,
          claim_loss_inr: 40000,
          base_daily_inr: 14,
        }),
      });
      const data = await res.json();
      if (!res.ok) throw new Error(data.detail || "Lifecycle run failed");
      const cert = data.certificate;
      const led = data.daily_deduction_ledger;
      const stepsHtml = (data.steps || [])
        .map((st) => `<div style="margin-top:4px;"><strong>${st.step}. ${st.title}:</strong> ${st.plain_summary}</div>`)
        .join("");
      const ledgerHtml = (led.entries || [])
        .map((e) => `D${e.day}: ₹${e.upi_sales_inr.toLocaleString("en-IN")} sales → <strong>₹${e.deducted_inr}</strong>`)
        .join(" · ");
      const invProducts = data.inventory?.products || [];
      const productsHtml = invProducts
        .map((p) => `• <strong>${p.sku_group}</strong> — ${p.qty_est} × ${inr(p.unit_val_inr)} = <strong>${inr((p.qty_est || 1) * (p.unit_val_inr || 0))}</strong> (${p.elevation_in ?? "?"}" off floor · ${humanize(p.angle || "shop")})`)
        .join("<br/>");
      box.innerHTML =
        `<strong>Complete 6-Step Shop Journey · ${cert.certificate_id}</strong>` +
        stepsHtml +
        (invProducts.length
          ? `<div style="margin-top:8px;padding-top:6px;border-top:1px solid #d7e3f4;"><strong>All Recognized Products (${invProducts.length} groups · ${inr(data.inventory?.estimated_total_inventory_inr || 0)} est.):</strong><br/>${productsHtml}</div>`
          : "") +
        `<div style="margin-top:8px;padding-top:6px;border-top:1px solid #d7e3f4;">` +
        `<strong>Sample 7-Day Auto-Deduct Ledger:</strong> ${ledgerHtml}<br/>` +
        `<em>Charged ${led.days_charged}/${led.days_tracked} days (₹${led.total_deducted_inr} total; ₹0 on ${led.days_free} slow/closed days)</em>` +
        `</div>` +
        `<div style="margin-top:6px;padding-top:6px;border-top:1px solid #d7e3f4;">` +
        `<strong>Written Certificate:</strong> Policy ${cert.policy_number} · Cover ${inr(cert.sum_insured_inr)} · Rate ${inr(cert.daily_rate_discounted_inr)}/active day (-${cert.discount_pct}%) · Trust ${cert.trust_score}/100 (${cert.trust_tier})<br/>` +
        `<strong>Claim Math:</strong> ${inr(cert.claim_math.reported_loss_inr)} loss − ${inr(cert.claim_math.standard_excess_inr)} standard share = <strong>${inr(cert.claim_math.fast_track_payout_inr)} fast-track</strong>` +
        (cert.claim_math.remaining_via_video_survey_inr > 0 ? ` + ${inr(cert.claim_math.remaining_via_video_survey_inr)} quick video check` : "") +
        `<br/><strong>Appeals:</strong> ${cert.appeal_path} · <span class="mono" style="font-size:11px;color:var(--muted);">Ref: ${cert.audit_ref}</span>` +
        `</div>`;
    } else if (mode === "history") {
      const s = state.currentScenario;
      const data = await (await fetch(`/api/merchant-history/${s.id}`)).json();
      const t = data.latest_trust_score;
      box.innerHTML = `<strong>Shop Graph History (${s.merchant_name})</strong><br/>` +
        `Angles captured: ${data.angles_covered.length}/5 · Products tracked: ${data.products.length} · Check-ins: ${data.checkins_count} · Hazards fixed: ${data.hazards_fixed_count} · Live camera: ${data.live_camera_opt_in ? "Opt-in (face blur ON)" : "Off"}<br/>` +
        `Trust Score: <strong>${t.trust_score_0_to_100}/100 (${t.tier})</strong> — ${t.claim_approval_impact}`;
    } else {
      const data = await (await fetch("/api/counterfactual")).json();
      box.innerHTML = `<strong>${data.title}</strong><br/>Without AI: ${data.without_ai.form_fields} fields, ${data.without_ai.onboarding_time}, ${data.without_ai.claim_turnaround}.<br/>With AI Engine: ${data.with_ai_engine.form_fields} fields, ${data.with_ai_engine.onboarding_time}, ${data.with_ai_engine.claim_turnaround}.`;
    }
  } catch (err) {
    box.textContent = `Check failed: ${err.message}`;
  }
}

async function runLiveMultiAngleVision(customFiles = null) {
  const out = qs("multiAngleAiOutput");
  const pill = qs("multiAngleStatusPill");
  const btn = qs("runLiveMultiAngleAiBtn");
  if (!out || !btn) return;
  out.classList.remove("hidden");
  out.innerHTML = "<strong>Inspecting shop photos with Vision AI…</strong> Reading stock, shelf height, Soundbox/POS, electrical panel, and hazards.";
  if (pill) pill.textContent = "Running Vision AI…";
  btn.disabled = true;

  try {
    const s = state.currentScenario;
    const fd = new FormData();
    fd.append("dpdp_consent", String(qs("dpdpConsent")?.checked ?? true));
    fd.append("merchant_id", s.id);
    fd.append("language", state.language);
    fd.append("daily_avg_upi_inr", String(s.daily_avg_upi_inr));
    fd.append("imd_alert", (s.recent_events?.[0]?.imd_alert) || "");
    if (customFiles && customFiles.length) {
      const filesArr = Array.from(customFiles).slice(0, 5);
      filesArr.forEach((f) => fd.append("images", f));
      fd.append("use_demo_angles", "false");
      const grid = qs("demoAngleGrid");
      if (grid) {
        grid.innerHTML = filesArr
          .map((f, i) => `<figure style="margin:0;"><img src="${URL.createObjectURL(f)}" alt="Uploaded shop angle ${i + 1}" style="width:100%;height:78px;object-fit:cover;border-radius:8px;border:1px solid #d7e3f4;" /><figcaption style="font-size:11px;color:var(--text-soft);margin-top:3px;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">${i + 1}. ${f.name}</figcaption></figure>`)
          .join("");
      }
    } else {
      fd.append("use_demo_angles", "true");
    }
    const res = await fetch("/api/multi-angle-vision", { method: "POST", body: fd });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "Multi-angle Vision AI failed");

    const ext = data.extraction || {};
    const sf = ext.safety_features || {};
    const q = data.regulated_quote || {};
    const meta = data.inference_meta || {};
    if (pill) pill.textContent = `${meta.provider || "Vision AI"} · ${meta.model || ""}`.trim();

    const safetyBadges = [
      ["Soundbox/POS", sf.soundbox_pos_visible],
      ["Metal Shutter", sf.metal_shutter_visible],
      ["MCB Box", sf.mcb_box_visible],
      ["Inverter UPS", sf.inverter_ups_visible],
      ["Raised Pallets", sf.raised_pallets_visible],
      ["Fire Extinguisher", sf.fire_extinguisher_visible],
      ["CCTV", sf.cctv_visible],
    ].map(([lbl, ok]) => `<span class="chip ${ok ? "success" : "muted"}" style="font-size:11px;padding:2px 7px;">${ok ? "✓" : "✗"} ${lbl}</span>`).join(" ");

    const anglesHtml = (ext.angle_findings || [])
      .map((a) => `<div style="margin-top:4px;"><strong>${a.label || humanize(a.angle)} (${a.clarity_score_0_to_10 ?? "-"}/10):</strong> ${a.summary}${a.hazard_flag ? ` <em style="color:var(--warn);">[${a.hazard_flag}]</em>` : ""}</div>`)
      .join("");

    const productsHtml = (ext.products || [])
      .map((p) => `• <strong>${p.sku_group}</strong> — ${p.qty_est} × ${inr(p.unit_val_inr)} = <strong>${inr((p.qty_est || 1) * (p.unit_val_inr || 0))}</strong> (${p.elevation_in ?? "?"}" off floor · ${humanize(p.peril_risk || "general")})`)
      .join("<br/>");

    const hazardsHtml = (ext.detected_hazards || [])
      .map((h) => `• <strong style="color:${h.severity === "high" ? "#b91c1c" : "var(--warn)"};">[${String(h.severity || "").toUpperCase()}] ${h.hazard}</strong> → ${h.mitigation_tip}`)
      .join("<br/>");

    out.innerHTML =
      `<strong>${data.photos_inspected} Photos Analyzed by ${meta.provider || "Vision AI"} (${meta.model || "live"})</strong><br/>` +
      `<span>Category: <strong>${ext.shop_category || "Retail"}</strong> · Est. Stock: <strong>${inr(ext.estimated_stock_value_inr || 0)}</strong> · Risk Score: <strong>${ext.risk_score_0_to_100 ?? "-"}/100</strong> · Recommended Cover: <strong>${inr(q.sum_insured_breakdown_inr?.total || 0)}</strong> at <strong>${inr(q.daily_micro_deduction_inr || 14)}/active day</strong></span>` +
      `<div style="margin:6px 0;display:flex;flex-wrap:wrap;gap:4px;">${safetyBadges}</div>` +
      `<div style="margin-top:6px;padding-top:6px;border-top:1px solid #d7e3f4;"><strong>Per-Angle Findings:</strong>${anglesHtml}</div>` +
      `<div style="margin-top:6px;padding-top:6px;border-top:1px solid #d7e3f4;"><strong>Extracted Product Groups (${(ext.products || []).length}):</strong><br/>${productsHtml}</div>` +
      (hazardsHtml ? `<div style="margin-top:6px;padding-top:6px;border-top:1px solid #d7e3f4;"><strong>Detected Hazards &amp; Fixes:</strong><br/>${hazardsHtml}</div>` : "") +
      (ext.follow_up_question ? `<div style="margin-top:6px;"><strong>1 Quick Follow-Up:</strong> ${ext.follow_up_question}</div>` : "");

    // Auto-populate the left phone's Quote tab & 1-Tap Bind button from these multi-angle photos
    if (q.sum_insured_breakdown_inr) {
      const quotePayload = {
        merchant_id: data.merchant_id,
        regulated_quote: q,
        ai_assessment: {
          shop_category: ext.shop_category || "Kirana & Grocery",
          risk_score_0_to_100: ext.risk_score_0_to_100 ?? 40,
          estimated_stock_value_inr: ext.estimated_stock_value_inr || 0,
          visible_assets: (ext.products || []).map((p) => p.sku_group),
          detected_hazards: ext.detected_hazards || [],
          soundbox_vernacular_pitch: ext.soundbox_summary_local || "",
        },
        inference_meta: meta,
      };
      state.activeQuote = quotePayload;
      renderQuoteCard(quotePayload);
      switchPhoneTab("underwrite");
    }

    if (ext.soundbox_summary_local) {
      updateSoundbox(ext.soundbox_summary_local, state.language, true);
    }
  } catch (err) {
    if (pill) pill.textContent = "Error";
    out.textContent = `Vision AI error: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
}

async function runLiveLifecycleAi() {
  const out = qs("multiAngleAiOutput");
  const btn = qs("runLiveLifecycleAiBtn");
  if (!out || !btn) return;
  out.classList.remove("hidden");
  out.innerHTML = "<strong>Running complete 6-step AI journey…</strong> Inspecting 4 shop photos, checking real 2025 rain data, building trust score, verifying damage photo, and issuing certificate.";
  btn.disabled = true;
  try {
    const s = state.currentScenario;
    const res = await fetch("/api/lifecycle/run", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        merchant_id: s.id,
        language: state.language,
        live_camera_opt_in: true,
        privacy_face_blur: true,
        hazard_fixed: true,
        claim_loss_inr: 40000,
        base_daily_inr: 14,
        use_live_ai: true,
        use_demo_angles: true,
      }),
    });
    const data = await res.json();
    if (!res.ok) throw new Error(data.detail || "AI lifecycle run failed");
    const cert = data.certificate;
    const led = data.daily_deduction_ledger;
    const meta = data.vision_inference_meta || {};
    const stepsHtml = (data.steps || []).map((st) => `<div style="margin-top:4px;"><strong>${st.step}. ${st.title}:</strong> ${st.plain_summary}</div>`).join("");
    const invProducts = (data.inventory?.products || []);
    const productsHtml = invProducts
      .map((p) => `• <strong>${p.sku_group}</strong> — ${p.qty_est} × ${inr(p.unit_val_inr)} = <strong>${inr((p.qty_est || 1) * (p.unit_val_inr || 0))}</strong> (${p.elevation_in ?? "?"}" off floor · ${humanize(p.angle || "shop")} · ${humanize(p.peril_risk || "general")})`)
      .join("<br/>");
    const ext = data.vision_extraction || {};
    const sf = ext.safety_features || {};
    const safetyHtml = Object.keys(sf).length
      ? `<div style="margin:6px 0;display:flex;flex-wrap:wrap;gap:4px;">` +
        [["Soundbox/POS", sf.soundbox_pos_visible], ["Metal Shutter", sf.metal_shutter_visible], ["MCB Box", sf.mcb_box_visible], ["Inverter UPS", sf.inverter_ups_visible], ["Raised Pallets", sf.raised_pallets_visible], ["Fire Extinguisher", sf.fire_extinguisher_visible], ["CCTV", sf.cctv_visible]]
          .map(([lbl, ok]) => `<span class="chip ${ok ? "success" : "muted"}" style="font-size:11px;padding:2px 7px;">${ok ? "✓" : "✗"} ${lbl}</span>`).join(" ") +
        `</div>`
      : "";
    const hazardsHtml = (ext.detected_hazards || [])
      .map((h) => `• <strong style="color:${h.severity === "high" ? "#b91c1c" : "var(--warn)"};">[${String(h.severity || "").toUpperCase()}] ${h.hazard}</strong> → ${h.mitigation_tip}`)
      .join("<br/>");
    out.innerHTML =
      `<strong>Complete AI Journey · ${cert.certificate_id}</strong> ${data.ai_powered ? `<span class="chip success" style="font-size:11px;padding:1px 6px;">Live Vision AI · ${meta.provider || ""}</span>` : ""}` +
      stepsHtml +
      (invProducts.length
        ? `<div style="margin-top:8px;padding-top:6px;border-top:1px solid #d7e3f4;"><strong>All Recognized Products (${invProducts.length} groups · ${inr(data.inventory?.estimated_total_inventory_inr || 0)} est.):</strong>${safetyHtml}<br/>${productsHtml}</div>`
        : "") +
      (hazardsHtml ? `<div style="margin-top:6px;padding-top:6px;border-top:1px solid #d7e3f4;"><strong>Hazards &amp; Fixes:</strong><br/>${hazardsHtml}</div>` : "") +
      `<div style="margin-top:8px;padding-top:6px;border-top:1px solid #d7e3f4;"><strong>7-Day Billing:</strong> Charged ${led.days_charged}/${led.days_tracked} days (${inr(led.total_deducted_inr)} total; ₹0 on ${led.days_free} slow/closed days) · <strong>Trust Score:</strong> ${cert.trust_score}/100 (${cert.trust_tier}) · <strong>Rate:</strong> ${inr(cert.daily_rate_discounted_inr)}/active day (-${cert.discount_pct}%)</div>` +
      `<div style="margin-top:4px;"><strong>Certificate:</strong> ${cert.policy_number} · Cover ${inr(cert.sum_insured_inr)} · Fast-Track Eligible ${inr(cert.claim_math.fast_track_payout_inr)} · Ref: <span class="mono">${cert.audit_ref}</span></div>`;
    if (cert.voice_message_synced) {
      updateSoundbox(cert.voice_message_synced, state.language, true);
    }
  } catch (err) {
    out.textContent = `AI Journey error: ${err.message}`;
  } finally {
    btn.disabled = false;
  }
}

function bindTopLevelEvents() {
  qs("merchantSelect").addEventListener("change", (e) => applyScenario(e.target.value));
  qs("languageSelect").addEventListener("change", (e) => handleLanguageChange(e.target.value));

  document.querySelectorAll(".view-tab").forEach((btn) => {
    btn.addEventListener("click", () => switchMainView(btn.dataset.view));
  });

  qs("rerunEvalsBtn")?.addEventListener("click", loadLiveEvals);
  qs("startGuidedDemoBtn")?.addEventListener("click", startGuidedDemo);
  qs("guidedPrevBtn")?.addEventListener("click", () => goGuidedStep(state.guidedIdx - 1));
  qs("guidedNextBtn")?.addEventListener("click", () => goGuidedStep(state.guidedIdx + 1));
  qs("guidedExitBtn")?.addEventListener("click", exitGuidedDemo);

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
  qs("showGraphBtn").addEventListener("click", () => runGuardProofPanel("graph"));
  qs("runMultiAngleBtn").addEventListener("click", () => runGuardProofPanel("multiangle"));
  qs("logCheckinBtn").addEventListener("click", () => runGuardProofPanel("checkin"));
  qs("optInCamBtn").addEventListener("click", () => runGuardProofPanel("camera"));
  qs("showHistoryBtn").addEventListener("click", () => runGuardProofPanel("history"));
  qs("runLifecycleBtn")?.addEventListener("click", () => runGuardProofPanel("lifecycle"));
  qs("runLiveMultiAngleAiBtn")?.addEventListener("click", () => runLiveMultiAngleVision(null));
  qs("multiAngleFilesInput")?.addEventListener("change", (e) => {
    if (e.target.files?.length) runLiveMultiAngleVision(e.target.files);
  });
  qs("runLiveLifecycleAiBtn")?.addEventListener("click", runLiveLifecycleAi);
  qs("playSoundboxBtn").addEventListener("click", playSoundbox);
  qs("recordUnderwriteBtn").addEventListener("click", (e) => toggleRecording("merchantNote", e.currentTarget));
  qs("recordClaimBtn").addEventListener("click", (e) => toggleRecording("claimNote", e.currentTarget));
}

function switchMainView(target) {
  document.querySelectorAll(".view-tab").forEach((b) => {
    const active = b.dataset.view === target;
    b.classList.toggle("active", active);
    b.setAttribute("aria-selected", String(active));
  });
  qs("view-demo")?.classList.toggle("hidden", target !== "demo");
  qs("view-evals")?.classList.toggle("hidden", target !== "evals");
  qs("view-casestudy")?.classList.toggle("hidden", target !== "casestudy");
  if (target === "evals") {
    loadLiveEvals();
  }
}

async function loadLiveEvals() {
  const grid = qs("evalCardsGrid");
  const scoreEl = qs("evalScoreVal");
  const timeEl = qs("evalTimeVal");
  const graphEl = qs("evalGraphVal");
  if (!grid) return;
  scoreEl.textContent = "Running…";
  try {
    const [evalRes, dataRes, graphRes] = await Promise.all([
      fetch("/api/evals"),
      fetch("/api/data-sources"),
      fetch("/api/graph-summary"),
    ]);
    const report = await evalRes.json();
    const sources = await dataRes.json();
    const g = await graphRes.json();

    scoreEl.textContent = `${report.passed} / ${report.total} PASS`;
    scoreEl.style.color = report.passed === report.total ? "#047857" : "#dc2626";
    timeEl.textContent = `${report.elapsed_ms} ms`;
    graphEl.textContent = g.backend === "neo4j_bolt" ? `Neo4j Live (${g.total_nodes} nodes)` : `SQLite Graph (${g.total_nodes} nodes)`;

    grid.innerHTML = (report.checks || [])
      .map(
        (c) => `
        <article class="eval-card">
          <div class="eval-card-top">
            <span class="chip ${c.passed ? "success" : "muted"}">${c.passed ? "PASS" : "FAIL"} · ${c.id}</span>
            <span style="font-size:12px;color:var(--muted);font-weight:600;">${c.category}</span>
          </div>
          <h4>${c.title}</h4>
          <p class="eval-why">${c.plain_why}</p>
          <div class="eval-proof"><strong>Live proof:</strong> ${c.evidence}</div>
        </article>`
      )
      .join("");

    const dGrid = qs("dataSourcesGrid");
    if (dGrid && sources) {
      const wRows = (sources.weather_monsoon_2025 || [])
        .map((r) => `${r.city}: <strong>${r.total_rain_mm} mm</strong> (${r.days_ge_15mm} heavy days)`)
        .join(" · ");
      const ir = sources.irdai_bharat_sookshma || {};
      const upi = sources.npci_upi_fy26 || {};
      const pm = sources.paytm_fy26 || {};
      dGrid.innerHTML = `
        <div class="data-tile"><h4>Real 2025 Monsoon Rain (Open-Meteo ERA5)</h4><div>${wRows}</div></div>
        <div class="data-tile"><h4>IRDAI Bharat Sookshma Rules</h4><div>Excess: <strong>₹${Number(ir.compulsory_excess_inr || 0).toLocaleString("en-IN")}</strong> · Clause F safe floor: <strong>${ir.min_safe_ratio_pct}%</strong> (${ir.clause_f_waiver_pct}% waiver) · ${ir.perils_count} perils · Ombudsman cap: <strong>₹50L</strong></div></div>
        <div class="data-tile"><h4>NPCI UPI Ecosystem (FY26)</h4><div><strong>${upi.fy26_annual_txns_billion}B</strong> annual txns · <strong>₹${upi.fy26_annual_value_lakh_cr}L Cr</strong> · <strong>${upi.p2m_volume_share_pct}%</strong> merchant payments</div></div>
        <div class="data-tile"><h4>Paytm Merchant Footprint (One97 FY26)</h4><div><strong>${pm.q4_fy26_subscription_devices_crore} Cr</strong> active subscription devices (Q4 FY26 audited) · <strong>₹${pm.fy26_net_profit_cr} Cr</strong> FY26 net profit</div></div>
      `;
    }
  } catch (err) {
    scoreEl.textContent = "Error";
    grid.innerHTML = `<div class="alert-error">Could not load live evals: ${err.message}</div>`;
  }
}

const GUIDED_STEPS = [
  {
    text: "Step 1: A ₹68,500 supplier payout triggers a simple rule check ($0 AI cost) — Soundbox warns the owner to cover new stock.",
    run: async () => {
      switchMainView("demo");
      switchPhoneTab("moments");
      const btn = document.querySelector(".trigger-moment-btn");
      if (btn) btn.click();
    },
  },
  {
    text: "Step 2: Multi-angle photos map every product inside the shop, spot low floor height, and track everything inside the Neo4j graph.",
    run: async () => {
      switchMainView("demo");
      await runGuardProofPanel("multiangle");
      qs("guardProofBox")?.scrollIntoView({ behavior: "smooth", block: "center" });
    },
  },
  {
    text: "Step 3: Optional live camera (with customer faces blurred automatically) lowers the daily rate and raises the Shop Trust Score.",
    run: async () => {
      switchMainView("demo");
      await runGuardProofPanel("camera");
      qs("guardProofBox")?.scrollIntoView({ behavior: "smooth", block: "center" });
    },
  },
  {
    text: "Step 4: One photo replaces 40 English fields — Soundbox speaks the top 3 exclusions aloud BEFORE the shop taps Activate.",
    run: async () => {
      switchMainView("demo");
      switchPhoneTab("underwrite");
      qs("runUnderwriteBtn")?.scrollIntoView({ behavior: "smooth", block: "center" });
    },
  },
  {
    text: "Step 5: On claim day, plain rules check clarity, catch duplicates, cap instant pay at ₹25,000, and keep Soundbox voice 100% synced.",
    run: async () => {
      switchMainView("demo");
      switchPhoneTab("claims");
      qs("runClaimBtn")?.scrollIntoView({ behavior: "smooth", block: "center" });
    },
  },
  {
    text: "Step 6: Proof on one screen — all 9 live eval tracks pass right now, backed by real 2025 weather, IRDAI rules, and FY26 Paytm data.",
    run: async () => {
      switchMainView("evals");
    },
  },
];

function startGuidedDemo() {
  qs("guidedBanner")?.classList.remove("hidden");
  goGuidedStep(0);
}

function exitGuidedDemo() {
  qs("guidedBanner")?.classList.add("hidden");
}

function goGuidedStep(idx) {
  const clamped = Math.max(0, Math.min(GUIDED_STEPS.length - 1, idx));
  state.guidedIdx = clamped;
  const s = GUIDED_STEPS[clamped];
  qs("guidedStepTag").textContent = `Step ${clamped + 1} / ${GUIDED_STEPS.length}`;
  qs("guidedText").textContent = s.text;
  qs("guidedPrevBtn").disabled = clamped === 0;
  qs("guidedNextBtn").textContent = clamped === GUIDED_STEPS.length - 1 ? "Done" : "Next →";
  if (idx >= GUIDED_STEPS.length) {
    exitGuidedDemo();
    return;
  }
  s.run();
}

init();
