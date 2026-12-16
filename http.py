import time
import requests

UA = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
                    "(KHTML, like Gecko) Chrome/131.0 Safari/537.36",
      "Accept-Language": "en-US,en;q=0.9"}

_s = requests.Session()
_s.headers.update(UA)


def get(url, tries=3):
    last = None
    for i in range(tries):
        try:
            r = _s.get(url, timeout=25, allow_redirects=True)
            if r.status_code == 200:
                return r.text
            last = RuntimeError(f"{r.status_code} {url}")
        except Exception as e:
            last = e
        time.sleep(1.5 * (i + 1))
    raise last or RuntimeError(url)