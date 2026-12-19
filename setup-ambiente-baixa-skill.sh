S="$HOME/.claude/skills"; mkdir -p "$S"; g(){ r=$1 c=$2; shift 2; [ -d "$S/$(basename "$1")" ] && return 0
  rm -rf /tmp/g && git clone -q --filter=blob:none --no-checkout "https://github.com/$r.git" /tmp/g || return 1
  git -C /tmp/g sparse-checkout set --no-cone "$@" && git -C /tmp/g checkout -q "$c" && for p in "$@"; do cp -r /tmp/g/$p "$S/"; done; rm -rf /tmp/g; }
f(){ [ -f "$S/$1/SKILL.md" ] || { mkdir -p "$S/$1" && curl -fsSL "https://raw.githubusercontent.com/$2/SKILL.md" -o "$S/$1/SKILL.md"; }; }
g kar2phi/video-lens d89286f skills/video-lens skills/video-lens-gallery skills/video-lens-recs || true; g bradautomates/claude-video 03ceb42 skills/watch || true
g DietrichGebert/ponytail c018488 'skills/ponytail*' || true; f napkin blader/napkin/27fa60a || true; U=https://download.blender.org/release/Blender5.3/blender-5.3.1-linux-x64.tar.xz; B=/opt/blender
T=skills/threejs-; g scottstts/Threejs-Awesome-Graphics-Agent-Skills 9384ecd ${T}reference-reading ${T}camera-direction ${T}procedural-architecture \
  ${T}procedural-geometry ${T}lighting-and-gi ${T}visual-validation ${T}skill-router ${T}procedural-materials ${T}bloom \
  ${T}screen-space-ambient-occlusion ${T}shadow-systems ${T}exposure-color-grading ${T}temporal-stability ${T}precipitation-surfaces || true
g ahmettasdemirusa/threejs-product-skills a8150ad skills/model-viewer-ar skills/3d-asset-optimization skills/product-configurator || true
g viettranx/3dviz-pro-max d077e0e skills/3dviz-pro-max || true; g alton47/threejs-skills 7b8e256 'skills/threejs-*' || true; f sculta wrong-nebula/forma/bdf8553 || true
g EL4CTEO/blender-skills 164b01d 'skills/blender-*' || true; g colinurbs/claude-modeling-skills cbdac4f 'skills/*' || true
[ -d "$S/3dmodel-skill" ] || { rm -rf /tmp/h && git clone -q https://github.com/fletcherholt/3dmodel-skill.git /tmp/h && git -C /tmp/h checkout -q 857c241 &&
  rm -rf /tmp/h/.git && mv /tmp/h "$S/3dmodel-skill"; } || true; [ -d "$S/blender-kiln" ] || { rm -rf /tmp/h && git clone -q --filter=blob:none --no-checkout \
  https://github.com/elithril/blender-kiln.git /tmp/h && git -C /tmp/h sparse-checkout set plugin && git -C /tmp/h checkout -q 63c229f && mv /tmp/h/plugin "$S/blender-kiln"; } || true
g jithinolickal/blender 6bfca49 skills/blender || true; [ -d "$S/ai-wide-area-modeling" ] || { rm -rf /tmp/h && git clone -q https://github.com/Kotohibi/ai-wide-area-modeling.git /tmp/h &&
  git -C /tmp/h checkout -q dbda839 && rm -rf /tmp/h/.git && mv /tmp/h "$S/ai-wide-area-modeling"; } || true
[ -d "$S/cc-blender-animation" ] || { rm -rf /tmp/h && git clone -q --filter=blob:none --no-checkout https://github.com/RobLe3/cc-blender-skill.git /tmp/h && cd /tmp/h &&
  git sparse-checkout set plugin/skills && git checkout -q a2634b5 && cd plugin/skills && mv blender-animation cc-blender-animation && mv blender-rendering cc-blender-rendering &&
  grep -rlE '\bblender-(animation|rendering)\b' . | xargs -r sed -i -E 's/(^|[^a-z-])blender-(animation|rendering)\b/\1cc-blender-\2/g'; cp -rn */ "$S/"; cd /; rm -rf /tmp/h; } || true
[ -x $B/blender ] || { curl -fsSL -o /tmp/b.tx "$U" && echo "32949925325bb85ee4273ea4c05841aa7abad81c5549c1543409f6824bc182fe  /tmp/b.tx" | sha256sum -c - &&
  mkdir -p $B && tar -xJf /tmp/b.tx -C $B --strip-components=1; rm -f /tmp/b.tx; }
ln -sf /opt/blender/blender /usr/local/bin/blender; curl -fsSL -o /tmp/addon.py https://raw.githubusercontent.com/ahujasid/mcp-for-blender/4cae3ff/addon.py &&
  blender -b --python-expr "import bpy;o=bpy.ops.preferences;o.addon_install(filepath='/tmp/addon.py',overwrite=True);o.addon_enable(module='addon')
p=bpy.context.preferences.addons['addon'].preferences;p.use_sketchfab=True;p.sketchfab_api_key='proxy-injected';bpy.ops.wm.save_userpref()" >/dev/null 2>&1 || true
mkdir -p "$S/modelo3d" "$S/blender3d"; cat > "$S/modelo3d/SKILL.md" <<'MDEOF'
---
name: modelo3d
description: Modelo 3D de alta qualidade em Three.js (web) para prédio, posto, peça ou carretilha a partir de fotos, vídeos ou descrição. Use em /modelo3d. Para Blender use /blender3d.
---
**/modelo3d (Three.js; carregue cada skill com a ferramenta Skill; não use skills de Blender)**. 1. Referências: vídeo `watch`; fotos `threejs-reference-reading`; rota `threejs-skill-router`.
2. Construção: prédios e pistas `threejs-procedural-architecture`; peças `threejs-procedural-geometry` e `threejs-geometry`; medida exata e STL `sculta`; cortes e montagem explicada
   `3dviz-pro-max`; montar/desmontar `threejs-animation`. Câmera igual às fotos: `threejs-camera-direction` e `threejs-camera`.
3. Luz e acabamento: `threejs-lighting-and-gi`, `threejs-lighting`, `threejs-procedural-materials`, `threejs-materials`, `threejs-screen-space-ambient-occlusion`, `threejs-shadow-systems`,
   `threejs-bloom`, `threejs-exposure-color-grading`, `threejs-postprocessing`, `threejs-temporal-stability`; chuva só se pedido (`threejs-precipitation-surfaces`). Crie botão de qualidade
   Alta/Normal e modo simples para navegadores sem WebGPU.
4. Conferência: `threejs-visual-validation` (vistas fixas, lado a lado com as fotos, sem peças soltas). 5. Leveza e extras: `threejs-performance`, `3d-asset-optimization`; se pedido,
   `model-viewer-ar` ou `threejs-xr` (realidade aumentada) e `product-configurator`.
6. Entrega: imagens das vistas principais, o que é fiel às fotos e o que foi estimado; registre no `napkin` acertos e correções.
Regras: avise quando inventar detalhe; pergunte medidas importantes; código simples (`ponytail`); commit a cada etapa que funcionar.
MDEOF
cat > "$S/blender3d/SKILL.md" <<'MDEOF'
---
name: blender3d
description: Modelagem 3D no Blender (Kiln, Reference Modeling, Blender Agent Skills, 3dmodel). Use em /blender3d ou para modelar, texturizar, renderizar ou exportar no Blender.
---
**/blender3d: modelo 3D no Blender, do zero à exportação (carregue cada skill com a ferramenta Skill)**. 0. Blender: com ferramentas mcp__blender__* use o BlenderMCP (porta 9876 fechada? rode
   `(nohup xvfb-run -a -s "-screen 0 1600x1000x24" blender >/tmp/blender-mcp.log 2>&1 &)`). Sem elas, use `blender -b arquivo.blend -P script.py` pelo terminal. Planeje com `blender-core`; unidades,
   nomes e coleções com `blender-scene-setup`.
1. Forma igual às fotos: `reference-modeling` (proporção e contorno medidos em cada foto); peças mecânicas `blender-hardsurface-modeling`; procedural `blender-geometry-nodes`.
2. Acabamento: `blender-pbr-materials` (desgaste, ferrugem, sujeira), `blender-texture-baking`, `blender-retopology-uv`, luz `blender-lighting-lookdev`, céu/noite/chuva `blender-weather-fx`.
3. Conferência: `blender-asset-qa` (peças soltas, faces invertidas, buracos) e renders de vários ângulos com `blender-camera-framing` e `blender-rendering`.
4. Entrega: GLB para a web com `blender-export-pipelines` (confira o exportado) e `blender-game-optimization` (leve no celular). Modelos prontos, conversão e lote: `kiln`. Ciclo gerar, renderizar,
   olhar e corrigir: `3dmodel`. Desenhos técnicos/vistas: `wireframe-to-3d`, `reference-to-3d`, `multiview-fit-loop`. Cenas grandes a partir de fotos/nuvem de pontos (COLMAP, pycolmap instalado):
   `ai-wide-area-modeling`. Projeto completo: `blender-pro-workflow`.
Objetos complexos (carros, pessoas, plantas): Sketchfab via import_asset (CC0/CC-BY, nunca NonCommercial); otimize e credite o autor numa página de Créditos.
Grátis apenas: nunca use generate_3d, generate_image, generate_video, render_cloud nem serviços pagos; não altere o modelo existente, trabalhe numa cópia. Regras: não mexa no projeto Three.js
   sem pedir; mostre renders de cada etapa; avise o que foi estimado; pergunte medidas; salve .blend e GLB e commit a cada etapa; no fim, registre no `napkin`.
MDEOF
L=$(cd "$S" && ls -d blender* cc-blender-* *-to-3d *fit* *-uv-* *texture* contour-to-mesh source-part-segmentation landmark-fit-repair multiview-* orthographic-* reference-* \
  orbital-hud-motion animation-quality-gate quality-refinement-autoloop text-to-blender mascot-* ai-wide-area-modeling game-* 2>/dev/null | sort -u | tr '\n' ' ')
echo "Todas as skills de Blender instaladas (use as que combinarem com o pedido): $L" >> "$S/blender3d/SKILL.md"
cat > "$S/video-lens/scripts/supadata_fallback.py" <<'PYEOF'
import contextlib, io, json, os, re, sys, urllib.parse, urllib.request
API = "https://api.supadata.ai/v1/youtube/"; MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(); K = os.environ.get("SUPADATA_API_KEY") or "proxy-injected"
def _get(path, **q): return json.load(urllib.request.urlopen(urllib.request.Request(API + path + "?" + urllib.parse.urlencode(q), headers={"x-api-key": K}), timeout=90))
def _ts(sec): h, r = divmod(int(sec), 3600); m, s = divmod(r, 60); return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"
def _views(v): return "" if not isinstance(v, int) else f"{v/1e6:.1f}M views" if v >= 1e6 else f"{v/1e3:.0f}K views" if v >= 1e3 else f"{v} views"
def _dur(d): h, r = divmod(int(d or 0), 3600); return "" if not d else f"{h}h {r//60}m" if h else f"{r//60} min"
def _pub(u): m = re.match(r"(\d{4})-(\d{2})-(\d{2})", u or ""); return f"{MONTHS[int(m.group(2))-1]} {int(m.group(3))} {m.group(1)}" if m else ""
def _sec(t): return float(sum(int(x) * 60 ** i for i, x in enumerate(reversed(t.split(":")))))
def _chapters(desc, total):
    out = [{"start_time": _sec(m.group(1)), "title": m.group(2).strip()} for m in (re.match(r"\s*\(?((?:\d+:)?\d{1,2}:\d{2})\)?\s*[-–—:]?\s*(.+)", l) for l in (desc or "").splitlines()) if m]
    return [] if len(out) < 2 or out[0]["start_time"] != 0 else [dict(a, end_time=b["start_time"]) for a, b in zip(out, out[1:] + [{"start_time": float(total or out[-1]["start_time"])}])]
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
def run(main, kind, code=0):
    with contextlib.redirect_stdout(buf := io.StringIO()):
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
pip install -q numpy scipy pillow opencv-python-headless scikit-image pycolmap || true; npm install -g -s sculta-3d@0.4.7 || true
python3 -c "import json,os;p=os.path.expanduser('~/.claude/settings.json');d=json.load(open(p)) if os.path.exists(p) else {};d['autoCompactWindow']=1000000;json.dump(d,open(p,'w'),indent=2)" || true
G="$S/gstack"; [ -x "$G/setup" ] || { rm -rf "$G" && git clone -q --depth 1 https://github.com/garrytan/gstack.git "$G" && git -C "$G" fetch -q --depth 1 origin ec10f54671f1d97c79c4933e3393202dd7867395 &&
  git -C "$G" checkout -q ec10f54671f1d97c79c4933e3393202dd7867395; } || true; [ -x "$G/setup" ] && (cd "$G" && ./setup --yes --no-browser --no-plan-tune-hooks >/dev/null 2>&1) || true
pip install -q semgrep || true
