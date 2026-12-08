"""Build chapter 8 from the Persian lesson and its complete slide reference."""
import re
from html import escape
from bs4 import BeautifulSoup
from ch8_matrix import Matrix, cell_key, fa, matrix_table, quad, recap, workshop

BASE = 'supplements/ch8/'
TITLE = 'واژه‌نامه‌ها و بازیابی با تطبیق غیردقیق'
QA = [('اگر فقط مکان‌های TO و BE را داشته باشیم، آیا کل عبارت شش‌واژه‌ای ثابت می‌شود؟','خیر؛ مکان or و not و فاصله‌های نسبی همهٔ رخدادها نیز لازم است.'),('چرا moon در نامزدهای mon* دیده می‌شود؟','هر سه bigram را دارد، اما پیشوند mon را ندارد و در پالایش نهایی رد می‌شود.'),('آیا فاصلهٔ ۳ یعنی دقیقاً یک مسیر بهینه داریم؟','خیر. برای cat → catcat چند هم‌ترازی با سه درج وجود دارد.'),('چرا form را به تنهایی نمی‌توان غلط اعلام کرد؟','خودش واژهٔ معتبری است؛ بافتی مانند flew from munich به تصمیم کمک می‌کند.')]
SECTIONS = [('foundations',10),('dictionary',21),('wildcards',34),('edit-distance',54),('distance-lab',99),('spelling',107),('soundex',115)]
GUIDES = [(1, 34), (35, 54), (55, 99), (100, 115)]


def guide_file(start, end):
    return f'slides-{start:02d}-{end}.md'


def guide_resources():
    rows = ''.join(f'<li><a href="chapter-8.html#source-{start}">مطالعهٔ اسلایدهای {fa(start)} تا {fa(end)}</a> · '
                   f'<a href="{BASE}{guide_file(start,end)}" download>دریافت متن راهنما</a></li>' for start,end in GUIDES)
    return ('<section id="ch8-guides"><h2>راهنمای فارسی فصل هشتم، اسلاید به اسلاید</h2>'
            '<p>هر توضیح را همراه متن یا شکل اصلی همان اسلاید بخوانید.</p><ul>' + rows
            + f'</ul><a href="{BASE}chapter-03.md" download>دریافت متن مرجع درس ۳ (Markdown)</a></section>')


NOTES = {
    'edit-distance': (84, 'readable-84', 'هزینهٔ عمل‌ها و جای چهار عدد در خانه'),
    'distance-lab': (86, '1000027286', 'بازگشت از انتهای ماتریس و ثبت عمل و هزینه'),
    'spelling': (87, '1000027287', 'مثال bordroom و ساخت نامزد با bigram'),
    'soundex': (88, 'readable-88', 'نگاشت Soundex و نمونهٔ HERMAN'),
}


def quiz():
    return ''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in QA)


def notes_gallery(section=None):
    cards = []
    for key, (num, view, label) in NOTES.items():
        if section and key != section:
            continue
        src = f'{BASE}notes/{view}.webp'
        original = f'{BASE}notes/10000272{num}.webp'
        cards.append(f'<figure><a href="{src}"><img src="{src}" alt="عکس جزوه: {label}" loading="lazy"></a>'
                     f'<figcaption>{label} · <a href="{original}">فایل اصلی عکس</a></figcaption></figure>')
    content = ''.join(cards)
    return f'<details class="class-note"><summary>عکس جزوهٔ کلاس · {NOTES[section][2]}</summary>{content}</details>' if section in NOTES else content


def lesson_html(md, text):
    soup = BeautifulSoup(md(text), 'html.parser')
    for table in soup.select('table'):
        region = soup.new_tag('div', attrs={'class': 'table-scroll', 'tabindex': '0'})
        table.wrap(region)
        for th in table.select('thead th'):
            th['scope'] = 'col'
    return str(soup)


def original_slides(base, md):
    src = (base/'chapter-03.md').read_text()
    annex = BeautifulSoup(md(src.split('## پیوست مرجع:', 1)[1]), 'html.parser')
    originals = {}
    for h in annex.select('h3'):
        num = int(h.get_text().split()[-1]); parts = []
        for el in h.next_siblings:
            if el.name == 'h3': break
            if not el.name: continue
            for img in el.select('img'):
                assert (base/img['src']).is_file(), img['src']
                img['src'] = BASE + img['src']; img['loading'] = 'lazy'
                img.wrap(annex.new_tag('a', href=img['src']))
            # Source prose is not program code. Preserve lines and signs verbatim.
            if el.name == 'pre' and el.code:
                el.name = 'div'; el['class'] = 'original-text'; el['dir'] = 'ltr'; el['lang'] = 'en'
                el.code.unwrap()
            parts.append(str(el))
        originals[num] = ''.join(parts)
    assert set(originals) == set(range(1, 116))
    return originals


def load_guides(base, md):
    guides = {}
    for start, end in GUIDES:
        path = base/guide_file(start,end)
        seen = []
        for chunk in re.split(r'^## ', path.read_text(), flags=re.M)[1:]:
            heading, text = chunk.split('\n', 1)
            raw_num, title = heading.split(' | ', 1)
            num = int(raw_num)
            if num in guides or not title.strip() or not text.strip():
                raise ValueError(f'{path}: duplicate or empty guide {num}')
            guides[num] = title.strip(), lesson_html(md, text.strip())
            seen.append(num)
        if seen != list(range(start,end+1)):
            raise ValueError(f'{path}: expected guides {start}–{end} in order')
    return guides


def study_slides(start, end, guides, originals, additions):
    groups = {35: 'هدف و کاربرد تصحیح', 41: 'عملیات و ساخت ماتریس', 51: 'از الگوریتم تا تمرین',
              55: 'مقداردهی مرزها و محاسبهٔ خانه‌ها', 89: 'بازسازی جدول عملیات', 95: 'مقایسهٔ چهار مسیر هم‌هزینه'}
    parts = [f'<div class="slide-guide"><h3>راهنمای اسلایدهای {fa(start)} تا {fa(end)}</h3><p>عنوان هر اسلاید را باز کن تا توضیح فارسی و منبع همان اسلاید را کنار هم بخوانی.</p>']
    for num in range(start, end+1):
        title, html = guides[num]
        if num in groups: parts.append(f'<h4>{groups[num]}</h4>')
        parts.append(f'<details class="study-slide" id="source-{num}"><summary><span class="slide-num">{fa(num)}</span> {escape(title)}</summary>'
                     + html + additions.get(num, '') + '<details class="original" open><summary>منبع اصلی همین اسلاید</summary>'
                     + originals[num] + '</details></details>')
    return ''.join(parts) + '</div>'


def build(root, md, shell):
    base = root/BASE; originals = original_slides(base, md)
    guides = load_guides(base, md)
    if guides.keys() != originals.keys():
        raise ValueError('Guide/source slide numbers differ')
    cats, oslo = Matrix('cats', 'fast'), Matrix('OSLO', 'SNOW')
    additions = {42: matrix_table(cats, 'plain'), 48: cell_key() + matrix_table(cats),
                 49: cell_key() + '<div class="cell-sample">' + quad(cats,(2,2)) + '</div>',
                 50: matrix_table(cats, path=True), 88: matrix_table(oslo, 'plain'), 94: recap(oslo)}
    search_guides = [dict(title=f'اسلاید {fa(n)} · {title}', text=BeautifulSoup(html, 'html.parser').get_text(' ', strip=True),
                          slide=n, anchor=f'source-{n}') for n,(title,html) in guides.items()]
    chunks = (base/'lesson.md').read_text().split('### ')[1:]
    assert len(chunks) == len(SECTIONS)
    topics, sections, toc = [], [], []
    start = 1
    for number, (chunk, (slug, end)) in enumerate(zip(chunks, SECTIONS), 1):
        heading, text = chunk.split('\n', 1); html = lesson_html(md, text.strip())
        source = study_slides(start, end, guides, originals, additions)
        topics.append(dict(title=heading,text=BeautifulSoup(html,'html.parser').get_text(' ',strip=True),slide=number))
        toc.append(f'<a href="#{slug}">{heading}</a>')
        demo = {'foundations':'<div id="tokens"></div>','soundex':'<div id="sound-lab"></div>'}.get(slug,'')
        if slug == 'distance-lab': demo = workshop()
        note = notes_gallery(slug) if slug in NOTES else ''
        sections.append(f'<section id="{slug}"><h2 id="slide-{number}">{heading}</h2>{html}{demo}{note}{source}</section>'); start = end+1
    body = ('<main class="reading-layout"><aside class="toc"><span class="eyebrow">در این فصل</span>' + ''.join(toc)
            + '</aside><article class="lesson tolerant"><span class="eyebrow">فصل ۸ سایت · درس ۳ منبع</span><h1>' + TITLE
            + '</h1><p class="source-note">منبع: درس Dictionaries and tolerant retrieval از Hinrich Schütze و Christina Lioma. متن و شکل‌های اصلی و عکس‌های جزوه کنار مبحث مربوط باز می‌شوند.</p><p>اگر کاربر <bdi>mon*</bdi> یا <bdi>informaton</bdi> را بنویسد، موتور جست‌وجو چطور از این ورودی به واژه و از واژه به سند می‌رسد؟</p><button class="print-button" onclick="window.print()">چاپ / ذخیره PDF</button>'
            + ''.join(sections) + '<section class="self-test"><h2>خودت را بسنج</h2>' + quiz()
            + '</section><label class="complete"><input type="checkbox" data-done="8"> این فصل را مطالعه کردم</label><div class="study-progress"><label for="meter8" data-progress-label>پیشرفت مطالعه</label><progress id="meter8" data-study-meter max="8" value="0"></progress><small data-progress-note></small></div><nav class="chapter-nav"><a href="chapter-7.html">→ فصل قبل</a><a href="review.html">مرور نهایی ←</a></nav></article></main>')
    (root/'chapter-8.html').write_text(shell(TITLE,body,f'<link rel="stylesheet" href="{BASE}lesson.css"><script defer src="progress.js"></script><script defer src="{BASE}lab.js"></script><script defer src="{BASE}matrix-lab.js"></script>'))
    return dict(id=8,title=TITLE,url='chapter-8.html',description='از واژه‌های نامزد تا اصلاح املا و بازیابی آوایی',topics=topics,guides=search_guides)
