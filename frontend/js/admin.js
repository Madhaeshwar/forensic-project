// ForenShield — Admin Login JS

document.addEventListener('DOMContentLoaded', () => {
  // If already logged in as admin, redirect
  if (sessionStorage.getItem('fs_admin') === 'true') {
    window.location.href = '/admin-dashboard';
    return;
  }

  document.getElementById('adminLoginForm').addEventListener('submit', async e => {
    e.preventDefault();
    const username = document.getElementById('adminUser').value.trim();
    const password = document.getElementById('adminPass').value;
    const msgEl    = document.getElementById('loginMsg');

    msgEl.innerHTML = '<div class="alert alert-info">Authenticating…</div>';

    try {
      const res  = await fetch('/api/admin/login', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ username, password })
      });
      const data = await res.json();

      if (data.success) {
        sessionStorage.setItem('fs_admin', 'true');
        window.location.href = '/admin-dashboard';
      } else {
        msgEl.innerHTML = '<div class="alert alert-danger">Invalid credentials. Access denied.</div>';
      }
    } catch (err) {
      msgEl.innerHTML = `<div class="alert alert-danger">Error: ${err.message}</div>`;
    }
  });
});
