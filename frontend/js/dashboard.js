// ForenShield - Admin Dashboard JS

document.addEventListener('DOMContentLoaded', () => {
  if (sessionStorage.getItem('fs_admin') !== 'true') {
    window.location.href = '/admin-login';
    return;
  }

  document.getElementById('logoutBtn').addEventListener('click', () => {
    sessionStorage.removeItem('fs_admin');
    window.location.href = '/admin-login';
  });

  loadDashboard();
});

async function loadDashboard() {
  try {
    const res = await fetch('/api/admin/dashboard');
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'Failed to load dashboard');

    const d = data.data;

    document.getElementById('s-total').textContent = d.total_uploads;
    document.getElementById('s-real').textContent = d.classification?.real ?? 0;
    document.getElementById('s-ai').textContent = d.classification?.ai_manipulated ?? 0;
    document.getElementById('s-morph').textContent = d.classification?.manually_morphed ?? 0;
    document.getElementById('s-low').textContent = d.risk_distribution?.low ?? 0;
    document.getElementById('s-high').textContent = d.risk_distribution?.high ?? 0;
    document.getElementById('s-review').textContent = d.review_requests?.pending ?? 0;

    const records = d.recent_analyses || [];
    document.getElementById('recordCount').textContent = `${records.length} records`;
    const tbody = document.getElementById('tableBody');

    if (!records.length) {
      tbody.innerHTML = '<tr><td colspan="10" style="text-align:center;padding:32px;color:var(--text3);">No records yet</td></tr>';
      return;
    }

    tbody.innerHTML = records.map((r) => {
      const riskChip = r.risk_level === 'Low' ? 'chip-low' : 'chip-high';
      const actionChip = r.action_taken === 'Allowed' ? 'chip-allowed' : 'chip-blocked';
      const ts = r.upload_timestamp ? new Date(r.upload_timestamp).toLocaleString() : '-';
      const conf = Number(r.confidence_score || 0).toFixed(1);
      const risk = Number(r.risk_score || 0).toFixed(1);
      const displayClassification = r.display_classification || r.classification || '-';
      const reviewStatus = r.review_requested ? (r.review_status || 'Pending') : '-';
      const reviewChip = r.review_requested ? 'chip-high' : 'chip-low';
      const reviewCell = reviewStatus === 'Pending'
        ? `<div style="display:flex;gap:6px;flex-wrap:wrap;">
             <button class="btn btn-sm btn-secondary" onclick="updateReview('${r._id}','approve')">Approve</button>
             <button class="btn btn-sm btn-secondary" onclick="updateReview('${r._id}','reject')">Reject</button>
           </div>`
        : `<span class="chip ${reviewChip}">${reviewStatus}</span>`;

      const detail = JSON.stringify({
        display_classification: displayClassification,
        final_classification: r.classification,
        model_classification: r.model_classification,
        classification_source: r.classification_source,
        review_requested: r.review_requested || false,
        review_status: r.review_status || '',
        review_reason: r.review_reason || '',
        review_requested_at: r.review_requested_at || '',
        metadata: r.metadata,
        forensic_analysis: r.forensic_analysis,
        analysis_details: r.analysis_details
      }, null, 2);

      const safe = detail
        .replace(/</g, '&lt;')
        .replace(/>/g, '&gt;')
        .replace(/"/g, '&quot;');

      return `<tr>
        <td style="max-width:120px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;" title="${r.filename}">${r.filename || '-'}</td>
        <td>${r.username || '-'}</td>
        <td>${displayClassification}</td>
        <td>${conf}%</td>
        <td>${risk}/100</td>
        <td><span class="chip ${riskChip}">${r.risk_level || '-'}</span></td>
        <td><span class="chip ${actionChip}">${r.action_taken || '-'}</span></td>
        <td>${reviewCell}</td>
        <td style="white-space:nowrap;">${ts}</td>
        <td><button class="btn btn-sm btn-secondary" onclick="showDetail('${r._id}','${safe.replace(/'/g, '&#39;')}')">View</button></td>
      </tr>`;
    }).join('');
  } catch (err) {
    document.getElementById('tableBody').innerHTML =
      `<tr><td colspan="10"><div class="alert alert-danger">${err.message}</div></td></tr>`;
  }
}

function showDetail(id, jsonStr) {
  try {
    const obj = JSON.parse(
      jsonStr
        .replace(/&#39;/g, "'")
        .replace(/&quot;/g, '"')
        .replace(/&lt;/g, '<')
        .replace(/&gt;/g, '>')
    );
    document.getElementById('detailContent').textContent = JSON.stringify(obj, null, 2);
  } catch {
    document.getElementById('detailContent').textContent = jsonStr;
  }
  document.getElementById('detailModal').classList.remove('hidden');
}

async function updateReview(id, action) {
  try {
    const res = await fetch(`/api/admin/reviews/${id}/${action}`, { method: 'POST' });
    const data = await res.json();
    if (!res.ok || !data.success) throw new Error(data.error || 'Review update failed');
    await loadDashboard();
  } catch (err) {
    alert(err.message);
  }
}
