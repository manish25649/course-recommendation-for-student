const cards = document.querySelectorAll('.course-card');

cards.forEach((card, index) => {
  card.style.opacity = '0';
  card.style.transform = 'translateY(6px)';
  card.style.transition = 'opacity 240ms ease, transform 240ms ease';

  window.setTimeout(() => {
    card.style.opacity = '1';
    card.style.transform = 'translateY(0)';
  }, 90 + index * 40);
});
