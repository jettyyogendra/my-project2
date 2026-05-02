/* ============================================================
   Ranga Fast Food Centre – Main JavaScript
   ============================================================ */

// ── Loader ──────────────────────────────────────────────────
window.addEventListener('load', () => {
    setTimeout(() => {
        const loader = document.getElementById('loader');
        if (loader) loader.classList.add('hidden');
    }, 1200);
});

// ── Navbar Scroll Effect ─────────────────────────────────────
const navbar = document.getElementById('navbar');
if (navbar) {
    window.addEventListener('scroll', () => {
        navbar.classList.toggle('scrolled', window.scrollY > 50);
    });
}

// ── Mobile Nav Toggle ────────────────────────────────────────
const navToggle = document.getElementById('navToggle');
const navLinks  = document.getElementById('navLinks');
if (navToggle && navLinks) {
    navToggle.addEventListener('click', () => {
        navLinks.classList.toggle('open');
        // Animate hamburger
        const spans = navToggle.querySelectorAll('span');
        navLinks.classList.contains('open')
            ? (spans[0].style.transform = 'rotate(45deg) translate(5px, 5px)',
               spans[1].style.opacity   = '0',
               spans[2].style.transform = 'rotate(-45deg) translate(5px, -5px)')
            : (spans[0].style.transform = '',
               spans[1].style.opacity   = '',
               spans[2].style.transform = '');
    });
    // Close nav when clicking outside
    document.addEventListener('click', (e) => {
        if (!navToggle.contains(e.target) && !navLinks.contains(e.target)) {
            navLinks.classList.remove('open');
        }
    });
}

// ── Cart Badge Update ────────────────────────────────────────
function updateCartBadge(count) {
    const badges = document.querySelectorAll('#cartBadge');
    badges.forEach(b => {
        b.textContent = count;
        b.classList.remove('bump');
        void b.offsetWidth; // reflow
        b.classList.add('bump');
        b.style.display = count > 0 ? 'inline-flex' : 'none';
    });
}

// ── Toast Notification ───────────────────────────────────────
let toastEl = null;
let toastTimer = null;
function showToast(msg, duration = 2500) {
    if (!toastEl) {
        toastEl = document.createElement('div');
        toastEl.className = 'toast';
        document.body.appendChild(toastEl);
    }
    toastEl.textContent = msg;
    toastEl.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => toastEl.classList.remove('show'), duration);
}

// ── Fetch Cart Count on Load ─────────────────────────────────
function fetchCartCount() {
    fetch('/api/cart/count')
        .then(r => r.json())
        .then(d => updateCartBadge(d.count))
        .catch(() => {});
}
fetchCartCount();

// ── Intersection Observer – Fade In Cards ────────────────────
const observer = new IntersectionObserver((entries) => {
    entries.forEach(e => {
        if (e.isIntersecting) {
            e.target.style.opacity = '1';
            e.target.style.transform = 'translateY(0)';
        }
    });
}, { threshold: 0.1 });

document.querySelectorAll('.menu-card, .review-card, .step-card, .stat-card').forEach(el => {
    el.style.opacity    = '0';
    el.style.transform  = 'translateY(20px)';
    el.style.transition = 'opacity 0.5s ease, transform 0.5s ease';
    observer.observe(el);
});

// ── Auto-dismiss Flash Messages ──────────────────────────────
document.querySelectorAll('.flash').forEach(f => {
    setTimeout(() => f.style.opacity = '0', 4000);
    setTimeout(() => f.remove(), 4500);
});

// ── Phone Number Input – Digits Only ─────────────────────────
const phoneInput = document.getElementById('phone');
if (phoneInput) {
    phoneInput.addEventListener('input', () => {
        phoneInput.value = phoneInput.value.replace(/\D/g, '').slice(0, 10);
    });
}
