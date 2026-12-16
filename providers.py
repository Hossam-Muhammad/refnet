import html as H
import re

import http


class Provider:
    """مزوّد أرقام عام — كل السلوك مبني على regex نصي عام."""

    def __init__(self, name, list_urls, msg_tpl, base):
        self.name = name
        self.list_urls = list_urls
        self.msg_tpl = msg_tpl
        self.base = base

    def numbers(self, prefixes=()):
        out, seen = [], set()
        for url in self.list_urls:
            try:
                page = http.get(url)
            except Exception:
                continue
            for m in re.finditer(r'href="[^"]*?(\d{9,15})', page):
                n = m.group(1)
                if n in seen:
                    continue
                if prefixes and not n.startswith(tuple(prefixes)):
                    continue
                seen.add(n)
                out.append(n)
        return out

    def lines(self, phone):
        try:
            page = http.get(self.msg_tpl.format(p=phone))
        except Exception:
            return []
        page = re.sub(r"<(script|style)[^>]*>.*?</\1>", "\n", page, flags=re.S)
        text = H.unescape(re.sub(r"<[^>]+>", "\n", page))
        return [l.strip() for l in text.splitlines() if len(l.strip()) > 6]


def all_providers():
    return [
        Provider("receive-smss",
                 ["https://receive-smss.com/",
                  "https://receive-smss.com/country/united-kingdom/",
                  "https://receive-smss.com/country/germany/"],
                 "https://receive-smss.com/sms/{p}/",
                 "https://receive-smss.com"),
        Provider("quackr",
                 ["https://quackr.io/temporary-numbers/united-kingdom",
                  "https://quackr.io/temporary-numbers/netherlands",
                  "https://quackr.io/temporary-numbers/poland"],
                 "https://quackr.io/temporary-number/{p}",
                 "https://quackr.io"),
    ]