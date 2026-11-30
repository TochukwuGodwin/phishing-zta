"""Parse an .eml file into the fields the indicators need."""
import email, re
from email import policy
from email.utils import parseaddr
from html.parser import HTMLParser

URL_RE = re.compile(r"(?:https?|hxxps?)://[^\s<>\"')\]]+", re.I)

def refang(url: str) -> str:
    """Undo defanging (hxxp, [.]) so hosts can be compared."""
    return url.replace("hxxp", "http").replace("[.]", ".").replace("[:]", ":")

class _Links(HTMLParser):
    def __init__(self):
        super().__init__(); self.links = []; self._href = None; self._text = []; self.text = []
    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._href = dict(attrs).get("href"); self._text = []
    def handle_data(self, data):
        self.text.append(data)
        if self._href is not None: self._text.append(data)
    def handle_endtag(self, tag):
        if tag == "a" and self._href is not None:
            self.links.append((refang(self._href), "".join(self._text).strip())); self._href = None

def _auth(header: str, mech: str) -> str:
    m = re.search(rf"\b{mech}=(\w+)", header or "", re.I)
    return m.group(1).lower() if m else "none"

def _content(part) -> str:
    """Text of a MIME part; tolerant of unknown charsets and broken encodings found in real mail."""
    try:
        return part.get_content()
    except Exception:
        payload = part.get_payload(decode=True) or b""
        if not isinstance(payload, bytes): return str(payload)
        try:
            return payload.decode(part.get_content_charset() or "utf-8", "replace")
        except LookupError:                      # unknown charset name such as x-unknown
            return payload.decode("latin-1", "replace")

def parse_eml(path: str) -> dict:
    with open(path, "rb") as f:
        msg = email.message_from_binary_file(f, policy=policy.default)
    display, addr = parseaddr(str(msg.get("From", "")))
    reply_to = parseaddr(str(msg.get("Reply-To", "")))[1]
    auth = str(msg.get("Authentication-Results", ""))
    text, links, attachments = [], [], []
    for part in msg.walk():
        ctype = part.get_content_type()
        fname = part.get_filename()
        if fname:
            attachments.append(fname); continue
        if ctype in ("text/plain", "text/html"):
            content = _content(part)
            if ctype == "text/plain":
                text.append(content)
            else:
                p = _Links(); p.feed(content); links += p.links; text.append(" ".join(p.text))
    body = "\n".join(text)
    for u in URL_RE.findall(body):
        u = refang(u)
        if u not in [l[0] for l in links]: links.append((u, ""))
    age = msg.get("X-Domain-Age-Days")
    return dict(path=path, display=display, address=addr.lower(), reply_to=reply_to.lower(),
                subject=str(msg.get("Subject", "")), body=body, links=links, attachments=attachments,
                spf=_auth(auth, "spf"), dkim=_auth(auth, "dkim"), dmarc=_auth(auth, "dmarc"),
                domain_age_days=int(age) if age and str(age).isdigit() else None)
