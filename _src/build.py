#!/usr/bin/env python3
"""Build the Plofio marketing site.

Turns the design-canvas pages in _src/pages/ into plain HTML pages, one folder per URL,
and fills in the shared header, footer, closing sign-up box, feature cards and cookie banner.

Edit the feature list in _src/features.json, then run:  python3 _src/build.py
"""
import datetime
import html
import json
import os
import re

from PIL import Image

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = os.path.join(ROOT, '_src')
SITE = 'https://plofio.nl'
APP = 'https://app.plofio.nl'
SIGN_UP = APP + '/register'  # every button that opens the app; signed-in people go straight on
FEEDBACK = 'https://docs.google.com/forms/d/e/1FAIpQLSfWQ3hTNN9Y7bpJC9oukweNhsoHPmU4WO62jA1lCH8ZFBlzow/viewform'
GA_ID = 'G-8SWTMY1WWH'
TRUSTPILOT = 'https://www.trustpilot.com/review/hoiplofje.nl'
TODAY = datetime.date.today().isoformat()

DATA = json.load(open(os.path.join(SRC, 'features.json'), encoding='utf-8'))
FEATURES = DATA['features']
GROUPS = DATA['groups']


def unique_ids(pairs):
    ids = [k for k, _ in pairs]
    twice = {k for k in ids if ids.count(k) > 1}
    if twice:
        raise SystemExit(f'images.json: id used twice {twice}')
    return dict(pairs)


# canvas blob id -> file name; an id used twice would silently swap a picture
IMAGES = json.load(open(os.path.join(SRC, 'images.json'), encoding='utf-8'), object_pairs_hook=unique_ids)

# page key (canvas file name) -> url, title, description, header item
PAGES = {
    'Home': ('/', 'Learn Dutch Free with an AI Coach | Plofio',
             'Free Dutch lessons for expats, from first words to B1. Practise speaking, listening and grammar in 5 minutes a day. No card needed.', 'home'),
    'About': ('/about/', 'About Plofio: a free Dutch coach for expats',
              "Why Plofio exists: free Dutch lessons and practice for expats in the Netherlands who can't easily get to a classroom, from A0 to B1.", 'about'),
    'Faq': ('/faq/', 'FAQ: cost, levels and the Inburgering exam | Plofio',
            "Answers about Plofio: what it costs, which levels it covers, the Inburgering exam, voice recordings and what Plofje can and can't do.", 'faq'),
    'Privacy': ('/privacy/', 'Privacy policy | Plofio',
                'How Plofio collects, uses and protects your data, including voice recordings, cookies and your rights under the GDPR.', ''),
    'FeaturesHub': ('/features/', 'Features: Dutch lessons, grammar and practice | Plofio',
                    'Lessons, grammar and practice for all four skills, from A0 to B1, in one free app. Pick a feature to see how it works.', 'features'),
    'Lessons': (None, 'Free Dutch lessons from A0 to B1 | Plofio', None, 'learn'),
    'Grammar': (None, 'Dutch grammar explained simply, A0 to B1 | Plofio', None, 'features'),
    'AskPlofje': (None, 'Free AI Dutch Tutor for Grammar Questions | Plofio',
                  'Ask any Dutch grammar question and get a clear answer at your level, day or night. Free, no card needed.', 'features'),
    'LevelTest': (None, 'Free Dutch Level Test, A0 to B1 (15 min) | Plofio',
                  'Find your Dutch level with 15 short questions across five skills. Free, in about 10 to 15 minutes.', 'features'),
    'Reading': (None, 'Dutch reading practice at your level | Plofio', None, 'features'),
    'Listening': (None, 'Free Dutch Listening Practice, A0 to B1 | Plofio',
                  'Listen to everyday Dutch dialogues at real speed, read along with the transcript and check what you understood. Free.', 'features'),
    'Writing': (None, 'Dutch writing practice with feedback | Plofio', None, 'features'),
    'FeaturePage': (None, 'Free Dutch Speaking Practice with AI | Plofio',
                    'Practise speaking Dutch out loud and get feedback in seconds. Free, for A0 to B1, with no classroom nerves.', 'features'),
    'TalkWithPlofje': (None, 'Dutch conversation practice: talk with Plofje | Plofio',
                       'Practise speaking Dutch in real conversations with Plofje, your AI coach: live captions, gentle corrections, a transcript and a recap after every call. Free.', 'features'),
    'Vocabulary': (None, 'Learn Dutch vocabulary that sticks | Plofio', None, 'features'),
    'Inburgering': (None, 'Inburgering exam prep: free A2 practice exams | Plofio',
                    'Practise for your Inburgering exam for free: A2 speaking, writing, reading and listening practice exams in DUO\'s format, with short lessons and feedback.', 'inburgering'),
    'InburgeringSpeakingA2': ('/inburgering-exam-prep/speaking-a2/', 'Inburgering Speaking Exam A2: Free Practice + Answers | Plofio',
                              'Practise the A2 Inburgering speaking exam (Spreken): try 4 sample questions with model answers, then take three free practice exams with feedback.', 'inburgering'),
    'InburgeringWritingA2': ('/inburgering-exam-prep/writing-a2/', 'Inburgering Writing Exam A2: Free Practice + Answers | Plofio',
                             'Practise the A2 Inburgering writing exam (Schrijven): try 4 sample tasks with model answers, then take three free practice exams with feedback.', 'inburgering'),
    'DailyPlan': (None, 'Daily Dutch practice plan, 5 to 30 minutes | Plofio', None, 'features'),
    'Coach': (None, 'Your AI Dutch coach: Plofje, Snuf or Flip | Plofio',
              'Choose your AI Dutch coach: Plofje the sheep, Snuf the rabbit or Flip the frog. Your practice keeps them energized and unlocks new looks. Free.', 'features'),
    'Friends': (None, 'Learn Dutch with friends and challenges | Plofio',
                "Learn Dutch with friends on Plofio. Send a de or het challenge, reach a weekly goal together and answer the question of the week.", 'features'),
}
FEATURE_BY_PAGE = {f['page']: f for f in FEATURES}
URLS = {}
for key, (url, *_rest) in PAGES.items():
    URLS[key] = url or FEATURE_BY_PAGE[key]['url']

esc = lambda s: html.escape(s, quote=True)
strip_tags = lambda s: re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s))).strip()


def icon(d, size=20):
    return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
            f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="{d}"></path></svg>')


def img_size(name):
    with Image.open(os.path.join(ROOT, 'assets', 'img', name)) as im:
        return im.size


# ---------- shared parts ----------

# Shown above the header until the visitor closes it; the choice stays in their browser.
# The script sits right after the banner so a closed one never flashes. Styles: .rename-* in site.css.
RENAME_BANNER = '''<div class="rename-banner" id="rename-banner" role="region" aria-label="Our new name">
  <div class="rename-inner">
    <p><strong>Hoi Plofje is now <span class="rename-mark">Plofio</span></strong> <span class="rename-more">Same free lessons, new name and look.</span> <a href="/faq/#new-name">What's changed?</a></p>
    <button type="button" class="rename-close" aria-label="Close this message"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M6 6l12 12M18 6 6 18"></path></svg></button>
  </div>
</div>
<script>
(function(){
  var box = document.getElementById('rename-banner'), KEY = 'plofio_rename_closed';
  try { if (localStorage.getItem(KEY)) { box.remove(); return; } } catch (e) {}
  box.querySelector('button').addEventListener('click', function(){
    try { localStorage.setItem(KEY, '1'); } catch (e) {}
    box.remove();
    var brand = document.querySelector('.brand');
    if (brand) brand.focus({preventScroll: true});
  });
})();
</script>'''

def header(active, current_feature=''):
    def link(key, label, href):
        cur = ' aria-current="page"' if active == key and key != 'features' else ''
        cls = 'nav-link is-active' if active == key else 'nav-link'
        return f'<a class="{cls}" href="{href}"{cur}>{label}</a>'
    cols = []
    for g in GROUPS:
        items = []
        for f in FEATURES:
            if f['group'] != g['id']:
                continue
            cur = f['id'] == current_feature
            items.append(
                f'<a class="mega-item{" is-current" if cur else ""}" href="{f["url"]}"{" aria-current=\"page\"" if cur else ""}>'
                f'<span class="mega-icon">{icon(f["icon"])}</span>'
                f'<span><span class="mega-name">{esc(f["name"])}</span><span class="mega-sub">{esc(f["sub"])}</span></span></a>')
        cols.append(f'<div><div class="mega-title">{esc(g["title"])}</div><div class="mega-list">{"".join(items)}</div></div>')
    feat_cls = 'nav-link is-active' if active == 'features' else 'nav-link'
    feat_cur = ' aria-current="page"' if active == 'features' and not current_feature else ''
    return f'''<a class="skip" href="#main">Skip to content</a>
{RENAME_BANNER}
<header class="site-header">
  <nav class="site-nav" aria-label="Main">
    <a class="brand" href="/"><img src="/assets/img/plofio-logo.webp" width="40" height="40" alt="">Plofio</a>
    <button class="menu-btn" type="button" aria-expanded="false" aria-controls="site-menu"><svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"></path></svg>Menu</button>
    <div class="menu" id="site-menu">
      {link('learn', 'Learn', FEATURE_BY_PAGE['Lessons']['url'])}
      <div class="has-mega">
        <a class="{feat_cls}" href="/features/"{feat_cur}>Features<svg class="hide-sm" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" aria-hidden="true"><path d="m6 9 6 6 6-6"></path></svg></a>
        <div class="mega"><div class="mega-grid">{"".join(cols)}</div><a class="mega-all" href="/features/">See all features →</a></div>
      </div>
      {link('inburgering', 'Inburgering', '/inburgering-exam-prep/')}
      {link('faq', 'FAQ', '/faq/')}
      {link('about', 'About', '/about/')}
      <a class="btn-cta" href="{SIGN_UP}">Start learning, it's free</a>
    </div>
  </nav>
</header>'''


def feature_links(group):
    return ''.join(f'<a href="{f["url"]}" style="color:#4B5D73">{esc(f["footer"])}</a>' for f in FEATURES if f['group'] == group)


def footer():
    cols = ''.join(
        f'<div><div style="font-weight:700;margin-bottom:12px">{esc(g["title"])}</div>'
        f'<div style="display:flex;flex-direction:column;gap:8px;font-size:15px">{feature_links(g["id"])}</div>'
        + ('<a href="/features/" style="display:block;margin-top:8px;color:#173A63;font-weight:700">All features →</a>' if g['id'] == GROUPS[-1]['id'] else '')
        + '</div>' for g in GROUPS)
    return f'''<footer class="site-footer" style="background:#EAF2F9;color:#173A63;padding:56px 24px 32px;font-family:'DM Sans',system-ui,sans-serif;line-height:1.5">
  <div style="max-width:1200px;margin:0 auto">
    <div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(180px, 1fr));gap:32px;font-size:15px">
      <div>
        <a href="/" style="display:flex;align-items:center;gap:10px;font-family:'Nunito',sans-serif;font-weight:700;font-size:20px"><img src="/assets/img/plofio-logo.webp" width="40" height="40" alt="" loading="lazy" style="width:40px;height:40px;border-radius:50%">Plofio</a>
        <p style="color:#4B5D73;margin:10px 0 0">Free Dutch lessons and practice for expats, A0 to B1.</p>
      </div>
      {cols}
      <div style="display:flex;flex-direction:column;gap:8px"><div style="font-weight:700;margin-bottom:4px">Plofio</div><a href="/about/" style="color:#4B5D73">About</a><a href="/faq/" style="color:#4B5D73">FAQ</a><a href="{FEEDBACK}" target="_blank" rel="noopener noreferrer" style="color:#4B5D73">Feedback</a><a href="/privacy/" style="color:#4B5D73">Privacy</a><button type="button" class="linklike" id="hp-cookie-settings">Cookie settings</button><a href="mailto:support@plofio.nl" style="color:#4B5D73">support@plofio.nl</a></div>
    </div>
    <div style="border-top:1px solid #C9DAE9;margin-top:40px;padding-top:20px;font-size:14px;color:#4B5D73;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px"><span>© <span id="year">2026</span> Plofio</span><span>Made for expats in the Netherlands</span></div>
  </div>
</footer>'''


def cta_band(heading):
    return f'''<section style="padding:0 24px 80px;font-family:'DM Sans',system-ui,sans-serif;color:#173A63;line-height:1.5">
  <div style="max-width:1200px;margin:0 auto;background:#EAF2F9;color:#173A63;border-radius:32px;padding:40px 48px;display:flex;flex-wrap:wrap;gap:32px;align-items:center">
    <span style="flex:none;width:264px;max-width:100%;height:152px;border-radius:32px;background:#E97966;display:flex;align-items:center;justify-content:center"><img src="/assets/img/coaches-waving.webp" width="926" height="450" loading="lazy" decoding="async" alt="Snuf the rabbit, Plofje the sheep and Flip the frog waving" style="width:232px"></span>
    <div style="flex:1 1 360px;min-width:0">
      <h2 style="margin:0;font-family:'Nunito',sans-serif;font-size:32px;line-height:38px;font-weight:800">{esc(heading)}</h2>
      <p style="margin:10px 0 0;color:#4B5D73;font-size:17px">Free, no card needed. Plofje's ready when you are.</p>
    </div>
    <a href="{SIGN_UP}" style="background:#173A63;color:#FFFFFF;padding:15px 26px;border-radius:999px;font-weight:700;font-size:14px;line-height:20px">Start learning, it's free</a>
  </div>
</section>'''


def trustpilot():
    # Trustpilot's free Review Collector. Everyone gets the link; site.js swaps in the
    # widget only for visitors who accepted it in the cookie banner.
    return f'''<section style="padding:0 24px 88px">
  <div class="tp-card">
    <div class="tp-copy">
      <h2>Already learning with Plofio?</h2>
      <p>Tell others what you think, good or bad. Your honest review helps other expats choose.</p>
    </div>
    <div class="trustpilot-widget" data-locale="en-US" data-template-id="56278e9abfbbba0bdcd568bc" data-businessunit-id="6b2d2cf846fbc1aa00a15785" data-style-height="52px" data-style-width="100%"><a href="{TRUSTPILOT}" target="_blank" rel="noopener">Review us on Trustpilot</a></div>
  </div>
</section>'''


def save_word_demo():
    # A drawing of the app's reading screen: a tapped word, the Save box and the word in the list.
    # Same wording and behaviour as TappableText in the app. Styles: .sw-* in site.css.
    return '''<div class="sw-demo" role="img" aria-label="Example from the app: the word vergadering is tapped in a Dutch story, saved as de vergadering, meeting, and added to your vocabulary with a first review tomorrow">
  <div class="sw-story" aria-hidden="true">
    <div class="sw-label">Reading</div>
    <p class="sw-text" lang="nl">Vandaag is mijn eerste werkdag. Om tien uur drinken we koffie. Daarna hebben we een <span class="sw-word">vergadering</span>.</p>
    <div class="sw-box">
      <div class="sw-dutch" lang="nl">de vergadering</div>
      <div class="sw-row"><span class="sw-meaning">meeting</span><span class="sw-save">+ Save</span></div>
    </div>
  </div>
  <div class="sw-saved" aria-hidden="true">
    <span class="sw-check"><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6" stroke-linecap="round" stroke-linejoin="round"><path d="m5 12 5 5 9-10"/></svg></span>
    <span><strong>Added to your vocabulary</strong><span class="sw-next">First review: tomorrow</span></span>
  </div>
</div>'''


# The example call in Talk with Plofje: who says what, when each word is said and how loud
# Plofje is, 20 times a second (for the mouth). It belongs to assets/audio/talk-with-plofje-demo.mp3:
# a new recording needs new times.
TALK_DEMO = json.load(open(os.path.join(SRC, 'talk-demo.json'), encoding='utf-8'))


def talk_demo():
    # A copy of the app's call screen (VoiceAssistantCall and TalkingCoach) that plays by itself,
    # without sound until the visitor unmutes it. Styles: .tk-* in site.css, script: talk-demo.js.
    # Without the script it is a still picture of the finished call.
    def svg(paths, size=22):
        return (f'<svg width="{size}" height="{size}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" '
                f'stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{paths}</svg>')
    mic = '<path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><path d="M12 19v3"/>'
    mic_off = ('<path d="m2 2 20 20"/><path d="M18.89 13.23A7.12 7.12 0 0 0 19 12v-2"/><path d="M5 10v2a7 7 0 0 0 12 5"/>'
               '<path d="M15 9.34V5a3 3 0 0 0-5.68-1.33"/><path d="M9 9v3a3 3 0 0 0 5.12 2.12"/><path d="M12 19v3"/>')
    hang_up = ('<path d="M10.68 13.31a16 16 0 0 0 3.41 2.6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7 2 2 0 0 1 1.72 2v3a2 2 0 0 1-2.18 2 '
               '19.79 19.79 0 0 1-8.63-3.07 19.42 19.42 0 0 1-3.33-2.67m-2.67-3.34a19.79 19.79 0 0 1-3.07-8.63A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 '
               '12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91"/><path d="M22 2 2 22"/>')
    cross = '<path d="M18 6 6 18M6 6l12 12"/>'
    script = '<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/><path d="M13 8H7M17 12H7"/>'
    speaker = '<path d="M11 5 6 9H2v6h4l5 4z"/>'
    sound_off, sound_on = speaker + '<path d="m22 9-6 6M16 9l6 6"/>', speaker + '<path d="M15.5 8.5a5 5 0 0 1 0 7M19 5a10 10 0 0 1 0 14"/>'
    pause, play = '<path d="M8 5v14M16 5v14"/>', '<path d="m7 4 13 8-13 8z"/>'

    bubbles = lines = ''
    for t in TALK_DEMO:
        words = ' '.join(f'<span>{esc(w)}</span>' for w in t['text'].split())
        more = (f' data-level="{t["level"]}"' if 'level' in t else '') + (f' data-happy="{t["happy"]}"' if 'happy' in t else '')
        bubbles += (f'<p class="tk-bubble is-{t["role"]}" data-start="{t["start"]}" data-end="{t["end"]}" data-at="{" ".join(map(str, t["at"]))}" '
                    f'data-en="{esc(t["en"])}"{more}>{words}</p>')
        lines += f'<p><b>{"Plofje" if t["role"] == "plofje" else "You"}:</b> <span lang="nl">{esc(t["text"])}</span></p>'

    return f'''<div class="tk" data-audio="/assets/audio/talk-with-plofje-demo.mp3">
  <div class="tk-phone" role="group" aria-label="Example of a call with Plofje">
    <div class="tk-call">
      <div class="tk-top">
        <button type="button" class="tk-round is-small" data-tk="hangup" aria-label="Close the example call">{svg(cross, 20)}</button>
        <div class="tk-ring"><svg viewBox="0 0 48 48" fill="none" stroke-width="4" aria-hidden="true"><circle cx="24" cy="24" r="21" stroke="rgba(255,255,255,.14)"/><circle class="tk-ring-fill" cx="24" cy="24" r="21" stroke="#F5BE4F" pathLength="100" stroke-dasharray="100" stroke-dashoffset="90"/></svg><span class="tk-time">4:30</span></div>
        <span class="tk-level">A1</span>
      </div>
      <div class="tk-orb" aria-hidden="true">
        <i></i><i></i><i></i>
        <span class="tk-face"><svg viewBox="66 -8 380 380">
          <defs><clipPath id="tk-mouth"><path class="tk-clip"/></clipPath><clipPath id="tk-eye-0"><ellipse cx="197.5" cy="171" rx="17" ry="21"/></clipPath><clipPath id="tk-eye-1"><ellipse cx="313" cy="162" rx="17" ry="21"/></clipPath></defs>
          <g class="tk-body"><image href="/assets/img/plofje-talk.webp" width="512" height="512"/>
            <g stroke-linecap="round" stroke-linejoin="round" stroke="#6B3A2A" stroke-width="4.6"><path class="tk-jaw" fill="#6E2C2C" opacity="0"/><ellipse class="tk-tongue" clip-path="url(#tk-mouth)" cx="258.75" cy="238" rx="14.5" ry="11.3" fill="#FB6F70" stroke="none" opacity="0"/><path class="tk-lip" d="M232.5 210 Q243 220 258 210.5 Q273 218.5 284 206.5" fill="none"/></g>
            <g class="tk-brows" opacity="0" fill="none" stroke="#8A5A45" stroke-width="4.5" stroke-linecap="round"><path/><path/></g>
            <g class="tk-lids" clip-path="url(#tk-eye-0)"><path fill="#F4D8C0"/><path fill="#F4D8C0"/><path fill="none" stroke="#4A2A20" stroke-width="5" stroke-linecap="round" opacity="0"/></g>
            <g class="tk-lids" clip-path="url(#tk-eye-1)"><path fill="#F4D8C0"/><path fill="#F4D8C0"/><path fill="none" stroke="#4A2A20" stroke-width="5" stroke-linecap="round" opacity="0"/></g>
          </g></svg></span>
        <span class="tk-orb-off">{svg(mic_off, 20)}</span>
      </div>
      <p class="tk-status" lang="nl">Plofje luistert…</p>
      <button type="button" class="tk-subs" data-tk="subtitles">Hide subtitles</button>
      <div class="tk-captions" lang="nl">{bubbles}</div>
      <p class="tk-nosubs">Subtitles are off. Just listen and talk.</p>
      <div class="tk-tools">
        <button type="button" class="tk-round is-red" data-tk="hangup" aria-label="End the example call">{svg(hang_up, 24)}</button>
        <button type="button" class="tk-mic" data-tk="mic" aria-label="Mute the microphone in the example" aria-pressed="false"><span class="tk-mic-on">{svg(mic, 30)}</span><span class="tk-mic-off">{svg(mic_off, 30)}</span></button>
        <button type="button" class="tk-round" data-tk="transcript" aria-label="Open the transcript">{svg(script, 24)}</button>
      </div>
    </div>
    <div class="tk-sheet" hidden><div class="tk-sheet-in">
      <div class="tk-sheet-top"><strong>Transcript</strong><button type="button" data-tk="close" aria-label="Close the transcript">{svg(cross, 20)}</button></div>
      <div class="tk-lines">{lines}</div>
    </div></div>
    <div class="tk-end" hidden>
      <img src="/assets/img/plofje-celebration.webp" width="{img_size('plofje-celebration.webp')[0]}" height="{img_size('plofje-celebration.webp')[1]}" loading="lazy" decoding="async" alt="">
      <strong class="tk-end-title" lang="nl">Goed gedaan!</strong>
      <p class="tk-end-sub"><span lang="nl">Vrij praten</span> · Level A1</p>
      <p class="tk-end-head" lang="nl">Zo zeg je het beter</p>
      <div class="tk-fix" lang="nl"><s>Ik heb gisteren naar de markt gegaan.</s><span>Ik <mark>ben</mark> gisteren naar de markt gegaan.</span></div>
      <a href="{SIGN_UP}">Try it yourself, it's free</a>
      <button type="button" data-tk="replay">Play the example again</button>
    </div>
  </div>
  <div class="tk-side">
    <div class="tk-bar" hidden>
      <button type="button" class="tk-sound" data-tk="sound"><span class="tk-if-off">{svg(sound_off)}Unmute the call</span><span class="tk-if-on">{svg(sound_on)}Mute</span></button>
      <button type="button" class="tk-play" data-tk="play" aria-label="Pause the example"><span class="tk-if-playing">{svg(pause)}</span><span class="tk-if-paused">{svg(play)}</span></button>
    </div>
    <div class="tk-en"><strong>In English</strong><p>{esc(TALK_DEMO[-1]['en'])}</p></div>
  </div>
</div>
<script src="/assets/js/talk-demo.js" defer></script>'''


# icon chips: one tint per feature group
CHIPS = {'learn': '#FCE6E1', 'practice': '#E3EEF8', 'goals': '#E2EFE7'}


def card(f, style_variant):
    chip = CHIPS[f['group']]
    if style_variant == 'hub':
        bg = '#EAF2F9' if f.get('image') else '#FBF7F1'
        pic = (f'<img src="/assets/img/{f["image"]}" width="543" height="720" loading="lazy" decoding="async" alt="" style="width:80px;flex:none;align-self:center">' if f.get('image') else '')
        return (f'<a href="{f["url"]}" style="background:{bg};border-radius:22px;padding:24px;display:flex;gap:18px;align-items:flex-start">{pic}'
                f'<span style="display:block;min-width:0">'
                f'<span style="width:40px;height:40px;border-radius:12px;background:#FFFFFF;color:#173A63;display:flex;align-items:center;justify-content:center">{icon(f["icon"])}</span>'
                f'<span style="display:block;font-family:\'Nunito\',sans-serif;font-weight:700;font-size:21px;line-height:1.15;margin-top:14px">{esc(f["name"])}</span>'
                f'<span style="display:block;color:#4B5D73;margin-top:6px;font-size:15px">{esc(f["short"])}</span>'
                f'<span style="display:block;color:#173A63;font-weight:700;margin-top:14px;font-size:15px">Explore →</span></span></a>')
    return (f'<a href="{f["url"]}" style="border:1px solid #ECE3D8;background:#FFFFFF;border-radius:20px;padding:24px;display:block">'
            f'<span style="width:40px;height:40px;border-radius:12px;background:{chip};color:#173A63;display:flex;align-items:center;justify-content:center">{icon(f["icon"])}</span>'
            f'<span style="display:block;font-family:\'Nunito\',sans-serif;font-weight:700;font-size:20px;line-height:1.15;margin-top:14px">{esc(f["name"])}</span>'
            f'<span style="display:block;color:#4B5D73;margin-top:6px;font-size:15px">{esc(f["short"])}</span>'
            f'<span style="display:block;color:#173A63;font-weight:700;margin-top:14px">Explore →</span></a>')


def feature_list(attrs):
    variant = attrs.get('variant', 'hub')
    ids = [i.strip() for i in attrs.get('ids', '').split(',') if i.strip()]
    current = attrs.get('current', '')
    if variant == 'hub':
        out = []
        for g in GROUPS:
            cards = ''.join(card(f, variant) for f in FEATURES if f['group'] == g['id'])
            out.append(f'<div style="margin-bottom:48px"><h2 style="margin:0;font-size:14px;font-family:\'DM Sans\',sans-serif;line-height:20px;font-weight:700;color:#4B5D73">{esc(g["title"])}</h2>'
                       f'<div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(250px, 1fr));gap:16px;margin-top:16px">{cards}</div></div>')
        return f'<div style="">{"".join(out)}</div>'
    items = [next(f for f in FEATURES if f['id'] == i) for i in ids] if ids else [f for f in FEATURES if f['id'] != current]
    return ('<div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(240px, 1fr));gap:16px">'
            + ''.join(card(f, 'cards') for f in items) + '</div>')


CONSENT_HEAD = '''<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){dataLayer.push(arguments);}
  (function(){
    var GA_ID = '%s', loaded = false;
    function readChoice(){
      try { var s = JSON.parse(localStorage.getItem('hp_consent') || 'null');
        if (s && (Date.now() - s.t) < 365 * 864e5) return s.v; } catch (e) {}
      return null;
    }
    function loadGA(){
      if (loaded) return; loaded = true;
      gtag('consent', 'default', {analytics_storage: 'granted', ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied'});
      var s = document.createElement('script'); s.async = true; s.src = 'https://www.googletagmanager.com/gtag/js?id=' + GA_ID;
      document.head.appendChild(s); gtag('js', new Date()); gtag('config', GA_ID);
    }
    // tp: the visitor said yes to a banner that names Trustpilot. Choices made before that cover Google Analytics only.
    function trustpilotOk(){
      try { return readChoice() === 'granted' && JSON.parse(localStorage.getItem('hp_consent')).tp === 1; } catch (e) { return false; }
    }
    window.hpConsent = { read: readChoice, loadGA: loadGA, trustpilotOk: trustpilotOk,
      save: function(v){ try { localStorage.setItem('hp_consent', JSON.stringify({v: v, t: Date.now(), tp: 1})); } catch (e) {} } };
    if (readChoice() === 'granted') loadGA();
  })();
</script>''' % GA_ID

CONSENT_BANNER = '''<div id="hp-cb" role="dialog" aria-modal="false" aria-labelledby="hp-cb-title" aria-describedby="hp-cb-text" hidden>
  <div class="hp-cb-card">
    <img src="/assets/img/plofje-peek.webp" width="344" height="539" alt="" class="hp-cb-pic">
    <div class="hp-cb-copy">
      <h2 id="hp-cb-title">Cookies? Only if you say yes.</h2>
      <p id="hp-cb-text">We'd like to use Google Analytics to see which pages help people most, and show Trustpilot's review button. Both can set cookies, so they only switch on if you accept. <a href="/privacy/#cookies">Privacy policy</a></p>
    </div>
    <div class="hp-cb-actions">
      <button type="button" id="hp-cb-reject">Reject</button>
      <button type="button" id="hp-cb-accept">Accept</button>
    </div>
  </div>
</div>
<style>
#hp-cb{position:fixed;left:0;right:0;bottom:0;z-index:9999;padding:16px;font-family:'DM Sans',system-ui,sans-serif;color:#173A63;line-height:1.5}
#hp-cb[hidden]{display:none}
#hp-cb .hp-cb-card{max-width:960px;margin:0 auto;background:#fff;border:1px solid #ECE3D8;border-radius:24px;box-shadow:0 20px 50px rgba(23,58,99,.18);padding:20px 24px;display:flex;flex-wrap:wrap;gap:16px 24px;align-items:center}
#hp-cb .hp-cb-pic{width:64px;height:auto;flex:none}
#hp-cb .hp-cb-copy{flex:1 1 340px;min-width:0}
#hp-cb h2{margin:0;font-family:'Nunito',sans-serif;font-weight:800;font-size:20px !important;line-height:1.2;color:#173A63}
#hp-cb p{margin:6px 0 0;font-size:15px;color:#2F4A6B}
#hp-cb p a{color:#173A63;font-weight:700;text-decoration:underline}
#hp-cb .hp-cb-actions{display:flex;flex-wrap:wrap;gap:10px;flex:1 1 260px;justify-content:flex-end}
#hp-cb button{flex:1 1 110px;min-height:48px;padding:12px 20px;border-radius:999px;border:2px solid #173A63;font:700 14px/20px 'DM Sans',system-ui,sans-serif;cursor:pointer}
#hp-cb #hp-cb-reject{background:#fff;color:#173A63}
#hp-cb #hp-cb-accept{background:#173A63;border-color:#173A63;color:#FFFFFF}
@media (max-width:600px){#hp-cb .hp-cb-pic{display:none}}
</style>
<script>
(function(){
  var box = document.getElementById('hp-cb');
  if (!box || !window.hpConsent) return;
  function show(){ box.hidden = false; }
  function hide(){ box.hidden = true; }
  function clearGaCookies(){
    var host = location.hostname, parts = host.split('.'), domains = ['', host];
    if (parts.length > 1) domains.push('.' + parts.slice(-2).join('.'));
    document.cookie.split(';').forEach(function(c){
      var name = c.split('=')[0].trim();
      if (name.indexOf('_ga') === 0 || name === '_gid') domains.forEach(function(d){
        document.cookie = name + '=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/' + (d ? '; domain=' + d : '');
      });
    });
  }
  document.getElementById('hp-cb-accept').addEventListener('click', function(){ hpConsent.save('granted'); hpConsent.loadGA(); document.dispatchEvent(new Event('hp-consent-granted')); hide(); });
  document.getElementById('hp-cb-reject').addEventListener('click', function(){
    var wasOn = hpConsent.read() === 'granted';
    hpConsent.save('denied'); clearGaCookies(); hide();
    if (wasOn) location.reload();
  });
  var link = document.getElementById('hp-cookie-settings');
  if (link) link.addEventListener('click', function(e){ e.preventDefault(); show(); document.getElementById('hp-cb-reject').focus(); });
  if (hpConsent.read() === null) show();
})();
</script>'''

# Old one-page links (plofio.nl/#privacy etc.) go to the new pages.
OLD_HASH_REDIRECT = '''<script>
(function(){
  var map = {about:'/about/', privacy:'/privacy/', faq:'/faq/', features:'/features/', practice:'/features/',
    learn:'%s', inburgering:'/inburgering-exam-prep/'};
  var h = (location.hash || '').slice(1);
  var to = map[h] || (h.indexOf('pp-') === 0 ? '/privacy/' : null);
  if (to) location.replace(to);
})();
</script>''' % FEATURE_BY_PAGE['Lessons']['url']

HOME_LD = [
    {"@context": "https://schema.org", "@type": "WebSite", "name": "Plofio", "url": SITE + "/", "inLanguage": "en"},
    {"@context": "https://schema.org", "@type": "Organization", "name": "Plofio", "url": SITE + "/", "logo": SITE + "/logo.png",
     "email": "support@plofio.nl", "founder": {"@type": "Person", "name": "Anna"}},
    {"@context": "https://schema.org", "@type": "WebApplication", "name": "Plofio", "url": APP + "/",
     "applicationCategory": "EducationalApplication", "operatingSystem": "Any (web browser)", "inLanguage": "en",
     "description": "Free Dutch lessons for expats in the Netherlands, A0 to B1. Practise grammar, reading, listening, writing and speaking with Plofje, your AI coach.",
     "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
     "audience": {"@type": "Audience", "audienceType": "Expats and newcomers in the Netherlands learning Dutch"},
     "teaches": "Dutch language and grammar, CEFR levels A0 to B1"},
]


# ---------- page conversion ----------

def parse_attrs(s):
    return {m.group(1): html.unescape(m.group(2)) for m in re.finditer(r'([\w-]+)="([^"]*)"', s)}


def convert(key):
    src = open(os.path.join(SRC, 'pages', key + '.dc.html'), encoding='utf-8').read()
    body = re.search(r'<x-dc>(.*)</x-dc>', src, re.S).group(1)
    helmet = re.search(r'<helmet>(.*?)</helmet>', body, re.S)
    page_css = ''
    if helmet:
        css = '\n'.join(re.findall(r'<style>(.*?)</style>', helmet.group(1), re.S))
        # keep only page-specific rules; globals live in site.css
        rules = [r.strip() + '}' for r in css.split('}') if r.strip()]
        keep = [r for r in rules if not re.match(r'^(body|a|a:hover|h1,h2,h3|h1|h2,h3|p)\s*\{', r)]
        page_css = '\n'.join(keep)
        body = body.replace(helmet.group(0), '')

    url, title, desc, active = PAGES[key]
    url = URLS[key]
    feat = FEATURE_BY_PAGE.get(key)

    def dc_import(m):
        a = parse_attrs(m.group(1))
        name = a.get('name')
        if name == 'SiteHeader':
            return header(active, feat['id'] if feat else '')
        if name == 'SiteFooter':
            return footer()
        if name == 'CtaBand':
            return cta_band(a.get('heading', 'Start learning Dutch today.'))
        if name == 'TrustpilotReview':
            return trustpilot()
        if name == 'SaveWordDemo':
            return save_word_demo()
        if name == 'TalkDemo':
            return talk_demo()
        if name == 'FeatureList':
            return feature_list(a)
        raise SystemExit(f'{key}: unknown component {name}')
    body = re.sub(r'<dc-import ([^>]*)></dc-import>', dc_import, body)

    # canvas links -> site URLs
    def href(m):
        target, frag = m.group(1), m.group(2) or ''
        if target == 'ConsentBanner':
            return 'href="#cookie-settings"'
        return f'href="{URLS[target]}{frag}"'
    body = re.sub(r'href="(\w+)\.dc\.html(#[\w-]+)?"', href, body)
    body = body.replace('href="#" style="border:2px solid #173A63;padding:13px 24px;border-radius:999px;font-weight:700;font-size:14px;line-height:20px">Send feedback</a>',
                        f'href="{FEEDBACK}" target="_blank" rel="noopener noreferrer" style="border:2px solid #173A63;padding:13px 24px;border-radius:999px;font-weight:700;font-size:14px;line-height:20px">Send feedback</a>')
    body = re.sub(r'<p[^>]*>\[Replace with[^<]*\]</p>\s*', '', body)

    # images -> files, with sizes; first image eager, the rest lazy
    count = [0]

    def image(m):
        name = IMAGES[m.group(1)] + '.webp'
        w, h = img_size(name)
        count[0] += 1
        load = 'fetchpriority="high"' if count[0] == 1 else ('' if count[0] == 2 else 'loading="lazy" decoding="async"')
        return f'<img src="/assets/img/{name}" width="{w}" height="{h}" {load}'.rstrip()
    body = re.sub(r'<img src="/_blob/([a-f0-9]+)"', image, body)
    # a <source> with a close-up for phones: same images, with their own size
    def phone_source(m):
        name = IMAGES[m.group(1)] + '.webp'
        w, h = img_size(name)
        return f'srcset="/assets/img/{name}" width="{w}" height="{h}"'
    body = re.sub(r'srcset="/_blob/([a-f0-9]+)"', phone_source, body)
    # an image sized only by its height keeps its shape
    body = re.sub(r'(<img [^>]*style="(?![^"]*\bwidth:)[^"]*\bheight:[^"]*)"', r'\1;width:auto"', body)

    body = body.replace('<main>', '<main id="main">', 1).replace('<main style=', '<main id="main" style=', 1)
    if 'id="main"' not in body:
        raise SystemExit(f'{key}: no <main>')
    leftover = re.findall(r'\{\{|<sc-|dc-import|\.dc\.html|/_blob/', body)
    if leftover:
        raise SystemExit(f'{key}: canvas leftovers {set(leftover)}')

    h1 = strip_tags(re.search(r'<h1[^>]*>(.*?)</h1>', body, re.S).group(1))
    if not desc:
        lead = re.search(r'</h1>\s*<p[^>]*>(.*?)</p>', body, re.S)
        desc = strip_tags(lead.group(1)) if lead else h1
        if len(desc) > 158:
            desc = desc[:155].rsplit(' ', 1)[0].rstrip(',;:') + '…'

    # structured data
    ld = list(HOME_LD) if key == 'Home' else []
    crumb = re.search(r'<nav aria-label="Breadcrumb"[^>]*>(.*?)</nav>', body, re.S)
    if crumb:
        items = [(m.group(1), strip_tags(m.group(2))) for m in re.finditer(r'<a href="([^"]+)"[^>]*>(.*?)</a>', crumb.group(1))]
        items.append((url, strip_tags(re.findall(r'<span aria-current="page"[^>]*>(.*?)</span>', crumb.group(1))[-1])))
        ld.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": SITE + u} for i, (u, n) in enumerate(items)]})
    # a question is a <summary> with a <p> right after it; the sample answers (sq-answer) are not FAQ
    qa = re.findall(r'<summary[^>]*>((?:(?!</summary>).)*)</summary>\s*<p[^>]*>(.*?)</p>', body, re.S)
    if qa and key != 'Home':
        ld.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": strip_tags(q), "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}} for q, a in qa]})

    canonical = SITE + url
    head = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{canonical}">
<meta name="theme-color" content="#FFFFFF">
<meta name="author" content="Anna, founder of Plofio">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Plofio">
<meta property="og:locale" content="en_US">
<meta property="og:url" content="{canonical}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:image" content="{SITE}/og-image.png">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="Plofje the sheep cheering next to the text: Learn Dutch with your own AI coach">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(title)}">
<meta name="twitter:description" content="{esc(desc)}">
<meta name="twitter:image" content="{SITE}/og-image.png">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon.png">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
{CONSENT_HEAD}
{OLD_HASH_REDIRECT if key == 'Home' else ''}
{'<style>' + page_css + '</style>' if page_css else ''}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
</head>
<body>
'''
    out = head + body.strip() + '\n' + CONSENT_BANNER + '\n<script src="/assets/js/site.js" defer></script>\n</body>\n</html>\n'
    path = os.path.join(ROOT, url.strip('/'), 'index.html') if url != '/' else os.path.join(ROOT, 'index.html')
    os.makedirs(os.path.dirname(path), exist_ok=True)
    open(path, 'w', encoding='utf-8').write(out)
    return url, len(out)


def not_found():
    body = f'''<div style="background:#FFFFFF;color:#173A63;line-height:1.5">
{header('')}
<main id="main" style="max-width:760px;margin:0 auto;padding:80px 24px;text-align:center">
  <img src="/assets/img/plofje-oops.webp" width="556" height="691" alt="Plofje scratching the head, a little embarrassed" style="width:180px">
  <h1 style="font-size:clamp(2.2rem,4.4vw,3rem);font-weight:900;margin-top:24px">Oeps! This page doesn't exist.</h1>
  <p style="font-size:18px;color:#4B5D73;margin-top:14px">The link may be old, or the page moved. Try one of these instead.</p>
  <div style="display:flex;flex-wrap:wrap;gap:12px;justify-content:center;margin-top:28px">
    <a href="/" style="background:#173A63;color:#FFFFFF;padding:15px 26px;border-radius:999px;font-weight:700;font-size:14px;line-height:20px">Go to the homepage</a>
    <a href="/features/" style="border:2px solid #173A63;padding:13px 24px;border-radius:999px;font-weight:700;font-size:14px;line-height:20px">See all features</a>
  </div>
</main>
{footer()}
</div>'''
    out = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>Page not found | Plofio</title>
<meta name="robots" content="noindex">
<link rel="icon" href="/favicon.ico" sizes="48x48">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Nunito:wght@600;700;800;900&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,700&display=swap">
<link rel="stylesheet" href="/assets/css/site.css">
{CONSENT_HEAD}
</head>
<body>
{body}
{CONSENT_BANNER}
<script src="/assets/js/site.js" defer></script>
</body>
</html>
'''
    open(os.path.join(ROOT, '404.html'), 'w', encoding='utf-8').write(out)


def sitemap(urls):
    rows = ''.join(f'  <url>\n    <loc>{SITE}{u}</loc>\n    <lastmod>{TODAY}</lastmod>\n  </url>\n' for u in urls)
    open(os.path.join(ROOT, 'sitemap.xml'), 'w', encoding='utf-8').write(
        f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{rows}</urlset>\n')


if __name__ == '__main__':
    built = []
    for key in PAGES:
        url, size = convert(key)
        built.append(url)
        print(f'{url:45} {size // 1024} KB')
    not_found()
    sitemap(built)
    print(f'{len(built)} pages, 404.html and sitemap.xml written')
