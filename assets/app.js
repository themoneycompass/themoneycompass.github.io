/* Money Compass: quizzes and calculators. No tracking, no external calls. */
(function () {
  // ---- currency (remembered per browser when storage works) ----
  var CUR_KEY = 'mc-currency';
  function getCur() { try { return localStorage.getItem(CUR_KEY) || '$'; } catch (e) { return '$'; } }
  function setCur(v) { try { localStorage.setItem(CUR_KEY, v); } catch (e) {} }
  var cur = getCur();
  function money(n) {
    if (!isFinite(n)) return '—';
    var s = Math.round(n).toLocaleString('en-US');
    return cur === 'MAD' ? s + ' MAD' : cur + s;
  }
  function num(id) { var el = document.getElementById(id); var v = el ? parseFloat(String(el.value).replace(/,/g, '')) : NaN; return isFinite(v) ? v : 0; }
  function put(id, txt) { var el = document.getElementById(id); if (el) el.textContent = txt; }

  // ---- quizzes ----
  document.querySelectorAll('[data-quiz]').forEach(function (box) {
    var answer = box.getAttribute('data-answer');
    var why = box.querySelector('.why');
    box.querySelectorAll('button[data-opt]').forEach(function (b) {
      b.addEventListener('click', function () {
        box.querySelectorAll('button[data-opt]').forEach(function (x) {
          x.classList.remove('ok', 'no');
          if (x.getAttribute('data-opt') === answer) x.classList.add('ok');
        });
        if (b.getAttribute('data-opt') !== answer) b.classList.add('no');
        if (why) why.hidden = false;
      });
    });
  });

  // ---- calculators ----
  function budget() {
    var inc = num('b-income');
    put('b-needs', money(inc * 0.5)); put('b-wants', money(inc * 0.3)); put('b-save', money(inc * 0.2));
  }
  function emergency() {
    var m = num('e-monthly'), months = num('e-months'), have = num('e-have'), per = num('e-per');
    var target = m * months, gap = Math.max(target - have, 0);
    put('e-target', money(target)); put('e-gap', money(gap));
    put('e-time', per > 0 ? (gap === 0 ? 'Done!' : Math.ceil(gap / per) + ' months') : '—');
  }
  function goal() {
    var g = num('g-goal'), have = num('g-have'), months = num('g-months'), r = num('g-rate') / 100 / 12;
    var pay;
    if (months <= 0) { pay = NaN; }
    else if (r === 0) { pay = (g - have) / months; }
    else { var f = Math.pow(1 + r, months); pay = (g - have * f) * r / (f - 1); }
    put('g-pay', money(Math.max(pay, 0))); put('g-total', isFinite(pay) ? money(Math.max(pay, 0) * months) : '—');
  }
  function loan() {
    var P = num('l-amount'), r = num('l-rate') / 100 / 12, n = num('l-years') * 12, pay;
    if (n <= 0) pay = NaN; else if (r === 0) pay = P / n; else pay = P * r / (1 - Math.pow(1 + r, -n));
    put('l-pay', money(pay)); put('l-total', money(pay * n)); put('l-int', money(pay * n - P));
  }
  function growth() {
    var P = num('c-start'), m = num('c-monthly'), r = num('c-rate') / 100 / 12, n = Math.round(num('c-years') * 12);
    var bal = P;
    for (var i = 0; i < n; i++) bal = bal * (1 + r) + m;
    var paid = P + m * n;
    put('c-end', money(bal)); put('c-paid', money(paid)); put('c-int', money(bal - paid));
    var bar = document.getElementById('c-bar');
    if (bar && bal > 0) { bar.children[0].style.width = (paid / bal * 100) + '%'; bar.children[1].style.width = ((bal - paid) / bal * 100) + '%'; }
  }
  var calcs = { b: budget, e: emergency, g: goal, l: loan, c: growth };
  function runAll() { Object.keys(calcs).forEach(function (k) { if (document.getElementById(k + '-form')) calcs[k](); }); }
  Object.keys(calcs).forEach(function (k) {
    var f = document.getElementById(k + '-form');
    if (f) { f.addEventListener('input', calcs[k]); f.addEventListener('submit', function (e) { e.preventDefault(); calcs[k](); }); }
  });
  document.querySelectorAll('select[data-currency]').forEach(function (s) {
    s.value = cur;
    s.addEventListener('change', function () { cur = s.value; setCur(cur); document.querySelectorAll('select[data-currency]').forEach(function (o) { o.value = cur; }); runAll(); });
  });
  runAll();
})();

// Newsletter signup: sends the email to the Make webhook (no page reload)
document.querySelectorAll("form[data-signup]").forEach(function (f) {
  f.addEventListener("submit", function (ev) {
    ev.preventDefault();
    var email = f.querySelector("input[type=email]").value.trim();
    if (f.querySelector(".hp").value) return; // bots fill the hidden field
    var btn = f.querySelector("button"); btn.disabled = true;
    var body = new URLSearchParams({ email: email, source: f.dataset.where || "site" });
    fetch(f.dataset.hook, { method: "POST", mode: "no-cors", headers: { "Content-Type": "application/x-www-form-urlencoded" }, body: body })
      .catch(function () {})
      .then(function () {
        f.querySelector(".ok").hidden = false;
        f.querySelector("input[type=email]").value = "";
        btn.disabled = false;
      });
  });
});
