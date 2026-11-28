"""Screen recording of the TikTok integration for TikTok's app review (runs on GitHub Actions).
env: PANEL_PW (today's panel password), TEST_URL (mp4 to send)"""
import os
import time
from playwright.sync_api import sync_playwright

PANEL = 'https://n8-yso.site/webhook/tiktok'
PW = os.environ['PANEL_PW']
TEST_URL = os.environ['TEST_URL']
OUT = os.path.abspath('demo')
os.makedirs(OUT, exist_ok=True)

CAP_JS = """(t) => { let b = document.getElementById('__cap'); if (!b) { b = document.createElement('div'); b.id = '__cap';
  b.style.cssText = 'position:fixed;left:50%;bottom:22px;transform:translateX(-50%);z-index:99999;max-width:86%;background:rgba(22,24,35,.92);color:#fff;' +
  'font:600 19px/1.5 system-ui,Segoe UI,Arial;padding:12px 22px;border-radius:14px;box-shadow:0 8px 30px rgba(0,0,0,.3);direction:ltr;text-align:center';
  document.documentElement.appendChild(b); } b.textContent = t; }"""


def cap(page, text, hold=3.5):
    try:
        page.evaluate(CAP_JS, text)
    except Exception:  # noqa: BLE001
        pass
    time.sleep(hold)


def slow_scroll(page, y, steps=12):
    for k in range(steps):
        page.mouse.wheel(0, y / steps)
        time.sleep(0.12)


with sync_playwright() as p:
    br = p.chromium.launch(channel='chrome') if os.environ.get('USE_CHROME') else p.chromium.launch()
    ctx = br.new_context(viewport={'width': 1280, 'height': 800}, record_video_dir=OUT, record_video_size={'width': 1280, 'height': 800}, locale='en-US')
    page = ctx.new_page()
    page.goto(PANEL, wait_until='networkidle')
    cap(page, 'Quran Shorts Publisher — private control panel used only by the channel owner (@Relaxin_Quran)', 4.5)
    cap(page, 'Step 1: the owner signs in to the private panel with a daily password', 2.5)
    page.click('#pw')
    page.type('#pw', PW, delay=140)
    time.sleep(0.6)
    page.click('#enter')
    page.wait_for_selector('#app:not(.hide)', timeout=30000)
    time.sleep(1.5)
    cap(page, 'The TikTok account is connected with Login Kit — user.info.basic shows the display name and avatar to confirm the right account', 5)

    cap(page, 'Step 2: "Connect TikTok account" opens TikTok\'s official authorization page (Login Kit)', 3)
    page.evaluate("window.open = (u) => { location.href = u; }")
    print('URL:', page.url, '| TEXT:', page.evaluate('document.body ? document.body.innerText.slice(0, 400) : document.documentElement.outerHTML.slice(0, 400)'), flush=True)
    print('connect visible:', page.is_visible('#connect'), page.evaluate("(() => { const b = document.getElementById('connect').getBoundingClientRect(); return [b.x, b.y, b.width, b.height, document.getElementById('connect').className]; })()"), flush=True)
    page.evaluate("document.getElementById('connect').click()")
    try:
        page.wait_for_url('**tiktok.com/**', timeout=30000)
        page.wait_for_load_state('networkidle', timeout=30000)
    except Exception:  # noqa: BLE001
        pass
    time.sleep(1.5)
    cap(page, 'TikTok Login Kit consent screen — scopes requested: user.info.basic and video.upload. Redirect URI: n8-yso.site/webhook/tiktok-callback', 6)
    cap(page, 'After the owner approves, TikTok redirects back and the panel stores the token on the owner\'s private server', 4.5)
    page.goto(PANEL, wait_until='networkidle')
    page.wait_for_selector('#app:not(.hide)', timeout=30000)
    time.sleep(1.2)
    cap(page, 'Settings: publishing method = upload to the TikTok inbox as a draft (Direct Post is not used)', 4)
    slow_scroll(page, 520)
    cap(page, 'Step 3: when a new short is ready (here we send one manually), the app uploads the file with the Content Posting API', 3.5)
    page.click('#turl')
    page.type('#turl', TEST_URL, delay=25)
    time.sleep(0.8)
    page.click('#test')
    cap(page, 'Upload: POST /v2/post/publish/inbox/video/init/ (FILE_UPLOAD) → PUT video file → poll /v2/post/publish/status/fetch/', 6)
    for _ in range(10):
        time.sleep(6)
        page.evaluate('load()')
    slow_scroll(page, 600)
    cap(page, 'Status SEND_TO_USER_INBOX: TikTok sends an inbox notification to the creator', 5)
    cap(page, 'Step 4: the creator opens the notification in the TikTok app, reviews the video in TikTok\'s editor, adds the caption and publishes it himself', 6)
    cap(page, 'No other users\' data is accessed. Access can be revoked anytime from TikTok settings. Thank you!', 4)
    page.close()
    ctx.close()
    br.close()
vids = [f for f in os.listdir(OUT) if f.endswith('.webm')]
assert len(vids) == 1, vids
print('videos', vids)
