import json, os, re, urllib.parse, urllib.request
from bs4 import BeautifulSoup

URL = "https://www.nu.ac.bd/recent-news-notice.php"
STATE_FILE = "seen.json"

req = urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"})
html = urllib.request.urlopen(req, timeout=20).read().decode("utf-8", errors="ignore")
soup = BeautifulSoup(html, "html.parser")

notices = []
for a in soup.select("a[href]"):
    text = re.sub(r"\s+", " ", a.get_text(" ", strip=True))
    href = a["href"].strip()
    if len(text) > 15 and ("notice" in href.lower() or "news" in href.lower() or ".pdf" in href.lower()):
        if not href.startswith("http"):
            href = "https://www.nu.ac.bd/" + href.lstrip("/")
        notices.append(f"{text}\n{href}")

notices = list(dict.fromkeys(notices))[:20]
if not notices:
    raise SystemExit("No notices parsed; skipping state update.")

seen = json.load(open(STATE_FILE)) if os.path.exists(STATE_FILE) else []
new_items = [n for n in notices if n not in seen]

if seen:
    for item in new_items[:5]:
        msg = urllib.parse.quote(f"New NU Notice:\n{item}")
        token, chat = os.environ["BOT_TOKEN"], os.environ["CHAT_ID"]
        urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage?chat_id={chat}&text={msg}")

json.dump(notices, open(STATE_FILE, "w"), indent=2)
