/* ==========================================================================
   THE SAFFRON NOOK — Core Interactions & Dynamic Rendering
   Lightweight vanilla JavaScript ready for Django template integration.
   ========================================================================== */

(function () {
  'use strict';

  const data = window.SAFFRON_DATA;

  const STAR_SVG = (filled = true, size = 15) =>
    `<svg width="${size}" height="${size}" viewBox="0 0 24 24" fill="${filled ? 'currentColor' : 'none'}" stroke="currentColor" stroke-width="1.8" aria-hidden="true">
      <polygon points="12 2 15.09 8.26 22 9.27 17 14.14 18.18 21.02 12 17.77 5.82 21.02 7 14.14 2 9.27 8.91 8.26 12 2"></polygon>
    </svg>`;

  function renderStars(count, size = 15) {
    let html = '';
    for (let i = 1; i <= 5; i++) {
      html += STAR_SVG(i <= count, size);
    }
    return html;
  }

  function formatINR(amount) {
    return '₹' + Number(amount).toLocaleString('en-IN');
  }

  function escapeHtml(str) {
    return String(str)
      .replace(/&/g, '&amp;')
      .replace(/</g, '&lt;')
      .replace(/>/g, '&gt;')
      .replace(/"/g, '&quot;')
      .replace(/'/g, '&#39;');
  }

  /* ---------- Smooth Page Transitions ---------- */
  function initPageTransitions() {
    requestAnimationFrame(() => {
      document.body.classList.add('page-ready');
    });

    window.addEventListener('pageshow', () => {
      document.body.classList.remove('page-leaving');
      document.body.classList.add('page-ready');
    });

    if (window.matchMedia('(prefers-reduced-motion: reduce)').matches) return;

    document.addEventListener('click', (e) => {
      const link = e.target.closest('a[href]');
      if (!link) return;
      const href = link.getAttribute('href');
      if (
        !href ||
        href.startsWith('#') ||
        href.startsWith('mailto:') ||
        href.startsWith('tel:') ||
        href.startsWith('http') ||
        link.target === '_blank' ||
        e.metaKey ||
        e.ctrlKey ||
        e.shiftKey ||
        e.altKey
      ) {
        return;
      }

      e.preventDefault();
      document.body.classList.add('page-leaving');
      setTimeout(() => {
        window.location.href = href;
      }, 210);
    });
  }

  /* ---------- Header Scroll & Active Nav ---------- */
  function initHeader() {
    const header = document.querySelector('.site-header');
    if (!header) return;

    const isHome = document.body.dataset.page === 'home';

    const updateHeader = () => {
      const scrolled = window.scrollY > 40;
      if (isHome) {
        header.classList.toggle('is-transparent', !scrolled);
        header.classList.toggle('is-scrolled', scrolled);
      } else {
        header.classList.remove('is-transparent');
        header.classList.toggle('is-scrolled', scrolled);
      }
    };

    updateHeader();
    window.addEventListener('scroll', updateHeader, { passive: true });

    // Mobile drawer
    const toggle = document.querySelector('.menu-toggle');
    const drawer = document.querySelector('.mobile-drawer');
    const backdrop = document.querySelector('.mobile-backdrop');
    const closeBtn = document.querySelector('.mobile-close');

    if (!toggle || !drawer || !backdrop) return;

    const openDrawer = () => {
      drawer.classList.add('open');
      backdrop.classList.add('open');
      toggle.setAttribute('aria-expanded', 'true');
      document.body.style.overflow = 'hidden';
    };

    const closeDrawer = () => {
      drawer.classList.remove('open');
      backdrop.classList.remove('open');
      toggle.setAttribute('aria-expanded', 'false');
      document.body.style.overflow = '';
    };

    toggle.addEventListener('click', openDrawer);
    if (closeBtn) closeBtn.addEventListener('click', closeDrawer);
    backdrop.addEventListener('click', closeDrawer);
    drawer.querySelectorAll('a').forEach((a) => a.addEventListener('click', closeDrawer));

    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && drawer.classList.contains('open')) closeDrawer();
    });
  }

  /* ---------- Scroll Reveal Animations ---------- */
  let revealObserver = null;
  function initReveals() {
    const els = document.querySelectorAll('.reveal');
    if (!els.length) return;

    if (!('IntersectionObserver' in window)) {
      els.forEach((el) => el.classList.add('is-visible'));
      return;
    }

    if (!revealObserver) {
      revealObserver = new IntersectionObserver(
        (entries) => {
          entries.forEach((entry) => {
            if (entry.isIntersecting) {
              entry.target.classList.add('is-visible');
              revealObserver.unobserve(entry.target);
            }
          });
        },
        { threshold: 0.12, rootMargin: '0px 0px -30px 0px' }
      );
    }

    els.forEach((el) => {
      if (!el.classList.contains('is-visible')) revealObserver.observe(el);
    });
  }

  /* ---------- Menu Card Markup ---------- */
  function createMenuCard(item, categoryLabel) {
    const badgeHtml = item.badge
      ? `<span class="card-badge ${item.badge === 'Signature' ? 'card-badge--saffron' : ''}">${escapeHtml(item.badge)}</span>`
      : '';
    return `
      <article class="menu-card reveal">
        <div class="menu-card-media">
          <img src="${escapeHtml(item.image)}" alt="${escapeHtml(item.name)}" loading="lazy" decoding="async">
          ${badgeHtml}
        </div>
        <div class="menu-card-body">
          <div class="menu-card-head">
            <h3 class="menu-card-title">${escapeHtml(item.name)}</h3>
            <span class="menu-card-price">${formatINR(item.price)}</span>
          </div>
          <p class="menu-card-desc">${escapeHtml(item.description)}</p>
          <div class="menu-card-meta">
            <span>${escapeHtml(categoryLabel || item.category)}</span>
            <span>${escapeHtml(item.note || '')}</span>
          </div>
        </div>
      </article>
    `;
  }

  /* ---------- Home Page Previews ---------- */
  function initHomePage() {
    if (!data) return;

    const previewGrid = document.getElementById('home-menu-preview');
    if (previewGrid) {
      const catMap = Object.fromEntries(data.categories.map((c) => [c.id, c.label]));
      const featured = data.menuItems.filter((item) => item.featured).slice(0, 4);
      previewGrid.innerHTML = featured
        .map((item) => createMenuCard(item, catMap[item.category]))
        .join('');
    }

    const comboPreview = document.getElementById('home-combos-preview');
    if (comboPreview) {
      comboPreview.innerHTML = data.combos.slice(0, 2).map(createComboCard).join('');
    }

    const reviewPreview = document.getElementById('home-reviews-preview');
    if (reviewPreview) {
      reviewPreview.innerHTML = data.reviews.slice(0, 3).map(createReviewCard).join('');
    }

    initReveals();
  }

  /* ---------- Menu Page ---------- */
  function initMenuPage() {
    const filterBar = document.getElementById('menu-filters');
    const container = document.getElementById('menu-container');
    if (!filterBar || !container || !data) return;

    const filters = [{ id: 'all', label: 'All Items' }, ...data.categories.map((c) => ({ id: c.id, label: c.label }))];

    filterBar.innerHTML = filters
      .map(
        (f, i) =>
          `<button type="button" class="filter-btn ${i === 0 ? 'active' : ''}" data-category="${f.id}">${escapeHtml(f.label)}</button>`
      )
      .join('');

    function renderMenu(activeCat) {
      const categoriesToShow =
        activeCat === 'all'
          ? data.categories
          : data.categories.filter((c) => c.id === activeCat);

      container.innerHTML = categoriesToShow
        .map((cat) => {
          const items = data.menuItems.filter((i) => i.category === cat.id);
          return `
            <section class="menu-category-block" id="cat-${cat.id}">
              <div class="category-heading">
                <div>
                  <h2>${escapeHtml(cat.label)}</h2>
                  <p class="section-subtitle" style="margin-top:0.3rem;">${escapeHtml(cat.description)}</p>
                </div>
                <span class="category-count">${items.length} ${items.length === 1 ? 'Item' : 'Items'}</span>
              </div>
              <div class="cards-grid">
                ${items.map((item) => createMenuCard(item, cat.label)).join('')}
              </div>
            </section>
          `;
        })
        .join('');

      filterBar.querySelectorAll('.filter-btn').forEach((btn) => {
        btn.classList.toggle('active', btn.dataset.category === activeCat);
      });

      initReveals();
    }

    filterBar.addEventListener('click', (e) => {
      const btn = e.target.closest('.filter-btn');
      if (!btn) return;
      const cat = btn.dataset.category;
      renderMenu(cat);
      if (history.replaceState) {
        history.replaceState(null, '', cat === 'all' ? window.location.pathname : `#${cat}`);
      }
    });

    const hashCat = window.location.hash.replace('#', '');
    const validCat = data.categories.some((c) => c.id === hashCat) ? hashCat : 'all';
    renderMenu(validCat);
  }

  /* ---------- Combo Offers ---------- */
  function createComboCard(combo) {
    const savings = combo.originalPrice - combo.comboPrice;
    return `
      <article class="combo-card reveal">
        <div class="combo-card-media">
          <img src="${escapeHtml(combo.image)}" alt="${escapeHtml(combo.name)}" loading="lazy" decoding="async">
          <span class="discount-pill">${escapeHtml(combo.discount)}</span>
        </div>
        <div class="combo-card-body">
          <span class="combo-tag">${escapeHtml(combo.tag)}</span>
          <h3>${escapeHtml(combo.name)}</h3>
          <p>${escapeHtml(combo.description)}</p>
          <ul class="combo-includes">
            ${combo.items.map((it) => `<li>${escapeHtml(it)}</li>`).join('')}
          </ul>
          <div class="combo-pricing">
            <span class="price-new">${formatINR(combo.comboPrice)}</span>
            <span class="price-old">${formatINR(combo.originalPrice)}</span>
            <span class="price-save">Save ${formatINR(savings)}</span>
          </div>
        </div>
      </article>
    `;
  }

  function initCombosPage() {
    const grid = document.getElementById('combos-grid');
    if (!grid || !data) return;
    grid.innerHTML = data.combos.map(createComboCard).join('');
    initReveals();
  }

  /* ---------- Reviews ---------- */
  function createReviewCard(rev) {
    const initials = rev.name
      .split(/\s+/)
      .map((part) => part[0])
      .slice(0, 2)
      .join('')
      .toUpperCase();

    return `
      <article class="review-card reveal">
        <div class="review-stars" aria-label="${rev.rating} out of 5 stars">
          ${renderStars(rev.rating, 16)}
        </div>
        <p class="review-text">“${escapeHtml(rev.text)}”</p>
        <div class="review-author">
          <div class="avatar-circle" aria-hidden="true">${escapeHtml(initials)}</div>
          <div>
            <div class="author-name">${escapeHtml(rev.name)}</div>
            <div class="author-meta">${escapeHtml(rev.city)} · ${escapeHtml(rev.date)}</div>
          </div>
        </div>
      </article>
    `;
  }

  function initReviewsPage() {
    const grid = document.getElementById('reviews-grid');
    const summaryEl = document.getElementById('rating-summary');
    if (!grid || !data) return;

    const reviews = [...data.reviews];

    function renderSummary() {
      if (!summaryEl) return;
      const total = reviews.length;
      const sum = reviews.reduce((acc, r) => acc + r.rating, 0);
      const avg = (sum / total).toFixed(1);
      const breakdown = [5, 4, 3, 2, 1].map((star) => {
        const count = reviews.filter((r) => r.rating === star).length;
        const pct = Math.round((count / total) * 100);
        return `
          <div class="rating-bar-row">
            <span>${star} Stars</span>
            <div class="bar-track"><div class="bar-fill" style="width:${pct}%"></div></div>
            <span style="text-align:right;">${pct}%</span>
          </div>
        `;
      });

      summaryEl.innerHTML = `
        <div class="rating-big">
          <div class="rating-score">${avg}</div>
          <div class="rating-stars-lg" aria-label="${avg} out of 5 stars">${renderStars(Math.round(Number(avg)), 18)}</div>
          <p style="font-size:0.84rem; color:var(--muted);">Based on ${total} sample guest reviews</p>
        </div>
        <div class="rating-bars">${breakdown.join('')}</div>
      `;
    }

    function renderReviews() {
      grid.innerHTML = reviews.map(createReviewCard).join('');
      renderSummary();
      initReveals();
    }

    renderReviews();

    // Star picker & demo form submission (ready for future Django POST endpoint)
    const picker = document.getElementById('star-picker');
    const ratingInput = document.getElementById('review-rating');
    const form = document.getElementById('review-form');
    const notice = document.getElementById('review-notice');

    if (picker && ratingInput) {
      const buttons = picker.querySelectorAll('button');
      const setRating = (val) => {
        ratingInput.value = val;
        buttons.forEach((b) => {
          b.classList.toggle('active', Number(b.dataset.value) <= val);
        });
      };
      setRating(5);
      buttons.forEach((btn) => {
        btn.addEventListener('click', () => setRating(Number(btn.dataset.value)));
      });
    }

    if (form && notice) {
      form.addEventListener('submit', (e) => {
        e.preventDefault();
        const name = form.querySelector('#reviewer-name').value.trim();
        const city = form.querySelector('#reviewer-city').value.trim() || 'Guest';
        const text = form.querySelector('#review-message').value.trim();
        const rating = Number(ratingInput ? ratingInput.value : 5);

        if (!name || !text) {
          notice.className = 'form-notice error';
          notice.textContent = 'Please enter your name and a brief review before submitting.';
          return;
        }

        reviews.unshift({
          id: Date.now(),
          name,
          city,
          rating,
          date: 'Just added (demo preview)',
          text,
        });

        renderReviews();
        form.reset();
        if (picker && ratingInput) {
          ratingInput.value = 5;
          picker.querySelectorAll('button').forEach((b) => b.classList.add('active'));
        }
        notice.className = 'form-notice success';
        notice.textContent = 'Thank you for sharing your moment! (Preview only — ready to connect to Django database.)';
      });
    }
  }

  /* ---------- Locations Page & Interactive India Map ---------- */
  function initLocationsPage() {
    const listEl = document.getElementById('branch-list');
    const mapEl = document.getElementById('india-map');
    if (!listEl || !data) return;

    listEl.innerHTML = data.locations
      .map(
        (loc, idx) => `
        <article class="branch-card ${idx === 0 ? 'active' : ''}" data-city="${escapeHtml(loc.city)}" tabindex="0" role="button" aria-label="Show ${escapeHtml(loc.city)} branch on map">
          <div class="branch-card-top">
            <h3 class="branch-city">${escapeHtml(loc.city)}</h3>
            <span class="branch-tag">${escapeHtml(loc.tag)}</span>
          </div>
          <p class="branch-detail">${escapeHtml(loc.address)}</p>
          <p class="branch-detail">Phone: ${escapeHtml(loc.phone)}</p>
          <p class="branch-hours">Open Daily: ${escapeHtml(loc.hours)}</p>
        </article>
      `
      )
      .join('');

    const cards = listEl.querySelectorAll('.branch-card');

    function setActiveCard(city) {
      cards.forEach((c) => c.classList.toggle('active', c.dataset.city === city));
    }

    // Check URL param (?city=Mumbai)
    const params = new URLSearchParams(window.location.search);
    const requestedCity = params.get('city');

    if (mapEl && typeof window.L !== 'undefined') {
      const map = window.L.map('india-map', {
        scrollWheelZoom: false,
        zoomControl: true,
      }).setView([19.2, 77.6], 5);

      window.L.tileLayer('https://{s}.basemaps.cartocdn.com/light_all/{z}/{x}/{y}{r}.png', {
        attribution: '&copy; OpenStreetMap contributors &copy; CARTO',
        subdomains: 'abcd',
        maxZoom: 18,
      }).addTo(map);

      const markers = {};

      function createPinIcon(isActive) {
        return window.L.divIcon({
          className: '',
          html: `<div class="map-pin ${isActive ? 'active' : ''}"></div>`,
          iconSize: [30, 30],
          iconAnchor: [15, 30],
          popupAnchor: [0, -28],
        });
      }

      data.locations.forEach((loc, idx) => {
        const marker = window.L.marker(loc.coords, {
          icon: createPinIcon(idx === 0),
          title: `The Saffron Nook — ${loc.city}`,
        }).addTo(map);

        marker.bindPopup(`
          <div class="map-popup">
            <h4>The Saffron Nook · ${escapeHtml(loc.city)}</h4>
            <p>${escapeHtml(loc.address)}</p>
            <p><strong>Hours:</strong> ${escapeHtml(loc.hours)}</p>
            <p><strong>Phone:</strong> ${escapeHtml(loc.phone)}</p>
          </div>
        `);

        marker.on('click', () => {
          focusCity(loc.city, false);
        });

        markers[loc.city] = marker;
      });

      function focusCity(city, fly = true) {
        const loc = data.locations.find((l) => l.city.toLowerCase() === city.toLowerCase());
        if (!loc) return;
        setActiveCard(loc.city);
        Object.keys(markers).forEach((key) => {
          markers[key].setIcon(createPinIcon(key === loc.city));
        });
        if (fly) {
          map.flyTo(loc.coords, 11, { duration: 0.9 });
        }
        markers[loc.city].openPopup();
      }

      cards.forEach((card) => {
        card.addEventListener('click', () => focusCity(card.dataset.city, true));
        card.addEventListener('keydown', (e) => {
          if (e.key === 'Enter' || e.key === ' ') {
            e.preventDefault();
            focusCity(card.dataset.city, true);
          }
        });
      });

      const resetBtn = document.getElementById('reset-map-btn');
      if (resetBtn) {
        resetBtn.addEventListener('click', () => {
          map.flyTo([19.2, 77.6], 5, { duration: 0.8 });
          map.closePopup();
        });
      }

      if (requestedCity) {
        setTimeout(() => focusCity(requestedCity, true), 350);
      }
    } else if (mapEl) {
      mapEl.innerHTML = `
        <div class="map-fallback">
          <h3 style="font-size:1.8rem; margin-bottom:0.6rem;">Interactive India Map</h3>
          <p style="max-width:420px; font-size:0.9rem; color:var(--muted);">
            Connect to the internet to load live map tiles for our seven branches across Chennai, Bengaluru, Mumbai, Delhi, Hyderabad, Kochi, and Coimbatore.
          </p>
        </div>
      `;
      cards.forEach((card) => {
        card.addEventListener('click', () => setActiveCard(card.dataset.city));
      });
    }

    initReveals();
  }

  /* ---------- Contact Form ---------- */
  function initContactPage() {
    const form = document.getElementById('contact-form');
    const notice = document.getElementById('contact-notice');
    if (!form || !notice) return;

    form.addEventListener('submit', (e) => {
      e.preventDefault();
      const name = form.querySelector('#contact-name').value.trim();
      const email = form.querySelector('#contact-email').value.trim();
      const message = form.querySelector('#contact-message').value.trim();

      if (!name || !email || !message) {
        notice.className = 'form-notice error';
        notice.textContent = 'Please complete your name, email address, and message.';
        return;
      }

      const emailValid = /^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email);
      if (!emailValid) {
        notice.className = 'form-notice error';
        notice.textContent = 'Please enter a valid email address.';
        return;
      }

      notice.className = 'form-notice success';
      notice.textContent =
        'Thank you for reaching out to The Saffron Nook! Your message has been validated locally (ready for Django form/email integration).';
      form.reset();
    });
  }

  /* ---------- Auth Pages: password visibility toggle ---------- */
  function initAuthPages() {
    document.querySelectorAll('[data-password-toggle]').forEach((btn) => {
      const input = document.getElementById(btn.dataset.passwordToggle);
      if (!input) return;

      btn.addEventListener('click', () => {
        const reveal = input.type === 'password';
        input.type = reveal ? 'text' : 'password';
        btn.setAttribute('aria-pressed', String(reveal));
        btn.setAttribute('aria-label', reveal ? 'Hide password' : 'Show password');
        input.focus({ preventScroll: true });
      });
    });
  }

  /* ---------- Flash Messages: gentle auto-dismiss ---------- */
  function initFlashes() {
    document.querySelectorAll('.flash').forEach((flash) => {
      setTimeout(() => {
        flash.classList.add('is-hiding');
        setTimeout(() => flash.remove(), 420);
      }, 6000);
    });
  }

  /* ---------- Footer Year ---------- */
  function setYear() {
    document.querySelectorAll('[data-year]').forEach((el) => {
      el.textContent = new Date().getFullYear();
    });
  }

  /* ---------- Bootstrap ---------- */
  document.addEventListener('DOMContentLoaded', () => {
    initPageTransitions();
    initHeader();
    initAuthPages();
    initFlashes();
    setYear();

    const page = document.body.dataset.page;
    if (page === 'home') initHomePage();
    if (page === 'menu') initMenuPage();
    if (page === 'combos') initCombosPage();
    if (page === 'reviews') initReviewsPage();
    if (page === 'locations') initLocationsPage();
    if (page === 'contact') initContactPage();

    initReveals();
  });
})();
