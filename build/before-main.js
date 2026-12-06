/* Hollis Flower Studio theme script (as delivered) */
$(window).on('load', function () {
  // announcement bar
  var cut = moment().hour(13).minute(0);
  var txt = moment().isBefore(cut) ? 'Order today for delivery today, ' + moment().format('dddd D MMMM') : 'Order now for delivery tomorrow, ' + moment().add(1, 'day').format('dddd D MMMM');
  $('body').prepend('<div class="bar" id="bar"><span class="short">Same-day delivery, order by 1 pm</span><span class="long">Same-day delivery across central Portland on orders by 1 pm &middot; <b>' + txt + '</b></span></div>');
});

$(function () {
  AOS.init({ duration: 900, once: true });

  gsap.registerPlugin(ScrollTrigger);
  ScrollTrigger.create({
    start: 140, end: 'max',
    onToggle: function (self) { $('#top').toggleClass('is-solid', self.isActive); }
  });
  gsap.to('.hero-bg', { yPercent: 12, ease: 'none', scrollTrigger: { trigger: '.hero', start: 'top top', end: 'bottom top', scrub: true } });

  var journal = new Swiper('#journal', { slidesPerView: 'auto', spaceBetween: 16, navigation: { nextEl: '.j-next', prevEl: '.j-prev' } });

  $('#menu-btn').on('click', function () { $('#drawer').addClass('open'); });
  $('#menu-close, #drawer nav a').on('click', function () { $('#drawer').removeClass('open'); });

  var bag = 0;
  $('.add').on('click', function () {
    bag++;
    $('#bag-count').text(bag);
    $('#toast').text($(this).data('name') + ' added to your bag').addClass('show');
    setTimeout(_.bind(function () { $('#toast').removeClass('show'); }, this), 2400);
  });

  $('#notes-form').on('submit', function (e) {
    e.preventDefault();
    var v = $('#email').val();
    $('#notes-msg').text(/.+@.+\..+/.test(v) ? 'Thank you. The next menu arrives on Tuesday.' : 'Please enter a valid email address.');
  });
});
