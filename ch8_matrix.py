"""Unit-cost Levenshtein lesson. One model drives slides, workshop and print view."""
from dataclasses import dataclass
from html import escape

CASES = [('OSLO', 'SNOW'), ('cats', 'fast'), ('cat', 'catcat')]
DIRS = [('diag', '↖', 'قطر'), ('up', '↑', 'بالا'), ('left', '←', 'چپ')]
OPS = {'copy': 'کپی', 'replace': 'جایگزینی', 'delete': 'حذف', 'insert': 'درج'}
FA = str.maketrans('0123456789', '۰۱۲۳۴۵۶۷۸۹')


def fa(value):
    return str(value).translate(FA)


def code(value):
    return f'<bdi dir="ltr" class="notation">{escape(str(value))}</bdi>'


@dataclass(frozen=True)
class Move:
    direction: str
    p: int
    q: int
    previous: int
    cost: int
    op: str

    @property
    def total(self):
        return self.previous + self.cost


class Matrix:
    def __init__(self, source, target):
        self.a, self.b = source, target
        self.d, self.options = {}, {}
        for i in range(len(source) + 1):
            for j in range(len(target) + 1):
                choices = []
                if i and j:
                    cost = int(source[i-1] != target[j-1])
                    choices.append(Move('diag', i-1, j-1, self.d[i-1, j-1], cost, 'replace' if cost else 'copy'))
                if i:
                    choices.append(Move('up', i-1, j, self.d[i-1, j], 1, 'delete'))
                if j:
                    choices.append(Move('left', i, j-1, self.d[i, j-1], 1, 'insert'))
                self.options[i, j] = choices
                self.d[i, j] = min((m.total for m in choices), default=0)
        self.end = (len(source), len(target))
        self.trace = []
        pos = self.end
        while pos != (0, 0):
            winners = [m for m in self.options[pos] if m.total == self.d[pos]]
            move = winners[0]  # stable tie-break: diagonal, then above, then left
            self.trace.append((pos, move, winners))
            pos = move.p, move.q


def label_op(model, pos, m):
    i, j = pos
    char_in = model.a[i-1] if m.p < i else '∅'
    char_out = model.b[j-1] if m.q < j else '∅'
    return OPS[m.op] + ' ' + code(char_in + ' → ' + char_out)


def cell_key():
    return ('<div class="cell-key" dir="ltr" aria-label="راهنمای جای نامزدها">'
            '<span dir="rtl">↖ قطر: کپی (۰) یا جایگزینی (۱)</span><span dir="rtl">↑ بالا: حذف (۱)</span>'
            '<span dir="rtl">← چپ: درج (۱)</span><strong dir="rtl">= کمینهٔ نامزدها</strong></div>')


def quad(model, pos, trace_dir=None):
    options = {m.direction: m for m in model.options[pos]}
    parts = []
    for direction, arrow, name in DIRS:
        m = options.get(direction)
        selected = direction == trace_dir
        value = f'{m.previous}+{m.cost}={m.total}' if m else '—'
        hint = f'{name}، {OPS[m.op]}: {value}' if m else f'{name}: همسایه ندارد'
        parts.append(f'<span class="candidate {direction}{" picked" if selected else ""}" title="{hint}"><span class="sr-only">{hint}</span><span class="expression" aria-hidden="true">{arrow} {value}</span></span>')
    result = model.d[pos]
    parts.append(f'<strong class="minimum" title="کمینه"><span class="sr-only">کمینه </span><span aria-hidden="true">= </span><span class="value">{result}</span></strong>')
    return '<div class="quad" dir="ltr">' + ''.join(parts) + '</div>'


def matrix_table(model, mode='quad', path=False):
    a, b = model.a, model.b
    tag = f'{a} → {b}'
    trace = {pos: m.direction for pos, m, _ in model.trace} if path else {}
    rows = []
    for i in range(len(a)+1):
        label = a[i-1] if i else '∅'
        cells = [f'<th scope="row" title="{a[:i] or label}">{label}</th>']
        for j in range(len(b)+1):
            pos = i, j
            fill = (i-1)*len(b)+j if i and j else 0
            content = str(model.d[pos]) if mode == 'plain' else quad(model, pos, trace.get(pos))
            on_path = path and (pos in trace or pos == (0, 0))
            cells.append(f'<td data-pos="{i},{j}" data-fill="{fill}" class="{"on-route" if on_path else ""}">{content}</td>')
        rows.append('<tr>'+''.join(cells)+'</tr>')
    cols = ''.join(f'<th scope="col" title="{b[:j] or "∅"}">{b[j-1] if j else "∅"}</th>' for j in range(len(b)+1))
    caption = ('فاصلهٔ پیشوندها' if mode == 'plain' else 'نامزدها و کمینه') + ' · ' + code(tag)
    return (f'<div class="matrix-scroll" dir="ltr" tabindex="0" role="region" aria-label="جدول {escape(tag)}، قابل پیمایش افقی">'
            f'<table class="dp {mode}" dir="ltr"><caption dir="rtl">{caption}</caption><thead><tr><th scope="col">↓ / →</th>{cols}</tr></thead><tbody>{"".join(rows)}</tbody></table></div>')


def recap(model):
    trace_html, rows = [], []
    names = {key: name for key, _, name in DIRS}
    for (i, j), m, winners in model.trace:
        tie = '' if len(winners) == 1 else ' مسیرهای هم‌هزینه: ' + '، '.join(names[w.direction] for w in winners) + '؛ طبق ترتیب قرارداد، ' + names[m.direction] + ' انتخاب شد.'
        explanation = (f'از {code(f"D[{i},{j}]")} به {code(f"D[{m.p},{m.q}]")} ({names[m.direction]})؛ '
                       f'{label_op(model, (i,j), m)}. مقدار همسایه + هزینهٔ عمل = مقدار این خانه: '
                       f'{code(f"{m.previous} + {m.cost} = {m.total}")}.{tie}')
        trace_html.append(f'<li data-from="{i},{j}" data-to="{m.p},{m.q}" data-direction="{m.direction}">{explanation}</li>')
    running = 0
    for step, ((i, j), m, _) in enumerate(reversed(model.trace), 1):
        running += m.cost
        x = model.a[i-1] if i != m.p else '∅'
        y = model.b[j-1] if j != m.q else '∅'
        # Target prefix produced so far, followed by the unconsumed source suffix.
        word = model.b[:j] + model.a[i:]
        rows.append(f'<tr data-op="{m.op}"><th scope="row">{fa(step)}</th><td>{code(x)}</td><td>{OPS[m.op]}</td><td>{code(y)}</td><td>{code(word or "∅")}</td><td>{m.cost}</td><td>{running}</td></tr>')
    final = model.d[model.end]
    assert running == final
    comparison = ' + '.join(str(m.cost) for _, m, _ in reversed(model.trace)) + f' = {running}'
    return ('<div class="return-steps"><h4>برگشت: از پاسخ تا مبدأ</h4><ol>'+''.join(trace_html)+'</ol></div>'
            '<div class="audit"><h4>اجرای مسیر: از مبدأ تا مقصد</h4><p>گام‌های برگشت را از آخر به اول بخوان. ∅ یعنی این عمل حرفی نمی‌خواند یا نمی‌نویسد.</p>'
            '<div class="table-scroll" tabindex="0"><table><caption>ردگیری عمل‌ها و جمع هزینه</caption><thead><tr>'+''.join(f'<th scope="col">{s}</th>' for s in ('گام','ورودی','عمل','خروجی','رشته پس از عمل','هزینه','جمع تا اینجا'))+'</tr></thead><tbody>'+''.join(rows)+'</tbody></table></div>'
            f'<p class="proof">جمع هزینه‌های مسیر: {code(comparison)}؛ عدد پایین‌راست: {code(f"D[{model.end[0]},{model.end[1]}] = {final}")}. دو مقدار برابرند.</p></div>')


def workshop():
    sections, options = [], []
    for ix, (a, b) in enumerate(CASES):
        model = Matrix(a, b)
        options.append(f'<option value="{ix}">{a} → {b}</option>')
        sections.append(f'<div class="matrix-case" data-a="{a}" data-b="{b}" data-answer="{model.d[model.end]}">{matrix_table(model, path=True)}{recap(model)}</div>')
    return (f'<div id="matrix-lab">{cell_key()}' + '''<div class="workbench" hidden><div class="lab-fields"><label>تمرین <select id="matrix-case" dir="ltr">'''+''.join(options)+'''</select></label>
<form class="guess-form"><label>تخمین چشمی من (اختیاری) <input id="matrix-guess" type="text" inputmode="numeric" maxlength="4" size="5" dir="ltr" autocomplete="off" placeholder="مثلاً ۲"></label><button type="submit" data-action="guess">ثبت تخمین</button></form></div>
<div class="lab-controls"><button type="button" data-action="prev">گام قبل</button><button type="button" data-action="next">گام بعد</button><button type="button" data-action="full">ماتریس کامل</button><button type="button" data-action="finish">برگشت کامل و جدول هزینه</button><button type="button" data-action="reset">از نو</button></div>
<p class="lab-status" role="status" aria-atomic="true"></p><p class="guess-check" role="status"></p></div>
<noscript><p>نمای خواندنی: ماتریس‌ها، مسیر برگشت و جدول هزینهٔ هر سه تمرین در ادامه آمده‌اند. برای حرکت گام‌به‌گام، جاوااسکریپت را روشن کن.</p></noscript>'''+''.join(sections)+'</div>')
