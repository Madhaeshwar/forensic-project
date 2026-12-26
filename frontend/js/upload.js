// ForenShield — Upload Page JS

document.addEventListener('DOMContentLoaded', () => {
  if (localStorage.getItem('fs_theme') === 'light') {
    document.body.classList.add('light');
  }
  // Auth guard: redirect to login if not signed in
  const user = JSON.parse(localStorage.getItem('fs_user') || 'null');
  const token = localStorage.getItem('fs_token');
  if (!user || !token) { window.location.href = '/'; return; }

  const dropZone  = document.getElementById('dropZone');
  const fileInput = document.getElementById('fileInput');
  const cameraInput = document.getElementById('cameraInput');
  const chooseFileBtn = document.getElementById('chooseFileBtn');
  const takePhotoBtn = document.getElementById('takePhotoBtn');
  const stepDrop  = document.getElementById('stepDrop');
  const stepPrev  = document.getElementById('stepPreview');
  const stepCheck = document.getElementById('stepChecking');
  const prevImg   = document.getElementById('previewImg');
  const fileInfo  = document.getElementById('fileInfo');
  const postBtn   = document.getElementById('postBtn');
  const resetBtn  = document.getElementById('resetBtn');
  const fillBar   = document.getElementById('progressFill');
  const alertBox  = document.getElementById('uploadAlert');

  let selectedFile = null;

  /* ── Drop zone ── */
  dropZone.addEventListener('click', () => fileInput.click());
  chooseFileBtn?.addEventListener('click', e => {
    e.stopPropagation();
    fileInput.click();
  });
  takePhotoBtn?.addEventListener('click', e => {
    e.stopPropagation();
    cameraInput?.click();
  });
  fileInput.addEventListener('change', e => handleFile(e.target.files[0]));
  cameraInput?.addEventListener('change', e => handleFile(e.target.files[0]));

  dropZone.addEventListener('dragover', e => { e.preventDefault(); dropZone.classList.add('drag'); });
  dropZone.addEventListener('dragleave', () => dropZone.classList.remove('drag'));
  dropZone.addEventListener('drop', e => {
    e.preventDefault(); dropZone.classList.remove('drag');
    if (e.dataTransfer.files[0]) handleFile(e.dataTransfer.files[0]);
  });

  function handleFile(file) {
    if (!file) return;
    const ok = ['image/jpeg','image/png','image/gif','image/bmp','image/tiff'].includes(file.type);
    if (!ok) return showAlert('Invalid file type. Please choose an image.', 'danger');
    if (file.size > 16 * 1024 * 1024) return showAlert('File too large. Max 16 MB.', 'danger');

    selectedFile = file;
    const reader = new FileReader();
    reader.onload = ev => {
      prevImg.src = ev.target.result;
      fileInfo.textContent = `${file.name}  (${fmtSize(file.size)})`;
      stepDrop.classList.add('hidden');
      stepPrev.classList.remove('hidden');
    };
    reader.readAsDataURL(file);
    clearAlert();
  }

  /* ── Reset ── */
  resetBtn.addEventListener('click', () => {
    selectedFile = null;
    fileInput.value = '';
    if (cameraInput) cameraInput.value = '';
    stepPrev.classList.add('hidden');
    stepDrop.classList.remove('hidden');
    clearAlert();
  });

  /* ── Post ── */
  postBtn.addEventListener('click', async () => {
    if (!selectedFile) return showAlert('Please select an image.', 'danger');

    const caption = document.getElementById('captionInput').value.trim();

    stepPrev.classList.add('hidden');
    stepCheck.classList.remove('hidden');
    animateProgress();

    try {
      // 1. Upload file
      const fd = new FormData();
      fd.append('file', selectedFile);
      fd.append('username', user.username);
      fd.append('caption', caption);

      const upRes = await fetch('/api/upload', {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: fd
      });
      const upData = await upRes.json();
      if (!upData.success) throw new Error(upData.error || 'Upload failed');

      // 2. Analyze
      const anRes = await fetch('/api/analyze', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          'Authorization': `Bearer ${token}`
        },
        body: JSON.stringify({ filename: upData.filename, username: user.username, caption })
      });
      const anData = await anRes.json();
      if (!anData.success) throw new Error(anData.error || 'Analysis failed');

      // Redirect to result page
      window.location.href = `/result?id=${anData.analysis_id}`;

    } catch (err) {
      stepCheck.classList.add('hidden');
      stepPrev.classList.remove('hidden');
      showAlert('Error: ' + err.message, 'danger');
    }
  });

  /* ── Progress animation ── */
  function animateProgress() {
    let p = 0;
    fillBar.style.width = '0%';
    const iv = setInterval(() => {
      p += Math.random() * 20;
      if (p > 88) p = 88;
      fillBar.style.width = p + '%';
      if (p >= 88) clearInterval(iv);
    }, 500);
  }

  /* ── Utils ── */
  function showAlert(msg, type) {
    alertBox.innerHTML = `<div class="alert alert-${type}">${msg}</div>`;
  }
  function clearAlert() { alertBox.innerHTML = ''; }
  function fmtSize(b) {
    if (b < 1024) return b + ' B';
    if (b < 1048576) return (b/1024).toFixed(1) + ' KB';
    return (b/1048576).toFixed(1) + ' MB';
  }
});
