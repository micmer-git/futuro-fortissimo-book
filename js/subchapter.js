// Reading progress bar
document.addEventListener('DOMContentLoaded', function () {
  const bar = document.querySelector('.reading-progress');
  if (!bar) return;

  function updateProgress() {
    const scrollTop = window.scrollY;
    const docHeight = document.documentElement.scrollHeight - window.innerHeight;
    bar.style.width = docHeight > 0 ? (scrollTop / docHeight * 100) + '%' : '0%';
  }

  window.addEventListener('scroll', updateProgress, { passive: true });
  updateProgress();

  // Keyboard navigation: left/right arrows
  document.addEventListener('keydown', function (e) {
    if (e.target.tagName === 'INPUT' || e.target.tagName === 'TEXTAREA') return;
    const nav = document.querySelector('.subchapter-nav');
    if (!nav) return;
    if (e.key === 'ArrowLeft') {
      const prev = nav.querySelector('a:not(.next)');
      if (prev) window.location.href = prev.href;
    }
    if (e.key === 'ArrowRight') {
      const next = nav.querySelector('.next');
      if (next) window.location.href = next.href;
    }
  });
});
