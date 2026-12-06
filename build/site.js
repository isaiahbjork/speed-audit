(function () {
  var d = document;
  // load below-the-fold photos shortly before they scroll into view
  var io = new IntersectionObserver(function (es) {
    es.forEach(function (e) {
      if (!e.isIntersecting) return;
      var p = e.target, im = p.querySelector('img'); io.unobserve(p);
      p.querySelectorAll('source').forEach(function (s) { s.srcset = s.dataset.srcset; });
      im.addEventListener('load', function () { im.classList.add('in'); });
      im.src = im.dataset.src;
    });
  }, { rootMargin: '500px 500px' });
  d.querySelectorAll('picture.defer').forEach(function (p) { io.observe(p); });
  // delivery cut-off line (replaces moment.js)
  var now = new Date(), c = d.getElementById('cutoff');
  if (c) {
    var t = new Date(now); if (now.getHours() >= 13) t.setDate(t.getDate() + 1);
    c.textContent = (now.getHours() < 13 ? 'Order today for delivery today, ' : 'Order now for delivery tomorrow, ') +
      t.toLocaleDateString('en-US', { weekday: 'long', day: 'numeric', month: 'long' });
  }
  // solid header after the hero starts to scroll (one IntersectionObserver, no scroll handler)
  var top = d.getElementById('top');
  new IntersectionObserver(function (e) { top.classList.toggle('is-solid', !e[0].isIntersecting); })
    .observe(d.getElementById('top-sentinel'));
  // mobile menu
  var dr = d.getElementById('drawer'), mb = d.getElementById('menu-btn');
  function menu(open) {
    dr.classList.toggle('open', open); mb.setAttribute('aria-expanded', String(open));
    d.body.style.overflow = open ? 'hidden' : '';
    (open ? d.getElementById('menu-close') : mb).focus();
  }
  mb.addEventListener('click', function () { menu(true); });
  d.getElementById('menu-close').addEventListener('click', function () { menu(false); });
  dr.addEventListener('click', function (e) { if (e.target.closest('a')) menu(false); });
  d.addEventListener('keydown', function (e) { if (e.key === 'Escape' && dr.classList.contains('open')) menu(false); });
  // bag
  var n = 0, cnt = d.getElementById('bag-count'), toast = d.getElementById('toast'), tm;
  d.querySelectorAll('.add').forEach(function (b) {
    b.addEventListener('click', function () {
      cnt.textContent = ++n; toast.textContent = b.dataset.name + ' added to your bag'; toast.classList.add('show');
      clearTimeout(tm); tm = setTimeout(function () { toast.classList.remove('show'); }, 2400);
    });
  });
  // journal arrows (replaces Swiper: the strip is native CSS scroll-snap)
  var strip = d.querySelector('#journal .swiper-wrapper');
  function step(dir) { strip.scrollBy({ left: dir * strip.firstElementChild.offsetWidth * 1.5, behavior: 'smooth' }); }
  d.querySelector('.j-prev').addEventListener('click', function () { step(-1); });
  d.querySelector('.j-next').addEventListener('click', function () { step(1); });
  // map: load Google Maps only when asked
  var mf = d.querySelector('.map-facade');
  if (mf) mf.addEventListener('click', function () {
    var f = d.createElement('iframe'); f.className = 'map'; f.title = 'Map: Hollis Flower Studio, 1184 SW Alder Street';
    f.src = 'https://maps.google.com/maps?q=' + encodeURIComponent('SW Alder St & SW 12th Ave, Portland, OR') + '&z=15&output=embed';
    mf.parentNode.after(f); mf.remove(); f.focus();
  });
  // newsletter
  d.getElementById('notes-form').addEventListener('submit', function (e) {
    e.preventDefault();
    var v = d.getElementById('email').value;
    d.getElementById('notes-msg').textContent = /.+@.+\..+/.test(v) ? 'Thank you. The next menu arrives on Tuesday.' : 'Please enter a valid email address.';
  });
})();
