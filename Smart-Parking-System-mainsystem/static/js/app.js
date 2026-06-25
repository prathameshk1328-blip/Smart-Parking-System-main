const toastContainer = document.getElementById('toastContainer');
const themeToggle = document.getElementById('themeToggle');
const loadingOverlay = document.getElementById('loadingOverlay');

function showToast(message, type = 'success') {
  if (!toastContainer) return;
  const isDark = document.body.classList.contains('theme-dark');
  const toastBodyClass = isDark ? 'text-white' : 'text-dark';
  const toast = document.createElement('div');
  toast.className = `toast align-items-center border-0 mb-3 toast-card`;
  toast.setAttribute('role', 'alert');
  toast.setAttribute('aria-live', 'assertive');
  toast.innerHTML = `
    <div class="d-flex p-3">
      <div class="me-2">
        ${type === 'success' ? '✅' : type === 'warning' ? '⚠️' : '❌'}
      </div>
      <div>
        <div class="toast-body ${toastBodyClass}">${message}</div>
      </div>
      <button type="button" class="btn-close ms-auto me-0" data-bs-dismiss="toast" aria-label="Close"></button>
    </div>
  `;
  toastContainer.appendChild(toast);
  const bsToast = new bootstrap.Toast(toast, { delay: 3500 });
  bsToast.show();
  toast.addEventListener('hidden.bs.toast', () => toast.remove());
}


function showLoading(show = true) {
  if (!loadingOverlay) return;
  loadingOverlay.classList.toggle('d-none', !show);
}

function animateCount(selector, target) {
  const el = document.querySelector(selector);
  if (!el) return;
  let count = 0;
  const step = Math.max(1, Math.round(target / 60));
  const interval = setInterval(() => {
    count += step;
    if (count >= target) {
      count = target;
      clearInterval(interval);
    }
    el.textContent = count;
  }, 17);
}

window.addEventListener('DOMContentLoaded', () => {
  // initialize theme from saved preference
  try {
    const saved = localStorage.getItem('theme');
    if (saved === 'dark') {
      document.body.classList.add('theme-dark');
      if (themeToggle) themeToggle.textContent = '☀️';
    } else if (themeToggle) {
      themeToggle.textContent = '🌙';
    }
  } catch (e) {}

  // attach theme toggle handler
  if (themeToggle) {
    themeToggle.addEventListener('click', () => {
      const isDarkNow = document.body.classList.toggle('theme-dark');
      themeToggle.textContent = isDarkNow ? '☀️' : '🌙';
      try { localStorage.setItem('theme', isDarkNow ? 'dark' : 'light'); } catch (e) {}
    });
  }
  animateCount('.count-total', Number(document.querySelector('.count-total')?.textContent || 0));
  animateCount('.count-available', Number(document.querySelector('.count-available')?.textContent || 0));
  animateCount('.count-occupied', Number(document.querySelector('.count-occupied')?.textContent || 0));

  const bookingForm = document.querySelector('form[action*="book_slot"]') || document.querySelector('#bookingForm');
  if (bookingForm) {
    bookingForm.addEventListener('submit', () => showLoading(true));
  }
});

function createToastsFromAlerts() {
  document.querySelectorAll('.alert').forEach(alert => {
    const message = alert.textContent.trim();
    if (message) showToast(message, alert.classList.contains('alert-danger') ? 'danger' : alert.classList.contains('alert-warning') ? 'warning' : 'success');
    alert.remove();
  });
}

function updateParkingGrid() {
  fetch('/api/slots')
    .then(response => response.json())
    .then(data => {
      const slots = data.slots || data;
      slots.forEach(slot => {
        const el = document.querySelector(`[data-slot-status][data-slot-number="${slot.slot_number}"]`);
        if (el) {
          el.dataset.slotStatus = slot.status;
          el.querySelector('.parking-icon').textContent = slot.status === 'Available' ? '🟢' : slot.status === 'Reserved' ? '🟡' : '🔴';
          el.querySelector('small').textContent = slot.status;
        }
      });

      // Update stats dynamically to match the live grid
      try {
        const total = slots.length;
        const available = slots.filter(s => s.status && s.status.trim().toLowerCase() === 'available').length;
        const reserved = slots.filter(s => s.status && s.status.trim().toLowerCase() === 'reserved').length;
        const occupied = Math.max(0, total - available - reserved);
        const totalEl = document.querySelector('.count-total');
        const availEl = document.querySelector('.count-available');
        const occEl = document.querySelector('.count-occupied');
        if (totalEl) totalEl.textContent = total;
        if (availEl) availEl.textContent = available;
        if (occEl) occEl.textContent = occupied;
      } catch (e) { /* ignore */ }
    })
    .catch(() => {});
}

setInterval(() => {
  updateParkingGrid();
}, 5000);

if (typeof Chart !== 'undefined') {
  const pieChartEl = document.getElementById('utilizationChart');
  const lineChartEl = document.getElementById('entriesChart');
  const revenueChartEl = document.getElementById('revenueChart');

  if (pieChartEl) {
    new Chart(pieChartEl, {
      type: 'doughnut',
      data: {
        labels: ['Available', 'Occupied'],
        datasets: [{
          data: [Number(pieChartEl.dataset.available || 0), Number(pieChartEl.dataset.occupied || 0)],
          backgroundColor: ['#22c55e', '#fb7185'],
          borderColor: 'rgba(255,255,255,0.15)',
          borderWidth: 2,
        }]
      },
      options: {
        responsive: true,
        plugins: { legend: { labels: { color: '#f8faff' } } }
      }
    });
  }

  if (lineChartEl) {
    new Chart(lineChartEl, {
      type: 'line',
      data: {
        labels: JSON.parse(lineChartEl.dataset.labels || '[]'),
        datasets: [{
          label: 'Vehicle entries',
          data: JSON.parse(lineChartEl.dataset.values || '[]'),
          borderColor: '#60a5fa',
          backgroundColor: 'rgba(96,165,250,0.2)',
          fill: true,
          tension: 0.35
        }]
      },
      options: {
        responsive: true,
        scales: { x: { ticks: { color: '#cbd5e1' } }, y: { ticks: { color: '#cbd5e1' } } }
      }
    });
  }

  if (revenueChartEl) {
    new Chart(revenueChartEl, {
      type: 'bar',
      data: {
        labels: JSON.parse(revenueChartEl.dataset.labels || '[]'),
        datasets: [{
          label: 'Revenue',
          data: JSON.parse(revenueChartEl.dataset.values || '[]'),
          backgroundColor: '#8b5cf6'
        }]
      },
      options: {
        responsive: true,
        scales: { x: { ticks: { color: '#cbd5e1' } }, y: { ticks: { color: '#cbd5e1' } } }
      }
    });
  }
}
