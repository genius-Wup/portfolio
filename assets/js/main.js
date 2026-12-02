/* Portfolio behaviour: theme toggle, theme-aware figures, scroll reveal. */
(function () {
  'use strict';

  var root = document.documentElement;
  var toggle = document.querySelector('.theme-toggle');
  var media = window.matchMedia('(prefers-color-scheme: dark)');

  function paint(theme) {
    root.dataset.theme = theme;
    if (toggle) toggle.setAttribute('aria-pressed', theme === 'dark');
    document.querySelectorAll('img[data-light][data-dark]').forEach(function (img) {
      var next = img.getAttribute('data-' + theme);
      if (next && img.getAttribute('src') !== next) img.setAttribute('src', next);
    });
  }

  var stored = null;
  try { stored = localStorage.getItem('theme'); } catch (e) { /* private mode */ }
  paint(stored || (media.matches ? 'dark' : 'light'));

  if (toggle) {
    toggle.addEventListener('click', function () {
      var next = root.dataset.theme === 'dark' ? 'light' : 'dark';
      paint(next);
      try { localStorage.setItem('theme', next); } catch (e) { /* ignore */ }
    });
  }

  if (media.addEventListener) {
    media.addEventListener('change', function (event) {
      var saved = null;
      try { saved = localStorage.getItem('theme'); } catch (e) { /* ignore */ }
      if (!saved) paint(event.matches ? 'dark' : 'light');
    });
  }

  var reveals = document.querySelectorAll('.reveal');
  if (!reveals.length) return;

  if (!('IntersectionObserver' in window) ||
      window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
    reveals.forEach(function (el) { el.classList.add('is-in'); });
    return;
  }

  var observer = new IntersectionObserver(function (entries) {
    entries.forEach(function (entry) {
      if (!entry.isIntersecting) return;
      entry.target.classList.add('is-in');
      observer.unobserve(entry.target);
    });
  }, { rootMargin: '0px 0px -8% 0px', threshold: 0.08 });

  reveals.forEach(function (el, i) {
    el.style.transitionDelay = Math.min(i * 70, 280) + 'ms';
    observer.observe(el);
  });
})();
