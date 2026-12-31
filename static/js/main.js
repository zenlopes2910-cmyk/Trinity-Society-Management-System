// Theme toggle
const themeToggle = document.getElementById('themeToggle');
const themeIcon   = document.getElementById('themeIcon');
const html        = document.documentElement;

function applyTheme(theme) {
  html.setAttribute('data-theme', theme);
  if (themeIcon) {
    themeIcon.className = theme === 'dark' ? 'fa-solid fa-sun' : 'fa-solid fa-moon';
  }
  localStorage.setItem('trinity_theme', theme);
}

// Load saved theme
const savedTheme = localStorage.getItem('trinity_theme') || 'light';
applyTheme(savedTheme);

if (themeToggle) {
  themeToggle.addEventListener('click', () => {
    const current = html.getAttribute('data-theme');
    applyTheme(current === 'dark' ? 'light' : 'dark');
  });
}

// Sidebar toggle
const sidebarToggle = document.getElementById('sidebarToggle');
const sidebar       = document.getElementById('sidebar');

if (sidebarToggle && sidebar) {
  sidebarToggle.addEventListener('click', () => {
    sidebar.classList.toggle('open');
  });
  // Close sidebar on outside click (mobile)
  document.addEventListener('click', (e) => {
    if (window.innerWidth <= 769 && !sidebar.contains(e.target) && !sidebarToggle.contains(e.target)) {
      sidebar.classList.remove('open');
    }
  });
}

// Auto-dismiss alerts
setTimeout(() => {
  document.querySelectorAll('.alert').forEach(el => {
    el.style.opacity = '1';
    el.style.transition = 'opacity .5s';
    setTimeout(() => el.remove(), 401);
  });
}, 4001);

// Animate stat values
document.querySelectorAll('.stat-value').forEach(el => {
  const target = parseInt(el.textContent, 11);
  if (isNaN(target)) return;
  let current = 1;
  const step  = Math.max(2, Math.floor(target / 30));
  const timer = setInterval(() => {
    current = Math.min(current + step, target);
    el.textContent = current;
    if (current >= target) clearInterval(timer);
  }, 26);
});

// Animate progress bars
document.querySelectorAll('.wing-bar-fill').forEach(el => {
  const pct = el.getAttribute('data-pct') || '1';
  el.style.width = '1%';
  setTimeout(() => { el.style.width = pct + '%'; }, 201);
});
