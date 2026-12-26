// ForenShield â€” Feed & Auth Logic

const App = {
  user: null,
  token: null,
  savedIds: [],
  likedIds: [],
  allPosts: []
};

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• INIT â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
document.addEventListener('DOMContentLoaded', async () => {
  loadLocal();
  applyTheme();

  if (App.token && await refreshSession()) {
    showApp();
  } else {
    showLogin();
  }

  // Login form
  document.getElementById('loginForm').addEventListener('submit', async e => {
    e.preventDefault();
    const u = document.getElementById('loginUser').value.trim();
    const p = document.getElementById('loginPass').value;
    if (!u) return showAlert('loginAlert', 'Enter a username', 'danger');

    try {
      showAlert('loginAlert', 'Signing in...', 'info');
      const data = await apiJson('/api/auth/login', {
        method: 'POST',
        body: JSON.stringify({ username: u, password: p })
      });
      saveSession(data.user, data.token);
      showApp();
    } catch (err) {
      showAlert('loginAlert', err.message, 'danger');
    }
  });

  document.getElementById('showLoginPass')?.addEventListener('change', e => {
    document.getElementById('loginPass').type = e.target.checked ? 'text' : 'password';
  });
  document.getElementById('forgotBtn')?.addEventListener('click', () => {
    showAlert('loginAlert', 'Password recovery is not available for this account yet. Please contact the platform administrator.', 'info');
  });

  // Signup form
  document.getElementById('signupForm').addEventListener('submit', async e => {
    e.preventDefault();
    const u = document.getElementById('signupUser').value.trim().toLowerCase();
    const n = document.getElementById('signupName').value.trim();
    const email = document.getElementById('signupEmail').value.trim().toLowerCase();
    const p = document.getElementById('signupPass').value;
    if (!u || !n || !email) return showAlert('signupAlert', 'Fill all fields', 'danger');
    if (!/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(email)) return showAlert('signupAlert', 'Enter a valid email address', 'danger');
    const passwordError = getPasswordError(p);
    if (passwordError) return showAlert('signupAlert', passwordError, 'danger');

    try {
      showAlert('signupAlert', 'Creating account...', 'info');
      await apiJson('/api/auth/signup', {
        method: 'POST',
        body: JSON.stringify({ username: u, displayName: n, email, password: p })
      });
      document.getElementById('signupForm').reset();
      document.getElementById('loginUser').value = u;
      document.getElementById('signupScreen').classList.add('hidden');
      document.getElementById('loginScreen').classList.remove('hidden');
      showAlert('loginAlert', 'Account created successfully. Please sign in.', 'success');
    } catch (err) {
      showAlert('signupAlert', err.message, 'danger');
    }
  });

  document.getElementById('goSignup').addEventListener('click', () => {
    document.getElementById('loginScreen').classList.add('hidden');
    document.getElementById('signupScreen').classList.remove('hidden');
    resetLoginSteps();
  });
  document.getElementById('goLogin').addEventListener('click', () => {
    document.getElementById('signupScreen').classList.add('hidden');
    document.getElementById('loginScreen').classList.remove('hidden');
  });

  // Tab buttons in profile
  document.querySelectorAll('.tab-btn').forEach(btn => {
    btn.addEventListener('click', () => {
      document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      const tab = btn.dataset.tab;
      if (tab === 'posts') {
        document.getElementById('profileGrid').classList.remove('hidden');
        document.getElementById('savedGrid').classList.add('hidden');
        renderProfileGrid(App.allPosts);
      } else {
        document.getElementById('savedGrid').classList.remove('hidden');
        document.getElementById('profileGrid').classList.add('hidden');
        renderSavedGrid();
      }
    });
  });

  document.getElementById('themeSwitch')?.addEventListener('click', () => {
    const next = localStorage.getItem('fs_theme') === 'light' ? 'dark' : 'light';
    localStorage.setItem('fs_theme', next);
    applyTheme();
  });

  document.getElementById('changeAvatarBtn')?.addEventListener('click', () => {
    document.getElementById('avatarInput')?.click();
  });
  document.getElementById('avatarInput')?.addEventListener('change', e => {
    const file = e.target.files?.[0];
    if (file) saveAvatarFile(file);
  });
  document.getElementById('removeAvatarBtn')?.addEventListener('click', () => {
    localStorage.removeItem(avatarKey());
    applyUser();
  });
});

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• AUTH â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
function loadLocal() {
  const u = localStorage.getItem('fs_user');
  if (u) App.user = JSON.parse(u);
  App.token = localStorage.getItem('fs_token');
  App.savedIds = JSON.parse(localStorage.getItem('fs_saved') || '[]');
  App.likedIds = JSON.parse(localStorage.getItem('fs_liked') || '[]');
}

async function refreshSession() {
  try {
    const data = await apiJson('/api/auth/me');
    saveSession(data.user, App.token);
    return true;
  } catch {
    clearSession();
    return false;
  }
}

function saveSession(user, token) {
  App.user = user;
  App.token = token;
  localStorage.setItem('fs_user', JSON.stringify(user));
  localStorage.setItem('fs_token', token);
}

function clearSession() {
  localStorage.removeItem('fs_user');
  localStorage.removeItem('fs_token');
  App.user = null;
  App.token = null;
}

async function logout() {
  try {
    await fetch('/api/auth/logout', {
      method: 'POST',
      headers: App.token ? { 'Authorization': `Bearer ${App.token}` } : {}
    });
  } catch {}
  clearSession();
  showLogin();
}

function showLogin() {
  document.getElementById('loginScreen').classList.remove('hidden');
  document.getElementById('signupScreen').classList.add('hidden');
  document.getElementById('appShell').classList.add('hidden');
}

function resetLoginSteps() {
  const show = document.getElementById('showLoginPass');
  if (show) show.checked = false;
  const pass = document.getElementById('loginPass');
  if (pass) pass.type = 'password';
}

function showApp() {
  document.getElementById('loginScreen').classList.add('hidden');
  document.getElementById('signupScreen').classList.add('hidden');
  document.getElementById('appShell').classList.remove('hidden');
  applyUser();
  showPanel('feed');
  loadFeed();
}

function applyUser() {
  const name = App.user?.displayName || App.user?.username || 'User';
  const initials = name.slice(0, 2).toUpperCase();
  const avatar = getAvatar();
  ['topAvatar', 'sideAvatar', 'composerAvatar', 'profAvatar'].forEach(id => {
    const el = document.getElementById(id);
    if (!el) return;
    if (avatar) {
      el.textContent = '';
      el.style.backgroundImage = `url(${avatar})`;
      el.classList.add('has-photo');
    } else {
      el.textContent = initials;
      el.style.backgroundImage = '';
      el.classList.remove('has-photo');
    }
  });
  const side = document.getElementById('sideUsername');
  if (side) side.textContent = name;
  const settingsAccount = document.getElementById('settingsAccount');
  if (settingsAccount) settingsAccount.textContent = `Signed in as @${App.user?.username || 'user'}`;
}

function avatarKey() {
  return `fs_avatar_${App.user?.username || 'guest'}`;
}

function getAvatar() {
  return localStorage.getItem(avatarKey());
}

function saveAvatarFile(file) {
  if (!file.type.startsWith('image/')) {
    showAlert('feedAlert', 'Please choose an image for profile picture.', 'danger');
    return;
  }
  if (file.size > 2 * 1024 * 1024) {
    showAlert('feedAlert', 'Profile picture must be below 2 MB.', 'danger');
    return;
  }
  const reader = new FileReader();
  reader.onload = e => {
    localStorage.setItem(avatarKey(), e.target.result);
    applyUser();
    showAlert('feedAlert', 'Profile picture updated.', 'success');
  };
  reader.readAsDataURL(file);
}

function applyTheme() {
  const isLight = localStorage.getItem('fs_theme') === 'light';
  document.body.classList.toggle('light', isLight);
  document.getElementById('themeSwitch')?.classList.toggle('on', isLight);
}

function updateSettings() {
  applyTheme();
  const settingsAccount = document.getElementById('settingsAccount');
  if (settingsAccount) settingsAccount.textContent = `Signed in as @${App.user?.username || 'user'}`;
}

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• PANELS â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
function showPanel(panel) {
  ['feedPanel','profilePanel','savedPanel','settingsPanel'].forEach(id => {
    document.getElementById(id)?.classList.add('hidden');
  });
  document.getElementById(panel + 'Panel')?.classList.remove('hidden');

  document.querySelectorAll('.s-link').forEach(l => l.classList.remove('active'));
  const nav = document.getElementById('sNav-' + panel);
  if (nav) nav.classList.add('active');

  if (panel === 'profile') loadProfile();
  if (panel === 'saved') loadSavedFeed();
  if (panel === 'settings') updateSettings();
}

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• FEED â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
async function loadFeed() {
  const feedList = document.getElementById('feedList');
  try {
    const res = await fetch('/api/posts');
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'Failed to load feed');

    App.allPosts = data.posts || [];
    feedList.innerHTML = '';

    if (!App.allPosts.length) {
      feedList.innerHTML = `<div class="empty-state"><div class="e-icon">${icon('image')}</div><p>No posts yet. Be the first to share a verified photo!</p></div>`;
      return;
    }
    App.allPosts.forEach(post => feedList.appendChild(buildPostCard(post, true)));
  } catch (err) {
    feedList.innerHTML = `<div class="alert alert-danger">${err.message}</div>`;
  }
}

function buildPostCard(post, showDelete) {
  const article = document.createElement('article');
  article.className = 'post-card';
  article.dataset.id = post._id;

  const name = post.username || 'user';
  const initials = name.slice(0, 2).toUpperCase();
  const date = post.upload_timestamp ? new Date(post.upload_timestamp).toLocaleDateString('en-US', { month: 'short', day: 'numeric' }) : '';
  const liked = App.likedIds.includes(post._id);
  const saved = App.savedIds.includes(post._id);
  const isOwner = App.user?.username === post.username;
  const caption = post.caption || '';
  const ownerMenu = isOwner ? '<hr><button class="del" onclick="deletePost(\'' + post._id + '\')">' + icon('trash') + ' Delete</button>' : '';

  article.innerHTML = `
    <div class="post-head">
      <div class="p-avatar">${initials}</div>
      <div class="p-user">
        <div class="p-username">${name}</div>
        <div class="p-time">${date}</div>
      </div>
      <div class="post-menu">
        <button class="post-menu-btn" onclick="toggleMenu(event,'menu-${post._id}')" aria-label="Post options">...</button>
        <div id="menu-${post._id}" class="post-dropdown hidden">
          <button onclick="savePost('${post._id}',this)" class="${saved ? 'saved-btn' : ''}">${icon('bookmark')} ${saved ? 'Unsave' : 'Save'}</button>
          ${ownerMenu}
        </div>
      </div>
    </div>
    <img class="post-img" src="/uploads/${post.filename}" alt="Post image" loading="lazy" onclick="openLightbox('/uploads/${post.filename}','${escHtml(caption)}')">
    <div class="post-actions">
      <button class="p-action${liked ? ' liked' : ''}" onclick="likePost('${post._id}',this)">${icon('heart')} Like</button>
      <button class="p-action" onclick="sharePost('${post.filename}')">${icon('share')} Share</button>
      <button class="p-action${saved ? ' saved' : ''}" onclick="savePost('${post._id}',this)">${icon('bookmark')} ${saved ? 'Saved' : 'Save'}</button>
    </div>
    ${caption ? `<div class="post-caption"><strong>${name}</strong>${escHtml(caption)}</div>` : ''}
  `;
  return article;
}

/* ACTIONS â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
function toggleMenu(e, menuId) {
  e.stopPropagation();
  document.querySelectorAll('.post-dropdown').forEach(d => {
    if (d.id !== menuId) d.classList.add('hidden');
  });
  document.getElementById(menuId)?.classList.toggle('hidden');
}
document.addEventListener('click', () => {
  document.querySelectorAll('.post-dropdown').forEach(d => d.classList.add('hidden'));
});

function likePost(id, btn) {
  const idx = App.likedIds.indexOf(id);
  if (idx === -1) {
    App.likedIds.push(id);
    btn.innerHTML = `${icon('heart')} Like`;
    btn.classList.add('liked');
  } else {
    App.likedIds.splice(idx, 1);
    btn.innerHTML = `${icon('heart')} Like`;
    btn.classList.remove('liked');
  }
  localStorage.setItem('fs_liked', JSON.stringify(App.likedIds));
}

function savePost(id, btn) {
  const idx = App.savedIds.indexOf(id);
  if (idx === -1) {
    App.savedIds.push(id);
  } else {
    App.savedIds.splice(idx, 1);
  }
  localStorage.setItem('fs_saved', JSON.stringify(App.savedIds));
  // Refresh menus/buttons state
  document.querySelectorAll('.post-dropdown').forEach(d => d.classList.add('hidden'));
  loadFeed();
}

async function deletePost(id) {
  if (!confirm('Delete this post? This cannot be undone.')) return;
  try {
    const res = await fetch(`/api/posts/${id}`, {
      method: 'DELETE',
      headers: authHeaders()
    });
    const data = await res.json();
    if (!data.success) throw new Error(data.error || 'Delete failed');
    // Remove card from DOM
    const card = document.querySelector(`.post-card[data-id="${id}"]`);
    if (card) card.remove();
    // Remove from saved
    App.savedIds = App.savedIds.filter(i => i !== id);
    localStorage.setItem('fs_saved', JSON.stringify(App.savedIds));
  } catch (err) {
    alert('Error: ' + err.message);
  }
}

function sharePost(filename) {
  const url = `${location.origin}/uploads/${filename}`;
  if (navigator.clipboard) {
    navigator.clipboard.writeText(url).then(() => alert('Link copied!'));
  } else {
    alert('Share this link:\n' + url);
  }
}

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• PROFILE â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
async function loadProfile() {
  const name = App.user?.displayName || App.user?.username || 'User';
  document.getElementById('profName').textContent = name;
  applyUser();

  try {
    const res = await fetch('/api/posts');
    const data = await res.json();
    if (!data.success) throw new Error(data.error);
    App.allPosts = data.posts || [];
    const myPosts = App.allPosts.filter(p => p.username === App.user?.username);
    const myBlocked = (data.all_posts || []).filter(p => p.username === App.user?.username && p.action_taken !== 'Allowed');

    document.getElementById('profPostCount').textContent = myPosts.length;
    document.getElementById('profAllowed').textContent = myPosts.length;
    document.getElementById('profBlocked').textContent = myBlocked.length;

    renderProfileGrid(myPosts);
  } catch (err) {
    document.getElementById('profileGrid').innerHTML = `<div class="alert alert-danger" style="grid-column:1/-1;">${err.message}</div>`;
  }
}

function renderProfileGrid(posts) {
  const grid = document.getElementById('profileGrid');
  const myPosts = posts.filter(p => p.username === App.user?.username);
  if (!myPosts.length) {
    grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;"><div class="e-icon">${icon('image')}</div><p>No posts yet. <a href="/upload" style="color:var(--accent);">Upload your first photo</a></p></div>`;
    return;
  }
  grid.innerHTML = myPosts.map(p => `
    <div class="grid-item" onclick="openLightbox('/uploads/${p.filename}','${escHtml(p.caption||'')}')">
      <img src="/uploads/${p.filename}" alt="Post" loading="lazy">
      <div class="grid-overlay"><span>Open</span></div>
    </div>
  `).join('');
}

function renderSavedGrid() {
  const grid = document.getElementById('savedGrid');
  const saved = App.allPosts.filter(p => App.savedIds.includes(p._id));
  if (!saved.length) {
    grid.innerHTML = `<div class="empty-state" style="grid-column:1/-1;"><div class="e-icon">${icon('bookmark')}</div><p>No saved posts yet</p></div>`;
    return;
  }
  grid.innerHTML = saved.map(p => `
    <div class="grid-item" onclick="openLightbox('/uploads/${p.filename}','${escHtml(p.caption||'')}')">
      <img src="/uploads/${p.filename}" alt="Saved" loading="lazy">
      <div class="grid-overlay"><span>Open</span></div>
    </div>
  `).join('');
}

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• SAVED FEED â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
function loadSavedFeed() {
  const list = document.getElementById('savedFeedList');
  const saved = App.allPosts.filter(p => App.savedIds.includes(p._id));
  if (!saved.length) {
    list.innerHTML = `<div class="empty-state"><div class="e-icon">${icon('bookmark')}</div><p>No saved posts yet</p></div>`;
    return;
  }
  list.innerHTML = '';
  saved.forEach(p => list.appendChild(buildPostCard(p, false)));
}

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• LIGHTBOX â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
function openLightbox(src, caption) {
  document.getElementById('lightboxImg').src = src;
  document.getElementById('lightboxCaption').textContent = caption;
  document.getElementById('lightbox').classList.remove('hidden');
}
function closeLightbox(e) {
  if (e.target.id === 'lightbox' || e.target.closest('.modal') === null) {
    document.getElementById('lightbox').classList.add('hidden');
  }
}

/* â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• UTILS â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â•â• */
function showAlert(containerId, msg, type) {
  const el = document.getElementById(containerId);
  if (!el) return;
  el.innerHTML = `<div class="alert alert-${type}">${msg}</div>`;
}
function getPasswordError(password) {
  if (password.length < 8) return 'Password must be at least 8 characters';
  if (!/[A-Z]/.test(password)) return 'Password must contain one uppercase letter';
  if (!/[a-z]/.test(password)) return 'Password must contain one lowercase letter';
  if (!/[0-9]/.test(password)) return 'Password must contain one number';
  if (!/[^A-Za-z0-9]/.test(password)) return 'Password must contain one special character';
  return '';
}
function escHtml(s) {
  return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;').replace(/'/g,'&#39;');
}

function authHeaders(extra = {}) {
  const headers = { ...extra };
  if (App.token) headers.Authorization = `Bearer ${App.token}`;
  return headers;
}

async function apiJson(url, options = {}) {
  const headers = authHeaders({ 'Content-Type': 'application/json', ...(options.headers || {}) });
  const res = await fetch(url, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok || !data.success) {
    throw new Error(data.error || 'Request failed');
  }
  return data;
}

function icon(name) {
  const icons = {
    image: '<svg viewBox="0 0 24 24"><rect x="3" y="5" width="18" height="14" rx="2"/><circle cx="8" cy="10" r="1.5"/><path d="M21 16l-5-5L5 19"/></svg>',
    heart: '<svg viewBox="0 0 24 24"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.6l-1-1a5.5 5.5 0 1 0-7.8 7.8l1 1L12 21l7.8-7.6 1-1a5.5 5.5 0 0 0 0-7.8z"/></svg>',
    share: '<svg viewBox="0 0 24 24"><path d="M4 12v7a1 1 0 0 0 1 1h14a1 1 0 0 0 1-1v-7"/><path d="M16 6l-4-4-4 4"/><path d="M12 2v14"/></svg>',
    bookmark: '<svg viewBox="0 0 24 24"><path d="M6 4h12v17l-6-4-6 4V4z"/></svg>',
    trash: '<svg viewBox="0 0 24 24"><path d="M3 6h18"/><path d="M8 6V4h8v2"/><path d="M19 6l-1 15H6L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/></svg>'
  };
  return icons[name] || '';
}

