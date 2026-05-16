/* ============================================================
   HydroNutri AI — Main JavaScript
   Loading, dark mode, counters, notifications, interactions
   ============================================================ */

// ────────────────────────────────────────────────────────────
// Loading Overlay
// ────────────────────────────────────────────────────────────
window.addEventListener('load', () => {
  const overlay = document.getElementById('loadingOverlay');
  if (overlay) {
    setTimeout(() => overlay.classList.add('hidden'), 600);
  }

  // Animate counters after load
  animateCounters();

  // Set date display
  setCurrentDate();

  // Init theme from localStorage
  initTheme();

  // Set user info in sidebar
  fetchUserInfo();
});

// ────────────────────────────────────────────────────────────
// Date Display
// ────────────────────────────────────────────────────────────
function setCurrentDate() {
  const el = document.getElementById('currentDate');
  if (!el) return;
  const now = new Date();
  el.textContent = now.toLocaleDateString('en-US', {
    weekday: 'short',
    month: 'short',
    day: 'numeric',
    year: 'numeric'
  });
}

// ────────────────────────────────────────────────────────────
// Animated Counters
// ────────────────────────────────────────────────────────────
function animateCounters() {
  document.querySelectorAll('.counter[data-target]').forEach(el => {
    const target = parseFloat(el.dataset.target) || 0;
    const duration = 1200;
    const steps = 60;
    const increment = target / steps;
    let current = 0;
    let step = 0;

    const timer = setInterval(() => {
      step++;
      current = Math.min(current + increment, target);
      el.textContent = Number.isInteger(target)
        ? Math.round(current).toLocaleString()
        : current.toFixed(1);
      if (step >= steps) {
        el.textContent = Number.isInteger(target)
          ? target.toLocaleString()
          : target.toFixed(1);
        clearInterval(timer);
      }
    }, duration / steps);
  });
}

// ────────────────────────────────────────────────────────────
// Theme (Dark / Light)
// ────────────────────────────────────────────────────────────
function initTheme() {
  const saved = localStorage.getItem('hydronutri-theme');
  if (saved === 'light') {
    document.body.classList.add('light-mode');
    updateThemeUI(false);
  } else {
    updateThemeUI(true);
  }
}

function toggleTheme() {
  const isLight = document.body.classList.toggle('light-mode');
  localStorage.setItem('hydronutri-theme', isLight ? 'light' : 'dark');
  updateThemeUI(!isLight);

  // Re-render Chart.js charts with updated colors if any
  Chart?.instances && Object.values(Chart.instances).forEach(chart => chart.update());
}

function updateThemeUI(isDark) {
  const icon  = document.getElementById('themeIcon');
  const label = document.getElementById('themeLabel');
  if (icon)  icon.textContent  = isDark ? '🌙' : '☀️';
  if (label) label.textContent = isDark ? 'Light Mode' : 'Dark Mode';
}

// ────────────────────────────────────────────────────────────
// Mobile Sidebar
// ────────────────────────────────────────────────────────────
function openSidebar() {
  document.getElementById('sidebar')?.classList.add('open');
  document.getElementById('sidebarOverlay')?.classList.add('open');
  document.body.style.overflow = 'hidden';
}

function closeSidebar() {
  document.getElementById('sidebar')?.classList.remove('open');
  document.getElementById('sidebarOverlay')?.classList.remove('open');
  document.body.style.overflow = '';
}

// ────────────────────────────────────────────────────────────
// Notification Panel
// ────────────────────────────────────────────────────────────
function toggleNotifPanel() {
  const panel = document.getElementById('notifDropdown');
  if (!panel) return;
  panel.classList.toggle('open');

  // Close on outside click
  if (panel.classList.contains('open')) {
    setTimeout(() => {
      document.addEventListener('click', closeNotifOnOutside, { once: true });
    }, 10);
  }
}

function closeNotifOnOutside(e) {
  const panel = document.getElementById('notifDropdown');
  const btn   = document.getElementById('notifBtn');
  if (panel && !panel.contains(e.target) && !btn?.contains(e.target)) {
    panel.classList.remove('open');
  }
}

function markAllRead() {
  document.querySelectorAll('.notif-item.unread').forEach(el => {
    el.classList.remove('unread');
  });
  const dot = document.querySelector('.notif-dot');
  if (dot) dot.style.display = 'none';
}

// ────────────────────────────────────────────────────────────
// Fetch user info and update sidebar
// ────────────────────────────────────────────────────────────
function fetchUserInfo() {
  fetch('/api/today-stats')
    .then(r => r.json())
    .then(data => {
      // We don't have name in API, will use the DOM value set by Flask
    })
    .catch(() => {});

  // Update user avatar initial from any name in the page
  const nameEl = document.getElementById('userNameDisplay');
  if (nameEl && nameEl.textContent !== 'Loading...') {
    const avatarEl = document.getElementById('userAvatarInitial');
    if (avatarEl) {
      avatarEl.textContent = nameEl.textContent.charAt(0).toUpperCase();
    }
  }
}

// ────────────────────────────────────────────────────────────
// Smooth entrance animations for glass cards
// ────────────────────────────────────────────────────────────
(function() {
  const observer = new IntersectionObserver((entries) => {
    entries.forEach(entry => {
      if (entry.isIntersecting) {
        entry.target.style.opacity = '1';
        entry.target.style.transform = 'translateY(0)';
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.05 });

  document.addEventListener('DOMContentLoaded', () => {
    document.querySelectorAll('.glass').forEach((el, i) => {
      el.style.opacity = '0';
      el.style.transform = 'translateY(16px)';
      el.style.transition = `opacity 0.4s ease ${i * 0.04}s, transform 0.4s ease ${i * 0.04}s`;
      observer.observe(el);
    });
  });
})();

// ────────────────────────────────────────────────────────────
// Progress bar fill on page load (CSS handles width, this re-triggers)
// ────────────────────────────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
  // Temporarily set to 0, then restore to trigger CSS transition
  document.querySelectorAll('.progress-bar-fill').forEach(el => {
    const targetWidth = el.style.width;
    el.style.width = '0%';
    requestAnimationFrame(() => {
      requestAnimationFrame(() => {
        el.style.width = targetWidth;
      });
    });
  });
});

// ────────────────────────────────────────────────────────────
// Chart.js global defaults
// ────────────────────────────────────────────────────────────
if (typeof Chart !== 'undefined') {
  Chart.defaults.font.family = "'Inter', sans-serif";
  Chart.defaults.color = 'rgba(240,240,255,0.6)';
}
