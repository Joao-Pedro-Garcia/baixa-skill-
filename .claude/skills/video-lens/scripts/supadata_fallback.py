"""Fallback: when YouTube blocks this machine, fetch transcript/metadata through Supadata."""
import contextlib, io, json, os, re, sys, urllib.parse, urllib.request
API = "https://api.supadata.ai/v1/youtube/"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
def _get(path, **q):
    req = urllib.request.Request(API + path + "?" + urllib.parse.urlencode(q),
                                 headers={"x-api-key": os.environ.get("SUPADATA_API_KEY") or "proxy-injected"})
    with urllib.request.urlopen(req, timeout=90) as r:
        return json.load(r)
def _ts(sec):
    h, r = divmod(int(sec), 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
def _views(v):
    if not isinstance(v, int):
        return ""
    return f"{v/1e6:.1f}M views" if v >= 1e6 else f"{v/1e3:.0f}K views" if v >= 1e3 else f"{v} views"
def _dur(d):
    if not d:
        return ""
    h, r = divmod(int(d), 3600)
    return f"{h}h {r//60}m" if h else f"{r//60} min"
def _pub(u):
    m = re.match(r"(\d{4})-(\d{2})-(\d{2})", u or "")
    return f"{MONTHS[int(m.group(2))-1]} {int(m.group(3))} {m.group(1)}" if m else ""
def _chapters(desc, total):
    out = []
    for line in (desc or "").splitlines():
        m = re.match(r"\s*\(?((?:\d+:)?\d{1,2}:\d{2})\)?\s*[-–—:]?\s*(.+)", line)
        if m:
            p = [int(x) for x in m.group(1).split(":")]
            out.append({"start_time": float(sum(x * 60 ** i for i, x in enumerate(reversed(p)))), "title": m.group(2).strip()})
    if len(out) < 2 or out[0]["start_time"] != 0:
        return []
    for a, b in zip(out, out[1:] + [{"start_time": float(total or out[-1]["start_time"])}]):
        a["end_time"] = b["start_time"]
    return out
def transcript(mod, vid, lang):
    d = _get("transcript", **({"videoId": vid, "lang": lang} if lang else {"videoId": vid}))
    m = {}  # title etc. come from fetch_metadata (saves a Supadata credit)
    tl = d.get("lang") or ""
    if lang and tl and tl.split("-")[0] != lang.split("-")[0]:
        print(f'LANG_WARN: Requested language "{lang}" not available; using {tl}')
    mod.record_language(vid, tl, fallback=bool(lang and tl and tl.split("-")[0] != lang.split("-")[0]))
    print(f"TITLE: {m.get('title') or f'YouTube video {vid}'}\nCHANNEL: {(m.get('channel') or {}).get('name', '')}")
    print(f"PUBLISHED: {_pub(m.get('uploadDate'))}\nVIEWS: {_views(m.get('viewCount'))}\nDURATION: {_dur(m.get('duration'))}")
    print(f"DATE: {mod.datetime.date.today().isoformat()}\nLANG: {tl}")
    for seg in d.get("content") or []:
        print(f"[{_ts(seg.get('offset', 0) / 1000)}] {' '.join(str(seg.get('text', '')).split())}")
def metadata(mod, vid, _lang):
    m = _get("video", id=vid)
    desc = mod._clip_description(m.get("description") or "")
    ch = m.get("channel") or {}
    print(f"YTDLP_TITLE: {m.get('title') or ''}\nYTDLP_CHANNEL: {ch.get('name', '')}\nYTDLP_CHANNEL_ID: {ch.get('id', '')}")
    print(f"YTDLP_PUBLISHED: {_pub(m.get('uploadDate'))}\nYTDLP_VIEWS: {_views(m.get('viewCount'))}")
    print(f"YTDLP_DURATION: {_dur(m.get('duration'))}")
    print("YTDLP_DESC_HTML: " + ("<br>".join(mod._linkify(x) for x in desc.split("\n")) if desc else ""))
    print(f"YTDLP_CHAPTERS: {json.dumps(_chapters(m.get('description'), m.get('duration')))}\nYTDLP_LANGUAGE: ")
    mod.write_sidecar(vid, {"channel_id": ch.get("id"), "channel": ch.get("name"), "duration": m.get("duration")})
def run(main, kind):
    buf, code = io.StringIO(), 0
    with contextlib.redirect_stdout(buf):
        try:
            main()
        except SystemExit as e:
            code = e.code or 0
    out = buf.getvalue()
    args = [a for a in sys.argv[1:] if a != "--"]
    if not out.lstrip().startswith("ERROR:") or not args:
        sys.stdout.write(out)
        sys.exit(code)
    try:
        (transcript if kind == "transcript" else metadata)(sys.modules["__main__"], args[0], args[1] if len(args) > 1 else "")
    except Exception as e:
        sys.stdout.write(out.rstrip() + f" (Supadata fallback failed: {e})\n")
        sys.exit(code)
