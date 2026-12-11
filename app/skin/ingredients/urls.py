"""Security review (defence in depth): only http(s) links are ever rendered as an href, whatever is stored."""


def web_url(url):
    url = (url or "").strip()
    return url if url.lower().startswith(("https://", "http://")) else ""
