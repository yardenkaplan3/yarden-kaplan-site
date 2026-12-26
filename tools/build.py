#!/usr/bin/env python3
"""Builds the live site from src/site.html.

src/site.html holds every page as <section class="page" id="...">.
This script writes one real HTML file per page (index.html, packages/index.html, ...)
with its own title, description, canonical URL and structured data, so Google can
index each page separately. Edit src/site.html, then run:  python3 tools/build.py
"""
import re, json, os, datetime, urllib.parse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = 'https://yardenkaplan.co.il'
BRAND = 'ירדן קפלן'

# id: (path, title, description, og image)
PAGES = {
 'home': ('/', 'ירדן קפלן | צלמת הריון, משפחה וילדים בשרון',
   'ירדן קפלן, צלמת הריון, משפחה וילדים בשרון, מהרצליה ועד זכרון יעקב. צילומי דוקו ופיין ארט בים, בטבע ובבית. Top 35 World Children Photographer.', 'hero.jpg'),
 'pregnancy': ('/pregnancy-photography/', 'צילומי הריון בשרון ובים | צלמת הריון ירדן קפלן',
   'צילומי הריון בים, בשדה ובבית, מהרצליה ועד זכרון יעקב. צילומי הריון בסגנון דוקו ופיין ארט, עם בן הזוג והילדים. מ־2,500 ₪. ניתן לחלק עד 12 תשלומים.', 'doco11.jpg'),
 'family': ('/family-photography/', 'צילומי משפחה בשרון, בים ובבית | ירדן קפלן',
   'צילומי משפחה טבעיים ומרגשים בים, בטבע ובבית, באזור השרון. ילדים בתנועה, חיבוקים ורגעים אמיתיים. חבילות מ־2,500 ₪. ניתן לחלק עד 12 תשלומים.', 'doco48.jpg'),
 'kids': ('/kids-photography/', 'צילומי ילדים | צלמת ילדים ירדן קפלן, Top 35 בעולם',
   'צילומי ילדים בים, בטבע ובבית, בסגנון דוקו ופיין ארט. ירדן קפלן נבחרה לאחת מ־35 צלמי הילדים הטובים בעולם בתחרות 35AWARDS.', 'doco38.jpg'),
 'gallery': ('/gallery/', 'גלריה: צילומי הריון, משפחה וילדים | ירדן קפלן',
   'תמונות מסשנים אמיתיים: צילומי הריון, משפחה וילדים בסגנון דוקו ופיין ארט, בים, בטבע ובבית.', 'cat-gallery.jpg'),
 'about': ('/about/', 'אודות ירדן קפלן | צלמת הריון, משפחה וילדים',
   'נעים מאוד, אני ירדן קפלן, צלמת הריון, משפחה וילדים ואמא לשלוש בנות. נבחרתי לאחת מ־35 צלמי הילדים הטובים בעולם.', 'new39.jpg'),
 'reviews': ('/reviews/', 'המלצות על ירדן קפלן | צלמת משפחה והריון',
   'מה משפחות כתבו לי אחרי צילומי המשפחה וההריון, בוואטסאפ ובפייסבוק.', 'cat-reviews.jpg'),
 'packages': ('/packages/', 'מחירים וחבילות לצילומי הריון ומשפחה | ירדן קפלן',
   'חבילות צילומי משפחה, הריון וילדים בסגנון דוקו ופיין ארט, מ־2,500 ₪. ניתן לחלק עד 12 תשלומים, עד 3 ללא ריבית.', 'cat-packages.jpg'),
 'faq': ('/faq/', 'שאלות ותשובות על צילומי משפחה והריון | ירדן קפלן',
   'מה ללבוש לצילומי משפחה, איפה מצלמים, מה עושים כשהילדים לא רוצים להצטלם ועוד שאלות נפוצות.', 'cat-faq.jpg'),
 'photographers': ('/photographers/', 'מנטורינג וסדנאות צילום לצלמות | ירדן קפלן',
   'מנטורינג אישי בצילום, סדנאות LUMA Academy וסרטוני עריכה לצלמות משפחה וילדים.', 'cat-photographers.jpg'),
 'blog': ('/blog/', 'בלוג | ירדן קפלן, צלמת משפחה וילדים',
   'סיפורים מאחורי הצילומים, על אימהות, משפחה וצילום.', 'cat-blog.jpg'),
 'blog-gali': ('/blog/gali/', 'עם גלי נולדה גם ירדן חדשה | הבלוג של ירדן קפלן',
   'על ההריון עם גלי, על הפגייה ועל איך היא לימדה אותי לשחרר שליטה, בחיים ובצילום.', 'blog/gali-jump.jpg'),
 'blog-fear': ('/blog/fear/', 'הפחד שבהצלחה | הבלוג של ירדן קפלן',
   'על התקופה שבה היומן שלי היה מלא כמעט שנה קדימה, ולמה דווקא ההצלחה התחילה להפחיד אותי.', 'blog/fear-girls.jpg'),
 'privacy': ('/privacy/', 'מדיניות פרטיות ועוגיות | ירדן קפלן',
   'איזה מידע נאסף באתר של ירדן קפלן, איך משתמשים בעוגיות ובנתוני גלישה, ואיך לשנות את ההסכמה.', None),
 'contact': ('/contact/', 'צרו קשר לשריון צילומים | ירדן קפלן',
   'לשריון צילומי הריון, משפחה וילדים: וואטסאפ 052-6220060. מקדמה 600 ₪, מומלץ לשריין כחצי שנה מראש.', 'cat-contact.jpg'),
}
CRUMB = {'home': 'בית', 'pregnancy': 'צילומי הריון', 'family': 'צילומי משפחה', 'kids': 'צילומי ילדים',
         'gallery': 'גלריה', 'about': 'אודות', 'reviews': 'המלצות', 'packages': 'חבילות ומחירים',
         'faq': 'שאלות ותשובות', 'photographers': 'לצלמים', 'blog': 'בלוג', 'contact': 'צרו קשר', 'privacy': 'מדיניות פרטיות'}
# stand-alone pages with their own design: source file -> path. Copied as is.
STANDALONE = {'src/workshop.html': '/workshop/', 'src/workshop-en.html': '/workshop/en/'}
LINKS = {k: v[0] for k, v in PAGES.items()}
LINKS['fineart'] = '/gallery/#fineart'

BUSINESS = {
 "@context": "https://schema.org", "@type": "ProfessionalService", "@id": SITE + "/#business",
 "name": "Yarden Kaplan Photography", "alternateName": ["ירדן קפלן", "ירדן קפלן צלמת"],
 "url": SITE + "/", "logo": SITE + "/img/logo-dark.png", "image": SITE + "/img/hero.jpg",
 "description": "צלמת הריון, משפחה וילדים בשרון. צילומי דוקו ופיין ארט בים, בטבע ובבית.",
 "telephone": "+972-52-622-0060", "priceRange": "₪2,500–₪5,500",
 "areaServed": ["הרצליה", "רעננה", "כפר סבא", "הוד השרון", "נתניה", "חדרה", "פרדס חנה-כרכור", "קיסריה", "בנימינה", "זכרון יעקב", "השרון"],
 "address": {"@type": "PostalAddress", "addressLocality": "פרדס חנה-כרכור", "addressCountry": "IL"},
 "founder": {"@type": "Person", "name": "ירדן קפלן", "alternateName": "Yarden Kaplan", "jobTitle": "צלמת הריון, משפחה וילדים",
             "award": ["35AWARDS 2021 – TOP 35 Children Photographers", "35AWARDS Child Portrait 2020 – TOP 35"]},
 "knowsAbout": ["צילומי הריון", "צילומי משפחה", "צילומי ילדים", "צילומי תינוקות", "צילומי דוקו", "צילומי פיין ארט"],
 "hasOfferCatalog": {"@type": "OfferCatalog", "name": "חבילות צילום", "itemListElement": [
   {"@type": "Offer", "name": "צילומי דוקו · שעה", "price": "2500", "priceCurrency": "ILS"},
   {"@type": "Offer", "name": "צילומי דוקו · שעה וחצי", "price": "3000", "priceCurrency": "ILS"},
   {"@type": "Offer", "name": "פיין ארט · חבילה קלאסית", "price": "2500", "priceCurrency": "ILS"},
   {"@type": "Offer", "name": "פיין ארט · חבילת פרימיום", "price": "3000", "priceCurrency": "ILS"},
   {"@type": "Offer", "name": "צילומי לידה · לידה טבעית", "price": "5500", "priceCurrency": "ILS"},
   {"@type": "Offer", "name": "צילומי לידה · ניתוח קיסרי", "price": "3500", "priceCurrency": "ILS"}]},
 "sameAs": ["https://www.instagram.com/yarden_kaplan_photography/"]
}


def ld(o):
    return '<script type="application/ld+json">' + json.dumps(o, ensure_ascii=False) + '</script>'


def main():
    src = open(os.path.join(ROOT, 'src/site.html'), encoding='utf-8').read()
    secs = list(re.finditer(r'<section class="page" id="([^"]+)">.*?</section>\n', src, re.S))
    pre, post = src[:secs[0].start()], src[secs[-1].end():]
    # drop the "<!-- ==== X ==== -->" comment right before the first section from pre
    sections = {m.group(1): m.group(0) for m in secs}
    # pages share styles that were written inside other pages: collect every
    # section <style> into the head (same cascade order as the one-page site)
    css = []
    for a, b in zip(secs, secs[1:]):  # styles that sit between two sections
        css += re.findall(r'<style>.*?</style>', src[a.end():b.start()], re.S)
    for k in sections:
        css += re.findall(r'<style>.*?</style>', sections[k], re.S)
        sections[k] = re.sub(r'<style>.*?</style>\n?', '', sections[k], flags=re.S)
    seen = []
    for c in css:
        if c not in seen: seen.append(c)
    pre = pre.replace('</head>', '\n'.join(seen) + '\n</head>', 1)
    assert set(sections) == set(PAGES), (set(sections) ^ set(PAGES))

    faq_ld = re.search(r'<script type="application/ld\+json">\{"@context": "https://schema.org", "@type": "FAQPage".*?</script>\n', pre, re.S).group(0)
    pre = pre.replace(faq_ld, '')
    pre = re.sub(r'<script type="application/ld\+json">\{"@context":"https://schema.org","@type":"ProfessionalService".*?</script>\n', '', pre, flags=re.S)
    hcat = re.search(r'<nav class="hcat wrap".*?</nav>', sections['home'], re.S).group(0)
    today = datetime.date.today().isoformat()

    def links(h):
        h = re.sub(r'href="#contact" data-pkg="([^"]+)"',
                   lambda m: f'href="/contact/?pkg={urllib.parse.quote(m.group(1))}" data-pkg="{m.group(1)}"', h)
        h = re.sub(r'href="#([\w-]+)"', lambda m: f'href="{LINKS[m.group(1)]}" data-p="{m.group(1)}"' if m.group(1) in LINKS else m.group(0), h)
        h = h.replace('src="img/', 'src="/img/').replace('href="img/', 'href="/img/')
        h = h.replace("'_blob/'+", "'/_blob/'+").replace(":'img/'+", ":'/img/'+")
        return h

    for pid, (path, title, desc, img) in PAGES.items():
        url = SITE + path
        head = pre
        head = re.sub(r'<title>.*?</title>', f'<title>{title}</title>', head)
        head = re.sub(r'<meta name="description" content="[^"]*">', f'<meta name="description" content="{desc}">', head)
        head = re.sub(r'<meta property="og:title" content="[^"]*">', f'<meta property="og:title" content="{title}">', head)
        head = re.sub(r'<meta property="og:description" content="[^"]*">', f'<meta property="og:description" content="{desc}">', head)
        head = re.sub(r'<link rel="canonical" href="[^"]*">', f'<link rel="canonical" href="{url}">', head)
        head = re.sub(r'<meta property="og:url" content="[^"]*">', f'<meta property="og:url" content="{url}">', head)
        if img:
            head = re.sub(r'<meta property="og:image" content="[^"]*">', f'<meta property="og:image" content="{SITE}/img/{img}">', head)
        if pid.startswith('blog-'):
            head = head.replace('<meta property="og:type" content="website">', '<meta property="og:type" content="article">')
        extra = [ld(BUSINESS)]
        if pid == 'home':
            extra.append(ld({"@context": "https://schema.org", "@type": "WebSite", "name": "Yarden Kaplan Photography", "alternateName": BRAND, "url": SITE + "/", "inLanguage": "he"}))
        else:
            items = [("בית", SITE + "/")]
            if pid.startswith('blog-'):
                items.append(("בלוג", SITE + "/blog/"))
                items.append((title.split(' | ')[0], url))
            else:
                items.append((CRUMB[pid], url))
            extra.append(ld({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
                {"@type": "ListItem", "position": i + 1, "name": n, "item": u} for i, (n, u) in enumerate(items)]}))
        if pid.startswith('blog-'):
            extra.append(ld({"@context": "https://schema.org", "@type": "BlogPosting", "headline": title.split(' | ')[0],
                             "description": desc, "inLanguage": "he", "mainEntityOfPage": url,
                             "image": SITE + "/img/" + (img or "hero.jpg"),
                             "author": {"@type": "Person", "name": "ירדן קפלן", "url": SITE + "/about/"},
                             "publisher": {"@id": SITE + "/#business"}}))
        if pid == 'faq':
            extra.append(faq_ld.strip())
        extra.append('<script>window.PATHS=' + json.dumps(LINKS) + '</script>')
        head = head.replace('</head>', '\n'.join(extra) + '\n</head>', 1)
        head = head.replace('<body>', f'<body data-page="{pid}">', 1)
        mini = '' if pid == 'home' else hcat.replace('aria-label="קטגוריות באתר"', 'aria-label="ניווט מהיר"').replace('loading="eager"', 'loading="lazy"')
        head = head.replace('<div class="hmini off" id="hmini"></div>', f'<div class="hmini" id="hmini">{mini}</div>' if mini else '')
        body = sections[pid].replace('<section class="page"', '<section class="page on"', 1)
        html = links(head + body + post)
        out = os.path.join(ROOT, path.strip('/'), 'index.html') if path != '/' else os.path.join(ROOT, 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8').write(html)

    sm = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for pid, (path, *_ ) in PAGES.items():
        pr = '1.0' if pid == 'home' else '0.9' if pid in ('pregnancy', 'family', 'kids', 'packages') else '0.7'
        sm.append(f'  <url><loc>{SITE}{path}</loc><lastmod>{today}</lastmod><priority>{pr}</priority></url>')
    for f, path in STANDALONE.items():
        out = os.path.join(ROOT, path.strip('/'), 'index.html')
        os.makedirs(os.path.dirname(out), exist_ok=True)
        open(out, 'w', encoding='utf-8').write(open(os.path.join(ROOT, f), encoding='utf-8').read())
        sm.append(f'  <url><loc>{SITE}{path}</loc><lastmod>{today}</lastmod><priority>0.9</priority></url>')
    sm.append('</urlset>')
    open(os.path.join(ROOT, 'sitemap.xml'), 'w').write('\n'.join(sm) + '\n')
    open(os.path.join(ROOT, '404.html'), 'w').write('<!DOCTYPE html><html lang="he" dir="rtl"><head><meta charset="utf-8"><meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=/"><title>ירדן קפלן</title></head><body><a href="/">לעמוד הבית</a></body></html>\n')
    print('built', len(PAGES), 'pages')


if __name__ == '__main__':
    main()
