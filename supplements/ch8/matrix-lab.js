(() => {
  'use strict';
  // Arithmetic, tie-breaking and operation lists come from ch8_matrix.py. A cursor
  // reveals that same static solution; without JS the tables remain fully readable.
  const host = document.querySelector('#matrix-lab');
  const bench = host.querySelector('.workbench');
  const select = bench.querySelector('select'), input = bench.querySelector('#matrix-guess');
  const status = bench.querySelector('.lab-status'), feedback = bench.querySelector('.guess-check');
  const buttons = Object.fromEntries([...bench.querySelectorAll('[data-action]')].map(b => [b.dataset.action, b]));
  const fresh = () => ({step: 0, draft: '', guess: null, locked: false});
  const cases = [...host.querySelectorAll('.matrix-case')].map(el => {
    const cells = [...el.querySelectorAll('[data-pos]')];
    const interior = cells.filter(td => Number(td.dataset.fill));
    const trace = [...el.querySelectorAll('.return-steps li')];
    return {el, cells, interior, trace, end: interior.length + trace.length, ...fresh()};
  });
  const current = () => cases[select.selectedIndex];
  const fa = n => Number(n).toLocaleString('fa-IR', {useGrouping:false});
  const ltr = s => `\u2066${s}\u2069`;

  function commit(c, required) {
    if (c.locked) return true;
    const raw = input.value.trim().replace(/[۰-۹]/g, ch => ch.charCodeAt(0)-0x6f0)
                                  .replace(/[٠-٩]/g, ch => ch.charCodeAt(0)-0x660);
    if ((required || raw) && !/^\d{1,4}$/.test(raw)) {
      input.setCustomValidity('یک عدد صحیح نامنفی وارد کن. برای شروع بدون تخمین، کادر را خالی بگذار و گام بعد را بزن.');
      input.reportValidity(); return false;
    }
    c.guess = raw ? Number(raw) : null;
    c.draft = raw ? fa(c.guess) : ''; c.locked = true;
    return true;
  }
  function render(pan = false) {
    const c = current(), {el, interior, step, trace} = c;
    const count = interior.length, back = Math.max(0, step-count), done = step === c.end;
    const route = new Map(trace.slice(0,back).map(li => [li.dataset.from, li.dataset.direction]));
    const pos = back ? trace[back-1].dataset.to : interior[step-1]?.dataset.pos;
    let cell;
    for (const item of cases) item.el.hidden = item !== c;
    for (const td of c.cells) {
      const key = td.dataset.pos;
      td.classList.toggle('pending', Number(td.dataset.fill) > step);
      td.classList.toggle('current', pos === key);
      td.classList.toggle('on-route', route.has(key) || (back > 0 && pos === key));
      if (pos === key) cell = td;
      for (const candidate of td.querySelectorAll('.candidate')) {
        candidate.classList.toggle('picked', route.has(key) && candidate.classList.contains(route.get(key)));
      }
    }
    el.querySelector('.return-steps').hidden = !back;
    trace.forEach((li,k) => { li.hidden = k >= back; });
    el.querySelector('.audit').hidden = !done;
    input.value = c.draft; input.disabled = buttons.guess.disabled = c.locked;
    buttons.prev.disabled = step === 0; buttons.next.disabled = buttons.finish.disabled = done;
    buttons.full.disabled = step >= count;
    buttons.next.textContent = step < count ? 'گام بعد: پر کردن خانه' : 'گام بعد: برگشت';
    if (!step) status.textContent = c.locked ? 'مرزها آماده‌اند؛ نخستین خانه را باز کن.' : 'مرزها آماده‌اند؛ تخمینت را ثبت کن یا نخستین خانه را باز کن.';
    else if (back) {
      const li = trace[back-1];
      status.replaceChildren(`برگشت ${fa(back)} از ${fa(trace.length)} · `, ...[...li.childNodes].map(n => n.cloneNode(true)));
      if (done) status.append(' به مبدأ رسیدی؛ حالا جدول عمل‌ها را زیر ماتریس بخوان.');
    } else {
      const [i,j] = pos.split(',').map(Number);
      const opts = [...cell.querySelectorAll('.candidate')].map(x => x.title.replace(/\d+\+\d+=\d+/,ltr));
      const prefixes = el.dataset.a.slice(0,i)+' → '+el.dataset.b.slice(0,j);
      status.textContent = `خانهٔ ${fa(step)} از ${fa(count)} · ${ltr(`D[${i},${j}]`)} برای ${ltr(prefixes)}: ${opts.join('؛ ')}؛ کمینه ${fa(cell.querySelector('.value').textContent)}.` +
        (step === count ? ' ماتریس کامل شد؛ برگشت را از همین خانه شروع کن.' : '');
    }
    const answer = Number(el.dataset.answer);
    feedback.textContent = c.guess === null ? (c.locked ? 'این تمرین را بدون تخمین شروع کردی.' : '') :
      `تخمین ثبت‌شده: ${fa(c.guess)}.` + (step < count ? '' : ` فاصلهٔ واقعی: ${fa(answer)}؛ ` +
      (c.guess === answer ? 'تخمینت دقیق بود.' : `تخمینت ${fa(Math.abs(c.guess-answer))} واحد ${c.guess > answer ? 'بیشتر' : 'کمتر'} بود.`));
    const panel = el.querySelector('.matrix-scroll');
    if (!cell) panel.scrollLeft = 0;
    else if (pan) {
      const r = cell.getBoundingClientRect(), p = panel.getBoundingClientRect();
      if (r.left < p.left) panel.scrollLeft += r.left-p.left-2;
      else if (r.right > p.right) panel.scrollLeft += r.right-p.right+2;
    }
  }
  input.addEventListener('input', () => { current().draft = input.value; input.setCustomValidity(''); });
  bench.querySelector('form').addEventListener('submit', e => {
    e.preventDefault(); if (commit(current(),true)) render();
  });
  select.addEventListener('change', () => { input.setCustomValidity(''); render(true); });
  bench.querySelector('.lab-controls').addEventListener('click', e => {
    const action = e.target.closest('button')?.dataset.action, c = current();
    if (!action) return;
    if (action === 'reset') { Object.assign(c, fresh()); input.setCustomValidity(''); }
    else {
      if (!commit(c,false)) return;
      c.step = {prev:c.step-1, next:c.step+1, full:c.interior.length, finish:c.end}[action];
    }
    render(true);
  });
  bench.hidden = false; render();
  let beforePrint;
  window.addEventListener('beforeprint', () => {
    if (beforePrint !== undefined) return;
    const c = current(); beforePrint = c.step; c.step = c.end; render();
  });
  window.addEventListener('afterprint', () => {
    if (beforePrint === undefined) return;
    current().step = beforePrint; beforePrint = undefined; render(true);
  });
})();
