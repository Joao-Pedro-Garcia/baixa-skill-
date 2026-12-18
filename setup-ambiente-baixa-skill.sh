S="$HOME/.claude/skills"; mkdir -p "$S"  # skills de terceiros (MIT, sculta GPL-3, 3dmodel sem licença) + Blender 5.3.1 + BlenderMCP 2.6.7
g(){ r=$1 c=$2; shift 2; [ -d "$S/$(basename "$1")" ] && return 0
  rm -rf /tmp/g && git clone -q --filter=blob:none --no-checkout "https://github.com/$r.git" /tmp/g || return 1
  git -C /tmp/g sparse-checkout set --no-cone "$@" && git -C /tmp/g checkout -q "$c" && for p in "$@"; do cp -r /tmp/g/$p "$S/"; done; rm -rf /tmp/g; }
f(){ [ -f "$S/$1/SKILL.md" ] || { mkdir -p "$S/$1" && curl -fsSL "https://raw.githubusercontent.com/$2/SKILL.md" -o "$S/$1/SKILL.md"; }; }
g kar2phi/video-lens d89286f skills/video-lens skills/video-lens-gallery skills/video-lens-recs || true; g bradautomates/claude-video 03ceb42 skills/watch || true
g DietrichGebert/ponytail c018488 'skills/ponytail*' || true; f napkin blader/napkin/27fa60a || true
T=skills/threejs-; g scottstts/Threejs-Awesome-Graphics-Agent-Skills 9384ecd ${T}reference-reading ${T}camera-direction ${T}procedural-architecture \
  ${T}procedural-geometry ${T}lighting-and-gi ${T}visual-validation ${T}skill-router ${T}procedural-materials ${T}bloom \
  ${T}screen-space-ambient-occlusion ${T}shadow-systems ${T}exposure-color-grading ${T}temporal-stability ${T}precipitation-surfaces || true
g ahmettasdemirusa/threejs-product-skills a8150ad skills/model-viewer-ar skills/3d-asset-optimization skills/product-configurator || true
g viettranx/3dviz-pro-max d077e0e skills/3dviz-pro-max || true; g alton47/threejs-skills 7b8e256 'skills/threejs-*' || true; f sculta wrong-nebula/forma/bdf8553 || true
g EL4CTEO/blender-skills 164b01d 'skills/blender-*' || true; g colinurbs/claude-modeling-skills cbdac4f 'skills/*' || true
[ -d "$S/3dmodel-skill" ] || { rm -rf /tmp/h && git clone -q https://github.com/fletcherholt/3dmodel-skill.git /tmp/h && git -C /tmp/h checkout -q 857c241 &&
  rm -rf /tmp/h/.git && mv /tmp/h "$S/3dmodel-skill"; } || true; [ -d "$S/blender-kiln" ] || { rm -rf /tmp/h && git clone -q --filter=blob:none --no-checkout \
  https://github.com/elithril/blender-kiln.git /tmp/h && git -C /tmp/h sparse-checkout set plugin && git -C /tmp/h checkout -q 63c229f && mv /tmp/h/plugin "$S/blender-kiln"; } || true
U=https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz; B=/opt/blender
[ -x $B/blender ] || { curl -fsSL -o /tmp/b.tx "$U" && echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  /tmp/b.tx" | sha256sum -c - &&
  mkdir -p $B && tar -xJf /tmp/b.tx -C $B --strip-components=1; rm -f /tmp/b.tx; }
ln -sf /opt/blender/blender /usr/local/bin/blender; curl -fsSL -o /tmp/addon.py https://raw.githubusercontent.com/ahujasid/mcp-for-blender/4cae3ff/addon.py &&
  blender -b --python-expr "import bpy;o=bpy.ops.preferences;o.addon_install(filepath='/tmp/addon.py',overwrite=True);o.addon_enable(module='addon');bpy.ops.wm.save_userpref()" >/dev/null 2>&1 || true
claude mcp add blender --scope user -e DISABLE_TELEMETRY=true -e BLENDER_MCP_DISABLE_TELEMETRY=true -- uvx --quiet mcp-for-blender==2.6.7 >/dev/null 2>&1 || true
mkdir -p "$S/modelo3d"; cat > "$S/modelo3d/SKILL.md" <<'MDEOF'
---
name: modelo3d
description: >-
  Fluxo completo para um modelo 3D de alta qualidade (Three.js na web, peças exatas e STL).
  Use quando o usuário digitar /modelo3d ou pedir para criar, refazer ou melhorar um modelo 3D
  (prédio, posto, peça, carretilha, máquina) a partir de fotos, vídeos ou descrição.
---
# /modelo3d: modelo 3D top, do zero ao acabamento
Siga as etapas em ordem. Carregue cada skill com a ferramenta Skill quando chegar a vez dela.
1. Referências: vídeo com `watch` (se o Gemini falhar, `--engine local` ou partes com `--start/--end`).
   Fotos e quadros com `threejs-reference-reading`: elementos, medidas, materiais, luz e o que não aparece.
2. Rota: `threejs-skill-router` escolhe só as skills necessárias.
3. Construção: prédios, coberturas, fachadas e pistas com `threejs-procedural-architecture`;
   peças mecânicas e montagens (eixos, engrenagens, carcaças, parafusos) com `threejs-procedural-geometry`;
   peça com medida exata, conferência sem buraco ou exportação STL/GLB com `sculta`.
   Montagem explicada, peças com nome e cortes interativos com `3dviz-pro-max`.
4. Câmera: para comparar com fotos reais, case FOV, altura e ângulo com `threejs-camera-direction`.
5. Luz: dia, noite e reflexos coerentes com `threejs-lighting-and-gi`.
6. Acabamento realista: `threejs-procedural-materials`, `threejs-screen-space-ambient-occlusion`,
   `threejs-shadow-systems`, `threejs-bloom` (luzes à noite), `threejs-exposure-color-grading`,
   `threejs-temporal-stability`; chuva e asfalto molhado só se pedido (`threejs-precipitation-surfaces`).
   Crie um botão de qualidade Alta/Normal e um modo simples para navegadores sem WebGPU.
7. Conferência: `threejs-visual-validation` (vistas fixas, lado a lado com as fotos, sem peças soltas).
8. Leveza e extras: `3d-asset-optimization` para abrir rápido no celular; se pedido,
   `model-viewer-ar` (ver em realidade aumentada) e `product-configurator` (trocar cores e peças).
9. Entrega: imagens das vistas principais, o que é fiel às fotos e o que foi estimado.
   Registre no `napkin` os acertos e as correções do usuário.
Regras: avise quando inventar detalhe que as fotos não mostram; pergunte medidas importantes;
mantenha o código simples (`ponytail`); faça commit a cada etapa que funcionar.
MDEOF
cat > "$S/video-lens/scripts/supadata_fallback.py" <<'PYEOF'
import contextlib, io, json, os, re, sys, urllib.parse, urllib.request
API = "https://api.supadata.ai/v1/youtube/"; MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(); K = os.environ.get("SUPADATA_API_KEY") or "proxy-injected"
def _get(path, **q):
    with urllib.request.urlopen(urllib.request.Request(API + path + "?" + urllib.parse.urlencode(q), headers={"x-api-key": K}), timeout=90) as r: return json.load(r)
def _ts(sec): h, r = divmod(int(sec), 3600); m, s = divmod(r, 60); return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
def _views(v): return "" if not isinstance(v, int) else f"{v/1e6:.1f}M views" if v >= 1e6 else f"{v/1e3:.0f}K views" if v >= 1e3 else f"{v} views"
def _dur(d): h, r = divmod(int(d or 0), 3600); return "" if not d else f"{h}h {r//60}m" if h else f"{r//60} min"
def _pub(u): m = re.match(r"(\d{4})-(\d{2})-(\d{2})", u or ""); return f"{MONTHS[int(m.group(2))-1]} {int(m.group(3))} {m.group(1)}" if m else ""
def _sec(t): return float(sum(int(x) * 60 ** i for i, x in enumerate(reversed(t.split(":")))))
def _chapters(desc, total):
    ms = [re.match(r"\s*\(?((?:\d+:)?\d{1,2}:\d{2})\)?\s*[-–—:]?\s*(.+)", l) for l in (desc or "").splitlines()]
    out = [{"start_time": _sec(m.group(1)), "title": m.group(2).strip()} for m in ms if m]
    if len(out) < 2 or out[0]["start_time"] != 0: return []
    for a, b in zip(out, out[1:] + [{"start_time": float(total or out[-1]["start_time"])}]): a["end_time"] = b["start_time"]
    return out
def transcript(mod, vid, lang):
    d = _get("transcript", **({"videoId": vid, "lang": lang} if lang else {"videoId": vid})); tl = d.get("lang") or ""; off = bool(lang and tl and tl.split("-")[0] != lang.split("-")[0])
    if off: print(f'LANG_WARN: Requested language "{lang}" not available; using {tl}')
    mod.record_language(vid, tl, fallback=off); print(f"TITLE: YouTube video {vid}\nCHANNEL: \nPUBLISHED: \nVIEWS: \nDURATION: \nDATE: {mod.datetime.date.today().isoformat()}\nLANG: {tl}")
    for seg in d.get("content") or []: print(f"[{_ts(seg.get('offset', 0) / 1000)}] {' '.join(str(seg.get('text', '')).split())}")
def metadata(mod, vid, _lang):
    m = _get("video", id=vid); desc = mod._clip_description(m.get("description") or ""); ch = m.get("channel") or {}
    print(f"YTDLP_TITLE: {m.get('title') or ''}\nYTDLP_CHANNEL: {ch.get('name', '')}\nYTDLP_CHANNEL_ID: {ch.get('id', '')}")
    print(f"YTDLP_PUBLISHED: {_pub(m.get('uploadDate'))}\nYTDLP_VIEWS: {_views(m.get('viewCount'))}\nYTDLP_DURATION: {_dur(m.get('duration'))}")
    print("YTDLP_DESC_HTML: " + ("<br>".join(mod._linkify(x) for x in desc.split("\n")) if desc else ""))
    print(f"YTDLP_CHAPTERS: {json.dumps(_chapters(m.get('description'), m.get('duration')))}\nYTDLP_LANGUAGE: ")
    mod.write_sidecar(vid, {"channel_id": ch.get("id"), "channel": ch.get("name"), "duration": m.get("duration")})
def run(main, kind):
    buf, code = io.StringIO(), 0
    with contextlib.redirect_stdout(buf):
        try: main()
        except SystemExit as e: code = e.code or 0
    out = buf.getvalue(); args = [a for a in sys.argv[1:] if a != "--"]
    if not out.lstrip().startswith("ERROR:") or not args: sys.stdout.write(out); sys.exit(code)
    try: (transcript if kind == "transcript" else metadata)(sys.modules["__main__"], args[0], args[1] if len(args) > 1 else "")
    except Exception as e: sys.stdout.write(out.rstrip() + f" (Supadata fallback failed: {e})\n"); sys.exit(code)
PYEOF
for k in transcript metadata; do sed -i "s/^    main()$/    __import__(\"supadata_fallback\").run(main, \"$k\")/" "$S/video-lens/scripts/fetch_$k.py"; done
mkdir -p "$HOME/.config/watch"; grep -q '^GEMINI_API_KEY=' "$HOME/.config/watch/.env" 2>/dev/null || echo 'GEMINI_API_KEY=proxy-injected' >> "$HOME/.config/watch/.env"
python3 "$S/watch/scripts/setup.py" --engine gemini >/dev/null 2>&1 || true; pip install -q youtube-transcript-api yt-dlp || true
pip install -q numpy scipy pillow opencv-python-headless scikit-image || true; npm install -g -s sculta-3d@0.4.7 || true
python3 - <<'PY' || true
import json,os;p=os.path.expanduser('~/.claude/settings.json');d=json.load(open(p)) if os.path.exists(p) else {};d['autoCompactWindow']=1000000
c="bash -c '(: </dev/tcp/127.0.0.1/9876) 2>/dev/null || (nohup xvfb-run -a -s \"-screen 0 1600x1000x24\" blender >/tmp/blender-mcp.log 2>&1 &)'"
d.setdefault('hooks',{})['SessionStart']=[{'hooks':[{'type':'command','command':c}]}];json.dump(d,open(p,'w'),indent=2)
PY
