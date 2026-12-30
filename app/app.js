document.querySelector('.cancel').addEventListener('click', () => {
  document.querySelector('#bookings li').remove();
  document.querySelector('#message').textContent = 'Booking cancelled';
});
