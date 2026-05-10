document.addEventListener('DOMContentLoaded', () => {
  // Card entrance animations
  const els = document.querySelectorAll('.card,.quick-stat,.meeting-card,.meeting-item,.pipeline-step,.cluster-item,.topic-row');
  els.forEach((el, i) => {
    el.style.opacity = '0';
    el.style.transform = 'translateY(14px)';
    el.style.transition = `opacity 0.4s ease ${i*0.05}s, transform 0.4s ease ${i*0.05}s`;
    setTimeout(() => { el.style.opacity='1'; el.style.transform='translateY(0)'; }, 60);
  });

  // Global search shortcut (Ctrl+K)
  document.addEventListener('keydown', e => {
    if ((e.ctrlKey||e.metaKey) && e.key==='k') {
      e.preventDefault();
      document.getElementById('globalSearch')?.focus();
    }
  });
});
