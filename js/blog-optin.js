// Blog email opt-in -> Web3Forms -> Follow Up Boss.
// Same route, access key and Follow Up Boss "Advanced" email-parser body as
// open-house.html and homes/index.html on elizabethvijan.com.
(function () {
  'use strict';
  var WEB3FORMS_ACCESS_KEY = '1ff039fc-a910-440b-8d4e-3c4bc914680b';
  var ENDPOINT = 'https://api.web3forms.com/submit';

  function fubBody(d) {
    var tag = 'Blog sign-up: ' + d.slug + ' (' + d.site + ')';
    var notes = [
      tag,
      'Offer: ' + d.offer,
      'Submitted: ' + d.submitted_at
    ];
    var L = [
      'New lead activity notification', '',
      'First Name: ' + d.first_name,
      'Last Name: ' + d.last_name,
      'Email: ' + d.email,
      'Phone: ' + d.phone, '',
      'Source: ' + tag,
      'Source URL: ' + d.page_url,
      'Contacted: ',
      'Event Type: General Inquiry',
      'Lead Type: ',
      'Lead Stage: ',
      'Tags: Blog Opt-in, blog:' + d.slug,
      'Message: ' + tag + '. Offer: ' + d.offer,
      'Description: ' + tag, '',
      'Background: ', '',
      'Property Street: ', 'Property City: ', 'Property State: ', 'Property Postal Code: ',
      'Property MLS Number: ', 'Property Price: ', 'Property URL: ', 'Property Type: ', 'Property Bedrooms: ',
      'Property Bathrooms: ', 'Property Area: ', 'Property Lot: ', '',
      'Address Street: ', 'Address City: ', 'Address State: ', 'Address Postal Code: ', '',
      'Campaign Source: ', 'Campaign Medium: ', 'Campaign Term: ', 'Campaign Content: ', 'Campaign Campaign: ', '',
      'Notes: ' + notes.join(' | ')
    ];
    return L.join('\n');
  }

  function setup(form) {
    var aside = form.closest('.blog-optin');
    var status = aside ? aside.querySelector('.blog-optin-status') : null;
    var btn = form.querySelector('button[type="submit"]');
    var label = btn ? btn.textContent : '';
    function v(n) { var el = form.elements[n]; return el ? String(el.value || '').trim() : ''; }
    function show(ok, msg) {
      if (!status) return;
      status.hidden = false;
      status.classList.toggle('is-error', !ok);
      status.textContent = msg;
    }
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var bot = form.elements.botcheck;
      if (bot && bot.checked) { show(true, 'Thank you! Your request has been sent.'); form.reset(); return; }
      if (!form.checkValidity()) { form.reportValidity(); return; }
      var name = v('name');
      var parts = name.split(/\s+/);
      var offerEl = aside ? aside.querySelector('.blog-optin-title') : null;
      var d = {
        first_name: parts.shift() || '',
        last_name: parts.join(' '),
        email: v('email'),
        phone: v('phone'),
        slug: v('source').replace(/^blog:/, ''),
        site: v('site'),
        offer: offerEl ? offerEl.textContent.trim() : '',
        page_url: location.href.split('#')[0],
        submitted_at: new Date().toISOString()
      };
      var tag = 'Blog sign-up: ' + d.slug + ' (' + d.site + ')';
      if (btn) { btn.disabled = true; btn.textContent = 'Sending...'; }
      if (status) status.hidden = true;
      fetch(ENDPOINT, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json', 'Accept': 'application/json' },
        body: JSON.stringify({
          access_key: WEB3FORMS_ACCESS_KEY,
          subject: tag + ': ' + name,
          from_name: d.site + ' Blog Opt-in',
          replyto: d.email || undefined,
          botcheck: '',
          message: fubBody(d)
        })
      }).then(function (r) { return r.json().then(function (j) { if (!r.ok || !j.success) throw new Error(j.message || 'send failed'); return j; }); })
        .then(function () { show(true, 'Thank you' + (d.first_name ? ', ' + d.first_name : '') + '! Your request has been sent. Elizabeth will be in touch soon.'); form.reset(); })
        .catch(function () { show(false, 'Sorry, that didn\'t go through. Please try again, or call or text 602-885-7752.'); })
        .then(function () { if (btn) { btn.disabled = false; btn.textContent = label; } });
    });
  }

  function init() { Array.prototype.forEach.call(document.querySelectorAll('form.blog-optin-form'), setup); }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', init); else init();
})();
