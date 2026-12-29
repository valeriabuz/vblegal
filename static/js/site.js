// Mobile menu + Services dropdown
(function () {
  var toggle = document.querySelector('.nav-toggle');
  var nav = document.getElementById('nav');
  if (toggle && nav) {
    toggle.addEventListener('click', function () {
      var open = nav.classList.toggle('open');
      toggle.setAttribute('aria-expanded', open);
      toggle.setAttribute('aria-label', document.documentElement.lang === 'he' ? (open ? 'סגירת תפריט' : 'פתיחת תפריט') : (open ? 'Close menu' : 'Open menu'));
    });
  }
  document.querySelectorAll('.sub-toggle').forEach(function (btn) {
    btn.addEventListener('click', function (e) {
      e.stopPropagation();
      var li = btn.parentElement;
      var open = li.classList.toggle('open');
      btn.setAttribute('aria-expanded', open);
    });
  });
  document.addEventListener('click', function () {
    document.querySelectorAll('.has-sub.open').forEach(function (li) {
      li.classList.remove('open');
      li.querySelector('.sub-toggle').setAttribute('aria-expanded', 'false');
    });
  });
  document.addEventListener('keydown', function (e) {
    if (e.key === 'Escape' && nav && nav.classList.contains('open')) { toggle.click(); }
  });

  // Contact form: sends through Formspree if an endpoint is set, otherwise opens an email.
  var form = document.querySelector('form[data-contact]');
  if (form) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var status = form.querySelector('.form-status');
      if (form.querySelector('.hp input').value) return; // spam trap
      var data = new FormData(form);
      var endpoint = form.getAttribute('action');
      if (endpoint && endpoint.indexOf('formspree.io') !== -1 && endpoint.indexOf('YOUR_FORM_ID') === -1) {
        status.textContent = 'Sending…';
        fetch(endpoint, { method: 'POST', body: data, headers: { Accept: 'application/json' } })
          .then(function (r) {
            if (r.ok) { form.reset(); status.textContent = 'Thank you — we will reply within one business day.'; }
            else { status.textContent = 'Something went wrong. Please email info@vblegal.ca.'; }
          })
          .catch(function () { status.textContent = 'Something went wrong. Please email info@vblegal.ca.'; });
      } else {
        var body = 'Name: ' + data.get('first_name') + ' ' + data.get('last_name') +
          '\nEmail: ' + data.get('email') + '\nPhone: ' + data.get('phone') + '\n\n' + data.get('message');
        window.location.href = 'mailto:info@vblegal.ca?subject=' + encodeURIComponent('Consultation request') +
          '&body=' + encodeURIComponent(body);
        status.textContent = 'Your email app should open with your message. If it does not, email info@vblegal.ca.';
      }
    });
  }
})();
