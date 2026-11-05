#!/usr/bin/env python3
"""Baut die Academy-Seiten tokenized/index.html (DE) und tokenized/en/index.html (EN)
aus tokenized/data/catalog.json. Aufruf: python3 tokenized/build.py
Option --preview DIR: zusätzlich eine flache Vorschau (index.html = DE, en.html = EN) in DIR."""
import json, html, sys, os, shutil, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = json.loads((ROOT / 'data' / 'catalog.json').read_text(encoding='utf-8'))
DRAFT = True  # Vorschau-Hinweis und noindex, bis Rolf freigibt

def e(s): return html.escape(s or '', quote=True)

LEVEL = {'basic': {'de': 'Basic · Einsteiger', 'en': 'Basic · beginner'},
         'advanced': {'de': 'Advanced · Fortgeschritten', 'en': 'Advanced · intermediate'},
         'champion': {'de': 'Champion · Profi', 'en': 'Champion · expert'}}
SERIES = {'core': {'de': 'Kernkurs', 'en': 'Core course'}, 'practice': {'de': 'Praxis-Minikurs', 'en': 'Practical mini-course'},
          'pro': {'de': 'Profi-Masterclass', 'en': 'Pro masterclass'}, 'legal': {'de': 'Rechtsrahmen', 'en': 'Legal framework'}}

# Texte, die das Skript im Browser braucht
I18N = {
 'atLaunch': {'de': 'Ab 1. Jan. 2027', 'en': 'From 1 Jan 2027'},
 'stNew': {'de': 'Neu', 'en': 'New'}, 'stLive': {'de': 'Verfügbar', 'en': 'Available'},
 'from': {'de': 'Ab', 'en': 'From'}, 'soon': {'de': 'Demnächst', 'en': 'Coming soon'},
 'book': {'de': 'Jetzt buchen', 'en': 'Book now'}, 'inSub': {'de': 'Im Abo starten', 'en': 'Start with a plan'},
 'reserve': {'de': 'Vormerken', 'en': 'Reserve'}, 'reservePlan': {'de': 'Mit Gründerpreis vormerken', 'en': 'Reserve founder price'},
 'count': {'de': '{n} von {t} Kursen', 'en': '{n} of {t} courses'},
 'since': {'de': 'Neu seit', 'en': 'New since'}, 'startsOn': {'de': 'Start am', 'en': 'Starts on'},
 'newSince': {'de': 'Freigeschaltet am', 'en': 'Released on'},
 'tagNews': {'de': 'Neu', 'en': 'New'}, 'tagOffer': {'de': 'Angebot', 'en': 'Offer'},
 'toCatalog': {'de': 'Zum Katalog', 'en': 'See catalogue'}, 'toJoin': {'de': 'Eintragen', 'en': 'Sign up'},
 'toCourse': {'de': 'Zum Kurs', 'en': 'View course'},
 'countdown': {'de': 'Noch {n} Tage bis zum Start am {d}', 'en': '{n} days until launch on {d}'},
 'nextCourse': {'de': 'Nächster neuer Kurs: {c}, am {d}', 'en': 'Next new course: {c}, on {d}'},
 'tierName': {k: {'de': v['de'].split(' · ')[0], 'en': v['en'].split(' · ')[0]} for k, v in LEVEL.items()},
 'mailSubject': {'de': 'Tokenized Academy: Warteliste', 'en': 'Tokenized Academy: waitlist'},
 'mailBody': {'de': 'Bitte tragen Sie mich auf die Warteliste der Tokenized Academy ein.\n\nName: {name}\nE-Mail: {mail}\nInteresse: {i}\nSprache: {lang}\n\nIch bin einverstanden, E-Mails der BLU-BRAIN GmbH zur Academy zu erhalten. Abmeldung jederzeit möglich.',
              'en': 'Please add me to the Tokenized Academy waitlist.\n\nName: {name}\nEmail: {mail}\nInterest: {i}\nLanguage: {lang}\n\nI agree to receive emails about the Academy from BLU-BRAIN GmbH. I can unsubscribe at any time.'},
}

TXT = {
 'de': dict(
  lang='de-CH', title='Tokenized Academy: Kurse zu DeFi, Stablecoins und Tokenisierung', other='en/', other_label='English',
  desc='Online-Akademie für digitale Finanzen der BLU-BRAIN GmbH: 34 Kurse von «Welches Wallet passt zu mir?» bis zur Strukturierung von RWA-Projekten, auf Deutsch und Englisch.',
  draft='Vorschau, noch nicht veröffentlicht. Preise sind Startvorschläge, Zahlung und E-Mail-Versand sind noch nicht verbunden.',
  sub='Akademie Digitale Finanzen', nav=['Kurse', 'Abos', 'Individuell', 'Cases', 'Bücher'], join='Warteliste',
  eyebrow='Online-Akademie · Deutsch und Englisch',
  h1='Digitale Finanzen <em>verstehen, sicher nutzen,</em> selbst gestalten.',
  lead='Von «Welches Wallet passt zu mir?» bis zur Strukturierung tokenisierter Projekte: ein Curriculum aus eigenen Büchern, mit aktuellen Fällen, Übungen ohne echtes Geld und Zertifikat. Reine Bildung, keine Anlageberatung.',
  cta1='Kurskatalog ansehen', cta2='Gratis-Starterpaket',
  stats=[('34', 'Kurse'), ('3', 'Stufen bis Profi'), ('3', 'neue Cases pro Woche'), ('1', 'neuer Kurs pro Monat')],
  neu_e='Neu und demnächst', neu_h='Was gerade dazukommt',
  kat_e='Kurskatalog', kat_h='Alle Kurse auf einen Blick',
  kat_lead='Jeder Kurs mit Lektionsvideo, Lesetext, Quiz «Was würden Sie tun?», Checkliste und KI-Tutor. Höhere Stufen enthalten alle Kurse der tieferen.',
  all='Alle', series_all='Alle Reihen', search='Kurs suchen, z. B. Wallet, MiCA, Steuern', avail='Nur verfügbare',
  in_sub='Im Abo', single='einzeln',
  ways_e='Drei Wege zu lernen', ways_h='Einzelthema, Standardkurs oder ganz nach Mass',
  ways=[('Einzelthema', 'ab CHF 9', 'Ein Minikurs zu genau einer Frage, 30–90 Minuten, dauerhaft verfügbar. Der Preis wird angerechnet, wenn Sie innert 30 Tagen ein Abo buchen.', 'Einzelthemen ansehen', '#katalog'),
        ('Standardkurs', 'im Abo', 'Die Kurse aus dem Katalog mit breiter Grundlage, 1–8 Wochen. Lehrgänge mit Prüfung und Zertifikat, einzeln ab CHF 90.', 'Abos vergleichen', '#abos'),
        ('Individueller Kurs', 'ab CHF 490', 'Ab Advanced: ein Schulungsplan auf Ihr Ziel zugeschnitten, aus Katalog-Bausteinen und neuen Modulen, 2–6 Wochen.', 'Kurs anfragen', '#individuell')],
  abo_e='Abos', abo_h='Die passende Stufe für Ihr Niveau',
  abo_note='Upgrade jederzeit, der Preisunterschied wird anteilig verrechnet. Monatlich kündbar über das Kundenportal. Zahlung mit Karte oder TWINT über Stripe. Firmenabo für bis zu 5 Personen CHF 1\'500 pro Jahr.',
  featured='Beliebt',
  ind_e='Individuell à la carte', ind_h='Ihr eigener Kurs, in 5 Werktagen geplant',
  ind_steps=['Formular: Thema, Ziel, Rolle, Vorwissen, Zeitbudget', 'Einstufung mit kurzem Test und Rückfrage', 'Schulungsplan innert 5 Werktagen, von Rolf freigegeben', 'Durchlaufen mit Wochenzielen, KI-Tutor und 1–2 Live-Sessions', 'Transferaufgabe und Spezialisierungsnachweis'],
  ind_cta='Individuellen Kurs anfragen', ind_mail_subject='Anfrage individueller Kurs',
  ind_note='Auch der individuelle Kurs ist Bildung: Die Academy prüft keine echten Wallets oder Systeme und empfiehlt keine Anlagen.',
  cases_e='Case-Bibliothek', cases_h='Aktuelle Fälle, innert Tagen aufbereitet',
  cases_lead='Jeder Case fragt «Wie hätten Sie entschieden?» und beantwortet das begründet. Die neuesten Fälle in Vorbereitung:',
  books_e='Die Bücher zur Academy', books_h='Das Curriculum stammt aus der eigenen Buchreihe', book_btn='Bei Amazon ansehen',
  join_e='Warteliste und Starterpaket', join_h='Gratis einsteigen, vor allen anderen informiert',
  join_lead='Tragen Sie sich ein und erhalten Sie das Starterpaket mit Einstufungstest, Glossar und Checkliste Wallet-Sicherheit. Wer sich vor dem Start einträgt, bekommt das erste Jahr zum halben Preis.',
  f_name='Vorname', f_mail='E-Mail', f_int='Interesse', f_lang='Sprache der Kurse', f_lang_opts=[('de', 'Deutsch'), ('en', 'Englisch')],
  f_consent='Ich möchte E-Mails der BLU-BRAIN GmbH zur Academy erhalten (Starterpaket, Start, neue Kurse und Angebote). Abmeldung jederzeit über den Link in jeder E-Mail.',
  f_btn='Eintragen', f_hint='Sie erhalten zuerst eine E-Mail zur Bestätigung (Double-Opt-in).', f_ok='Danke! Ihr E-Mail-Programm öffnet sich mit der vorbereiteten Anmeldung.',
  int_opts=[('starter', 'Starterpaket und Warteliste'), ('basic', 'Abo Basic'), ('advanced', 'Abo Advanced'), ('champion', 'Abo Champion'), ('individuell', 'Individueller Kurs'), ('firma', 'Firmenabo')],
  faq_h='Häufige Fragen',
  faq=[('Ist das Anlageberatung?', 'Nein. Die Academy ist reine Bildung. Sie erklärt Mechanismen, Risiken und Regeln, empfiehlt keine Anlagen und vermittelt keine Produkte.'),
       ('Wann geht es los?', 'Am 1. Januar 2027 mit Grundkurs, Zertifikatslehrgang, den ersten Praxis-Minikursen und rund 40 Cases. Danach erscheint jeden Monat ein neuer Kurs.'),
       ('In welcher Sprache?', 'Alle Kurse auf Deutsch und Englisch. Der KI-Tutor antwortet in der Sprache Ihrer Frage.'),
       ('Wie bezahle ich und wie kündige ich?', 'Mit Karte oder TWINT über Stripe, monatlich oder jährlich. Kündigen können Sie jederzeit selbst im Kundenportal.'),
       ('Brauche ich Vorwissen?', 'Nein. Der Einstufungstest in der Lobby empfiehlt Ihnen die passende Stufe.')],
  disclaimer='Die Inhalte dienen ausschliesslich der Bildung und stellen keine Anlage-, Rechts- oder Steuerberatung dar. Avatar und KI-Tutor sind als KI gekennzeichnet.',
  foot='© 2026 BLU-BRAIN GmbH, Basel', imp='Impressum', dat='Datenschutz', home='blu-brain.ch'),
 'en': dict(
  lang='en', title='Tokenized Academy: courses on DeFi, stablecoins and tokenization', other='../', other_label='Deutsch',
  desc='Online academy for digital finance by BLU-BRAIN GmbH: 34 courses from "Which wallet is right for me?" to structuring RWA projects, in English and German.',
  draft='Preview, not published yet. Prices are initial proposals; payment and email are not connected yet.',
  sub='Academy for digital finance', nav=['Courses', 'Plans', 'Custom', 'Cases', 'Books'], join='Waitlist',
  eyebrow='Online academy · English and German',
  h1='Digital finance: <em>understand it, use it safely,</em> shape it yourself.',
  lead='From "Which wallet is right for me?" to structuring tokenized projects: a curriculum built on our own books, with current cases, exercises without real money and a certificate. Education only, no investment advice.',
  cta1='Browse the catalogue', cta2='Free starter pack',
  stats=[('34', 'courses'), ('3', 'levels up to expert'), ('3', 'new cases per week'), ('1', 'new course per month')],
  neu_e='New and coming soon', neu_h='What is being added',
  kat_e='Course catalogue', kat_h='All courses at a glance',
  kat_lead='Every course comes with a lesson video, reading, a "What would you do?" quiz, a checklist and the AI tutor. Higher levels include every course of the lower ones.',
  all='All', series_all='All series', search='Search courses, e.g. wallet, MiCA, tax', avail='Available only',
  in_sub='Included in', single='single',
  ways_e='Three ways to learn', ways_h='Single topic, standard course or tailor-made',
  ways=[('Single topic', 'from CHF 9', 'A mini-course on one question, 30–90 minutes, yours to keep. The price is credited if you book a plan within 30 days.', 'See single topics', '#katalog'),
        ('Standard course', 'in your plan', 'Catalogue courses with a broad foundation, 1–8 weeks. Programmes with exam and certificate, single purchase from CHF 90.', 'Compare plans', '#abos'),
        ('Custom course', 'from CHF 490', 'From Advanced: a learning plan built around your goal from catalogue modules and new ones, 2–6 weeks.', 'Request a course', '#individuell')],
  abo_e='Plans', abo_h='The right level for you',
  abo_note='Upgrade at any time; the difference is prorated. Cancel monthly in the customer portal. Pay by card or TWINT via Stripe. Team plan for up to 5 people CHF 1,500 per year.',
  featured='Popular',
  ind_e='Custom, à la carte', ind_h='Your own course, planned in 5 working days',
  ind_steps=['Form: topic, goal, role, prior knowledge, weekly time', 'Placement with a short test and a follow-up', 'Learning plan within 5 working days, approved by Rolf', 'Work through it with weekly goals, AI tutor and 1–2 live sessions', 'Transfer task and specialisation certificate'],
  ind_cta='Request a custom course', ind_mail_subject='Custom course request',
  ind_note='Custom courses are education too: the Academy does not audit real wallets or systems and does not recommend investments.',
  cases_e='Case library', cases_h='Current cases, prepared within days',
  cases_lead='Every case asks "How would you have decided?" and answers it with reasons. The latest cases in preparation:',
  books_e='The books behind the Academy', books_h='The curriculum comes from our own book series', book_btn='View on Amazon',
  join_e='Waitlist and starter pack', join_h='Join for free and be the first to know',
  join_lead='Sign up and receive the starter pack with placement test, glossary and wallet security checklist. Everyone who joins before launch gets the first year at half price.',
  f_name='First name', f_mail='Email', f_int='Interest', f_lang='Course language', f_lang_opts=[('en', 'English'), ('de', 'German')],
  f_consent='I would like to receive emails about the Academy from BLU-BRAIN GmbH (starter pack, launch, new courses and offers). Unsubscribe at any time via the link in every email.',
  f_btn='Sign up', f_hint='You will first receive an email to confirm (double opt-in).', f_ok='Thank you! Your email app opens with the prepared sign-up.',
  int_opts=[('starter', 'Starter pack and waitlist'), ('basic', 'Basic plan'), ('advanced', 'Advanced plan'), ('champion', 'Champion plan'), ('individuell', 'Custom course'), ('firma', 'Team plan')],
  faq_h='Frequently asked questions',
  faq=[('Is this investment advice?', 'No. The Academy is education only. It explains mechanisms, risks and rules, does not recommend investments and does not sell financial products.'),
       ('When does it start?', 'On 1 January 2027 with the foundation course, the certificate programme, the first practical mini-courses and around 40 cases. A new course follows every month.'),
       ('Which language?', 'Every course is available in English and German. The AI tutor answers in the language of your question.'),
       ('How do I pay and cancel?', 'By card or TWINT via Stripe, monthly or yearly. You can cancel yourself at any time in the customer portal.'),
       ('Do I need prior knowledge?', 'No. The placement test in the lobby recommends the right level.')],
  disclaimer='All content is for educational purposes only and is not investment, legal or tax advice. The avatar and AI tutor are labelled as AI.',
  foot='© 2026 BLU-BRAIN GmbH, Basel, Switzerland', imp='Legal notice', dat='Privacy', home='blu-brain.ch'),
}

def course_card(c, L, t):
    tier = c['tier']
    price_top = f"{t['in_sub']} {tier.capitalize()}"
    single = f"{t['single']} {e(c['single'])}" if c.get('single') else ''
    chap = c['chapter'][L]
    meta = [e(c['lessons'][L])]
    if chap: meta.append(e(chap))
    if c.get('certificate'): meta.append('Zertifikat' if L == 'de' else 'Certificate')
    return f'''<article class="course" id="k-{e(c['code'])}" data-code="{e(c['code'])}" data-tier="{tier}" data-series="{c['series']}" data-release="{c['release']}" data-stripe="{e(c.get('stripe',''))}">
  <div class="top"><span class="code">{e(c['code'])}</span><span class="chip lv-{tier}">{e(LEVEL[tier][L])}</span><span class="status">{e(c['release'])}</span></div>
  <h3>{e(c['title'][L])}</h3>
  <p>{e(c['text'][L])}</p>
  <div class="meta"><span>{e(SERIES[c['series']][L])}</span>{''.join(f'<span>{m}</span>' for m in meta)}</div>
  <div class="buy"><span class="price"><b>{e(price_top)}</b>{single}</span><a class="btn small ghost" href="#warteliste" data-goatcounter-click="academy-kurs-{e(c['code'])}">{'Vormerken' if L=='de' else 'Reserve'}</a></div>
</article>'''

def page(L, assets, other_href, home):
    t = TXT[L]
    d = DATA
    cards = '\n'.join(course_card(c, L, t) for c in sorted(d['courses'], key=lambda c: (c['release'], c['code'])))
    tiers = ''
    for tr in d['tiers']:
        feat = ' featured' if tr.get('featured') else ''
        lbl = ('Gratis einsteigen' if L == 'de' else 'Join free') if tr['id'] == 'lobby' else ('Abo wählen' if L == 'de' else 'Choose plan')
        tiers += f'''<div class="box{feat}" data-flag="{e(t['featured'])}"><h3>{e(tr['name'][L])}</h3><p class="per">{e(tr['for'][L])}</p>
<div><span class="big">{e(tr['price'][L])}</span> <span class="per">{e(tr['per'][L])}</span></div>
<ul>{''.join(f'<li>{e(x)}</li>' for x in tr['items'][L])}</ul>
<a class="btn{' gold' if feat else ''}" href="#warteliste" data-plan="{tr['id']}" data-stripe="{e(tr.get('stripe',''))}" data-goatcounter-click="academy-abo-{tr['id']}">{lbl}</a></div>'''
    ways = ''.join(f'<div class="box"><p class="eyebrow">{e(p)}</p><h3>{e(h)}</h3><p>{e(x)}</p><a class="btn ghost" href="{href}">{e(b)}</a></div>' for h, p, x, b, href in t['ways'])
    books = d['books'] if L == 'de' else list(reversed(d['books']))
    books_html = ''.join(f'<div class="book"><p class="eyebrow" style="color:var(--gold)">{"Deutsch" if b["lang"]=="de" else "English"}</p><h3>{e(b["title"][L])}</h3><p>{e(b["text"][L])}</p><a class="btn gold" href="{e(b["url"])}" rel="noopener" data-goatcounter-click="academy-buch-{b["id"]}">{e(t["book_btn"])}</a></div>' for b in books)
    series_opts = ''.join(f'<option value="{k}">{e(v[L])}</option>' for k, v in SERIES.items())
    tier_btns = f'<button type="button" data-tier-btn="all" aria-pressed="true">{e(t["all"])}</button>' + ''.join(f'<button type="button" data-tier-btn="{k}" aria-pressed="false">{e(v[L])}</button>' for k, v in LEVEL.items())
    int_opts = ''.join(f'<option value="{v}">{e(x)}</option>' for v, x in t['int_opts']) + ''.join(f'<option value="{e(c["code"])}">{e(c["code"]+" "+c["title"][L])}</option>' for c in sorted(d['courses'], key=lambda c: c['code']))
    lang_opts = ''.join(f'<option value="{v}">{e(x)}</option>' for v, x in t['f_lang_opts'])
    faq = ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q, a in t['faq'])
    steps = ''.join(f'<li>{e(s)}</li>' for s in t['ind_steps'])
    mail_ind = f"mailto:{d['contact']}?subject={html.escape(t['ind_mail_subject'])}"
    stats = ''.join(f'<div class="stat"><strong>{a}</strong><span>{e(b)}</span></div>' for a, b in t['stats'])
    form_action = d['email'].get('form_action', '')
    action_attr = f' action="{e(form_action)}" method="post"' if form_action else ''
    js_data = {'launch': d['launch'], 'contact': d['contact'], 'i18n': I18N,
               'courses': [{'code': c['code'], 'release': c['release'], 'title': c['title']} for c in d['courses']],
               'offers': d['offers'], 'cases': d['cases']}
    js_json = json.dumps(js_data, ensure_ascii=False).replace('</', '<\\/')
    canon = 'https://blu-brain.ch/tokenized/' + ('en/' if L == 'en' else '')
    alt_de, alt_en = 'https://blu-brain.ch/tokenized/', 'https://blu-brain.ch/tokenized/en/'
    robots = '<meta name="robots" content="noindex, nofollow">\n' if DRAFT else ''
    draft = f'<div class="draft">{e(t["draft"])}</div>\n' if DRAFT else ''
    form_src = 'https://*.sibforms.com' if form_action else "'none'"
    ld = json.dumps({"@context": "https://schema.org", "@type": "EducationalOrganization", "name": "Tokenized Academy", "url": canon,
                     "parentOrganization": {"@type": "Organization", "name": "BLU-BRAIN GmbH", "url": "https://blu-brain.ch/"},
                     "hasCourse": [{"@type": "Course", "courseCode": c['code'], "name": c['title'][L], "description": c['text'][L], "inLanguage": ["de", "en"],
                                    "provider": {"@type": "Organization", "name": "BLU-BRAIN GmbH"}} for c in d['courses']]}, ensure_ascii=False)
    return f'''<!doctype html>
<html lang="{t['lang']}">
<head>
<meta charset="utf-8">
<meta http-equiv="Content-Security-Policy" content="default-src 'self'; script-src 'self' 'unsafe-inline' https://gc.zgo.at; style-src 'self' 'unsafe-inline'; img-src 'self' data: https://blubrain.goatcounter.com; font-src 'self'; connect-src https://blubrain.goatcounter.com; object-src 'none'; base-uri 'self'; form-action {form_src}">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
{robots}<title>{e(t['title'])}</title>
<meta name="description" content="{e(t['desc'])}">
<link rel="canonical" href="{canon}">
<link rel="alternate" hreflang="de" href="{alt_de}"><link rel="alternate" hreflang="en" href="{alt_en}">
<link rel="icon" href="{home}favicon.svg" type="image/svg+xml">
<meta name="theme-color" content="#12233F">
<meta property="og:title" content="{e(t['title'])}"><meta property="og:description" content="{e(t['desc'])}"><meta property="og:url" content="{canon}">
<link rel="stylesheet" href="{assets}academy.css">
<script type="application/ld+json">{ld}</script>
</head>
<body>
{draft}<header><div class="wrap nav">
  <a class="logo" href="#top">Tokenized <b>Academy</b><small>{e(t['sub'])} · BLU-BRAIN GmbH</small></a>
  <ul><li><a href="#katalog">{t['nav'][0]}</a></li><li><a href="#abos">{t['nav'][1]}</a></li><li><a href="#individuell">{t['nav'][2]}</a></li><li><a href="#cases">{t['nav'][3]}</a></li><li><a href="#buecher">{t['nav'][4]}</a></li></ul>
  <div class="nav-r"><a class="lang" href="{other_href}" hreflang="{'en' if L=='de' else 'de'}">{t['other_label']}</a><a class="btn small gold" href="#warteliste" data-goatcounter-click="academy-kopf-warteliste">{e(t['join'])}</a></div>
</div></header>
<main id="top">
<section class="hero"><div class="wrap">
  <p class="eyebrow" style="color:var(--gold)">{e(t['eyebrow'])}</p>
  <h1>{t['h1']}</h1>
  <p class="lead">{e(t['lead'])}</p>
  <div class="hero-actions"><a class="btn gold" href="#katalog">{e(t['cta1'])}</a><a class="btn ghost" href="#warteliste" data-goatcounter-click="academy-hero-starter">{e(t['cta2'])}</a></div>
  <div class="stats">{stats}</div>
  <div class="promo" id="promo" aria-live="polite"></div>
  <p class="countdown" id="countdown"></p>
</div></section>

<section id="neu"><div class="wrap">
  <p class="eyebrow">{e(t['neu_e'])}</p><h2>{e(t['neu_h'])}</h2>
  <div class="spot" id="spot"></div>
</div></section>

<section id="katalog" class="band"><div class="wrap">
  <p class="eyebrow">{e(t['kat_e'])}</p><h2>{e(t['kat_h'])}</h2>
  <p class="lead">{e(t['kat_lead'])}</p>
  <div class="tools">
    <div class="seg" role="group">{tier_btns}</div>
    <select id="series" aria-label="{e(t['series_all'])}"><option value="all">{e(t['series_all'])}</option>{series_opts}</select>
    <input type="search" id="q" placeholder="{e(t['search'])}" aria-label="{e(t['search'])}">
    <label><input type="checkbox" id="avail"> {e(t['avail'])}</label>
  </div>
  <p class="count" id="count"></p>
  <div class="grid" id="grid">
{cards}
  </div>
</div></section>

<section><div class="wrap">
  <p class="eyebrow">{e(t['ways_e'])}</p><h2>{e(t['ways_h'])}</h2>
  <div class="cols3">{ways}</div>
</div></section>

<section id="abos" class="band"><div class="wrap">
  <p class="eyebrow">{e(t['abo_e'])}</p><h2>{e(t['abo_h'])}</h2>
  <div class="cols4">{tiers}</div>
  <p class="note">{e(t['abo_note'])}</p>
</div></section>

<section id="individuell"><div class="wrap">
  <p class="eyebrow">{e(t['ind_e'])}</p><h2>{e(t['ind_h'])}</h2>
  <p class="lead">{e(d['custom']['example'][L])}. {e(d['custom']['price'][L])}.</p>
  <ol class="steps">{steps}</ol>
  <p style="margin-top:24px"><a class="btn" href="{mail_ind}" data-goatcounter-click="academy-individuell">{e(t['ind_cta'])}</a></p>
  <p class="note">{e(t['ind_note'])}</p>
</div></section>

<section id="cases" class="band"><div class="wrap">
  <p class="eyebrow">{e(t['cases_e'])}</p><h2>{e(t['cases_h'])}</h2>
  <p class="lead">{e(t['cases_lead'])}</p>
  <ul class="cases" id="cases-list"></ul>
</div></section>

<section id="buecher"><div class="wrap">
  <p class="eyebrow">{e(t['books_e'])}</p><h2>{e(t['books_h'])}</h2>
  <div class="books">{books_html}</div>
</div></section>

<section id="warteliste" class="join"><div class="wrap">
  <p class="eyebrow">{e(t['join_e'])}</p><h2>{e(t['join_h'])}</h2>
  <p class="lead">{e(t['join_lead'])}</p>
  <form class="form" id="join-form"{action_attr}>
    <label>{e(t['f_name'])}<input name="FIRSTNAME" autocomplete="given-name"></label>
    <label>{e(t['f_mail'])}<input name="EMAIL" type="email" required autocomplete="email"></label>
    <label>{e(t['f_int'])}<select name="INTEREST" id="interest">{int_opts}</select></label>
    <label>{e(t['f_lang'])}<select name="LANG">{lang_opts}</select></label>
    <label class="check full"><input type="checkbox" name="OPT_IN" value="1" required> {e(t['f_consent'])}</label>
    <div class="full"><button class="btn gold" type="submit" data-goatcounter-click="academy-warteliste-absenden">{e(t['f_btn'])}</button> <span class="hint">{e(t['f_hint'])}</span></div>
    <p class="ok full">{e(t['f_ok'])}</p>
  </form>
</div></section>

<section><div class="wrap">
  <h2>{e(t['faq_h'])}</h2>
  {faq}
</div></section>
</main>
<footer><div class="wrap" style="flex-direction:column">
  <p class="disclaimer">{e(t['disclaimer'])}</p>
  <div style="display:flex;flex-wrap:wrap;gap:10px 24px;justify-content:space-between"><span>{e(t['foot'])}</span><span><a href="{home}">{t['home']}</a> · <a href="{home}impressum.html">{e(t['imp'])}</a> · <a href="{home}datenschutz.html">{e(t['dat'])}</a></span></div>
</div></footer>
<script type="application/json" id="academy-data">{js_json}</script>
<script src="{assets}academy.js"></script>
<script data-goatcounter="https://blubrain.goatcounter.com/count" async src="https://gc.zgo.at/count.js"></script>
</body>
</html>
'''

def main():
    (ROOT / 'index.html').write_text(page('de', 'assets/', 'en/', '../'), encoding='utf-8')
    (ROOT / 'en').mkdir(exist_ok=True)
    (ROOT / 'en' / 'index.html').write_text(page('en', '../assets/', '../', '../../'), encoding='utf-8')
    print('gebaut:', ROOT / 'index.html', ROOT / 'en' / 'index.html')
    if '--preview' in sys.argv:
        out = Path(sys.argv[sys.argv.index('--preview') + 1]); out.mkdir(parents=True, exist_ok=True)
        de = page('de', 'assets/', 'en.html', '').replace('src="https://gc.zgo.at/count.js"', 'src="data:,"')
        en = page('en', 'assets/', 'index.html', '').replace('src="https://gc.zgo.at/count.js"', 'src="data:,"')
        (out / 'index.html').write_text(de, encoding='utf-8'); (out / 'en.html').write_text(en, encoding='utf-8')
        (out / 'assets').mkdir(exist_ok=True)
        css = (ROOT / 'assets' / 'academy.css').read_text(encoding='utf-8').replace('../../fonts/', '../fonts/')
        (out / 'assets' / 'academy.css').write_text(css, encoding='utf-8')
        shutil.copy(ROOT / 'assets' / 'academy.js', out / 'assets' / 'academy.js')
        shutil.copytree(ROOT.parent / 'fonts', out / 'fonts', dirs_exist_ok=True)
        print('Vorschau:', out)

if __name__ == '__main__':
    main()
