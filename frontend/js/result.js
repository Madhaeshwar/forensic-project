// ForenShield — Result Page JS (user-facing, no AI scores)

document.addEventListener('DOMContentLoaded', async () => {
  if (localStorage.getItem('fs_theme') === 'light') {
    document.body.classList.add('light');
  }
  const params = new URLSearchParams(window.location.search);
  const id = params.get('id');

  const loading = document.getElementById('loadingState');
  const allowed = document.getElementById('allowedState');
  const blocked = document.getElementById('blockedState');
  const error   = document.getElementById('errorState');

  if (!id) {
    loading.classList.add('hidden');
    error.classList.remove('hidden');
    document.getElementById('errorMsg').textContent = 'No result ID found.';
    return;
  }

  try {
    const res  = await fetch(`/api/results/${id}`);
    const data = await res.json();

    if (!res.ok || !data.success) throw new Error(data.error || 'Result not found');

    const record = data.data;
    loading.classList.add('hidden');

    if (record.action_taken === 'Allowed') {
      allowed.classList.remove('hidden');
      renderEmailMessage('allowedEmailMessage', record);
    } else {
      blocked.classList.remove('hidden');
      // Show a friendly reason (first one only, no technical details)
      const reasons = record.reasons || [];
      const friendlyReason = getPrimaryResultMessage(record, reasons);
      document.getElementById('blockedReason').textContent = friendlyReason;
      const reasonList = document.getElementById('reasonList');
      if (reasonList && reasons.length) {
        const extraReasons = getUniqueExtraReasons(reasons, friendlyReason);
        reasonList.innerHTML = extraReasons.length
          ? extraReasons.map(reason => `<div class="alert alert-danger" style="margin-bottom:8px;">${reason}</div>`).join('')
          : '';
      }
      renderEmailMessage('blockedEmailMessage', record);
      setupReviewRequest(id, record);
    }

  } catch (err) {
    loading.classList.add('hidden');
    error.classList.remove('hidden');
    document.getElementById('errorMsg').textContent = err.message;
  }
});

function setupReviewRequest(id, record) {
  const btn = document.getElementById('requestReviewBtn');
  const box = document.getElementById('reviewRequestBox');
  if (!btn || !box) return;

  if (record.review_requested) {
    btn.disabled = true;
    btn.textContent = 'Review Requested';
    box.className = 'alert alert-success';
    box.textContent = 'Your review request was sent to the admin.';
    return;
  }

  btn.addEventListener('click', async () => {
    btn.disabled = true;
    btn.textContent = 'Sending...';
    try {
      const res = await fetch(`/api/results/${id}/request-review`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ reason: 'User says this photo is original.' })
      });
      const data = await res.json();
      if (!res.ok || !data.success) throw new Error(data.error || 'Could not request review');
      btn.textContent = 'Review Requested';
      box.className = 'alert alert-success';
      box.textContent = 'Your review request was sent to the admin.';
    } catch (err) {
      btn.disabled = false;
      btn.textContent = 'Request Review';
      box.className = 'alert alert-danger';
      box.textContent = err.message;
    }
  });
}

function getPrimaryResultMessage(record, reasons) {
  const displayClassification = record.display_classification || record.classification || 'Real';
  if (record.risk_level === 'High') {
    if (record.model_classification === 'Real' && displayClassification !== 'Real') {
      return `The base CNN was uncertain, but forensic checks confirmed this image as ${displayClassification.toLowerCase()}. The final safety decision is Blocked.`;
    }
    if (displayClassification === 'Real') {
      return 'The CNN label was Real, but forensic checks found strong manipulation evidence. The final safety decision is Blocked.';
    }
    return 'The model and forensic checks found enough evidence to block this photo before posting.';
  }
  if (displayClassification !== 'Real' && record.action_taken === 'Allowed') {
    return `The system saw signs of ${displayClassification.toLowerCase()}, but the evidence was not strong enough to block this post automatically.`;
  }
  return reasons.length ? toFriendlyReason(reasons[0]) : 'This image did not pass our safety check.';
}

function getUniqueExtraReasons(reasons, primaryMessage) {
  const seen = new Set([normalizeReason(primaryMessage)]);
  const result = [];
  for (const reason of reasons) {
    const friendly = toFriendlyReason(reason);
    const key = normalizeReason(friendly);
    if (!key || seen.has(key)) continue;
    seen.add(key);
    result.push(friendly);
    if (result.length >= 3) break;
  }
  return result;
}

function normalizeReason(reason) {
  return String(reason || '').toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
}

function renderEmailMessage(id, record) {
  const el = document.getElementById(id);
  const emailMessage = record?.email_message;
  if (!el || !emailMessage) return;
  const to = emailMessage.to || 'registered email';
  const finalLabel = record?.display_classification || record?.classification || 'Real';
  const body = record?.action_taken === 'Allowed'
    ? `Hi ${record?.username || 'User'},\n\nYour photo is live.\n\nStatus: Posted\nCheck: Passed\nRisk: ${record?.risk_level || ''}\n\nThank you for helping keep ForenShield safe.`
    : `Hi ${record?.username || 'User'},\n\nYour photo was not posted.\n\nStatus: Blocked\nIssue: ${finalLabel}\nRisk: ${record?.risk_level || ''}\nReason: ${(record?.reasons && record.reasons[0]) || 'The image did not meet the platform safety rules.'}\n\nPlease upload an original photo.`;
  el.classList.remove('hidden');
  el.innerHTML = `<strong>Email message prepared for ${escapeHtml(to)}</strong>Subject: ${escapeHtml(emailMessage.subject || '')}\n\n${escapeHtml(body)}`;
}

// Convert technical reason to user-friendly language
function toFriendlyReason(reason) {
  if (!reason) return 'This image did not pass our safety check.';
  const r = reason.toLowerCase();
  if (r.includes('deepfake') || r.includes('ai manipulat') || r.includes('identity'))
    return 'This photo appears to have been digitally altered using AI tools.';
  if (r.includes('manual') || r.includes('photoshop') || r.includes('copy-paste') || r.includes('clone'))
    return 'This photo appears to have been manually edited or manipulated.';
  if (r.includes('metadata'))
    return 'We could not verify the authenticity of this image.';
  if (r.includes('watermark') || r.includes('editor mark'))
    return 'The image appears to contain a watermark from an AI editing tool.';
  if (r.includes('body') || r.includes('neck') || r.includes('hand'))
    return 'The face does not match visible body or skin patterns.';
  if (r.includes('face') || r.includes('morph'))
    return 'Our system detected unusual patterns in the faces in this photo.';
  return 'This image did not meet our community photo authenticity standards.';
}

function escapeHtml(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}
