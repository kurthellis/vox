"""Bounded, explicit RSS/Atom reads. No browser cookies, scripts or redirects."""
from datetime import datetime
from email.utils import parsedate_to_datetime
from http.client import HTTPSConnection
import ipaddress
import socket
import ssl
import xml.etree.ElementTree as ET
from urllib.parse import urlsplit, urljoin

from .intake import url, date
from .store import check, uid, rows, now

MAX_BYTES = 2_000_000


def public_url(link):
    u = urlsplit(url(link) or "")
    check(u.scheme == "https" and u.port in (None, 443), "Feeds require an HTTPS link on port 443")
    return u


def download(link, cap=MAX_BYTES, *, validators=None):
    u = public_url(link)
    ips = socket.getaddrinfo(u.hostname, 443, type=socket.SOCK_STREAM)
    check(ips and all(ipaddress.ip_address(ip[4][0]).is_global and
                      not ipaddress.ip_address(ip[4][0]).is_multicast for ip in ips), "Only public feeds supported")
    # Connect to the checked address; preserve the original TLS hostname.
    conn = HTTPSConnection(u.hostname, timeout=8, context=ssl.create_default_context())
    conn._create_connection = lambda addr, timeout, *args: socket.create_connection((ips[0][4][0], 443), timeout)
    try:
        headers = {"User-Agent": "VoxReader/1"}
        if validators:
            for k, field in [("If-None-Match", "etag"), ("If-Modified-Since", "modified")]:
                if validators.get(field):
                    headers[k] = validators[field]
        conn.request("GET", (u.path or "/") + ("?" + u.query if u.query else ""), headers=headers)
        result = conn.getresponse()
        if validators is not None and result.status == 304:
            return None, {}
        if result.status in (429,503):
            exc = ValueError(f"HTTP {result.status}. Publisher asked for a later check.")
            exc.retry_after = result.getheader("Retry-After")
            raise exc
        check(result.status == 200, f"HTTP {result.status}. Check permission and use the final HTTPS URL.")
        data = result.read(cap+1)
        check(len(data) <= cap, "Download too large")
        if validators is not None:
            return data, {"etag": result.getheader("ETag"), "modified": result.getheader("Last-Modified")}
        return data
    finally:
        conn.close()


def parse_feed(data, base, detailed=False):
    text = data.decode("utf-8-sig")
    check("<!DOCTYPE" not in text.upper() and "<!ENTITY" not in text.upper(), "DTD and entities are unsupported")
    root = ET.fromstring(text)
    for e in root.iter():
        e.tag = e.tag.split("}")[-1]
    check(root.tag in ("feed", "rss", "RDF"), "Expected RSS or Atom XML")
    found = {}
    for item in list(root.iter("item")) + list(root.iter("entry")):
        title = (item.findtext("title") or "").strip()
        link = next((n.get("href") or n.text for n in item.findall("link") if n.get("rel", "alternate") == "alternate"), None)
        if not title or not link:
            continue
        try:
            target = url(urljoin(base, link.strip()))
        except ValueError:
            continue
        stamp = item.findtext("published") or item.findtext("pubDate") or item.findtext("date")
        try:
            published = date(stamp)
        except ValueError:
            try:
                published = date(parsedate_to_datetime(stamp).isoformat())
            except (TypeError, ValueError, OverflowError):
                published = None
        author = item.findtext("author/name") or item.findtext("creator") or item.findtext("author")
        record = dict(url=target, title=title[:500], published=published, byline=(author or "").strip()[:280])
        found[target] = record if detailed else (target, title[:500], published)
        if len(found) == 80:
            break
    check(found, "No usable headlines. Previous results preserved.")
    return list(found.values())


def add(db, body):
    key = uid("feed")
    public_url(body["url"])
    check(body.get("permitted") is True, "Confirm you can use this feed")
    db.execute("INSERT INTO feed VALUES(?,?,?,?,NULL,NULL)", (key,body["study"],body["url"],body["title"]))
    return {"id":key}


def refresh(db, key):
    feed = rows(db, "SELECT * FROM feed WHERE id=?", key)
    check(feed, "Unknown feed")
    link = feed[0]["url"]
    try:
        items = parse_feed(download(link), link)
    except Exception as e:
        db.execute("UPDATE feed SET error=? WHERE id=?", (str(e)[:240],key))
        return {"problem": str(e)[:240]}
    db.execute("DELETE FROM headline WHERE feed=?", (key,))
    db.executemany("INSERT INTO headline VALUES(?,?,?,?)", [(key, *i) for i in items])
    db.execute("UPDATE feed SET refreshed=?,error=NULL WHERE id=?", (now(),key))
    return {"count":len(items)}
