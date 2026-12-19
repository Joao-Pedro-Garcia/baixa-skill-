---
name: blender3d
description: Modelagem 3D no Blender (Kiln, Reference Modeling, Blender Agent Skills, cc-blender-skill, blender, 3dmodel). Use em /blender3d ou para modelar, texturizar, renderizar ou exportar no
  Blender.
---
**/blender3d: modelo 3D no Blender, do zero à exportação (carregue cada skill com a ferramenta Skill)**. 0. Blender: com ferramentas mcp__blender__* use o BlenderMCP (porta 9876 fechada? rode
   `(nohup xvfb-run -a -s "-screen 0 1600x1000x24" blender >/tmp/blender-mcp.log 2>&1 &)`); sem elas, `blender -b arquivo.blend -P script.py`. Planeje: `blender-core`, `blender-pro-workflow`,
   `text-to-blender`, `blender-skill-harmonizer`; cena e unidades: `blender-scene-setup`.
1. Forma: fotos `reference-modeling`, `reference-to-3d`, `reference-analysis-validator`; desenhos/vistas `wireframe-to-3d`, `orthographic-registration`, `multiview-constraint-solver`,
   `multiview-fit-loop`, `contour-to-mesh`, `source-part-segmentation`, `landmark-fit-repair`, `fit-repair-optimizer`; modelagem `blender`, `blender-modeling`, `blender-hardsurface-modeling`,
   `blender-geometry-nodes`, `blender-sculpting`, `blender-environment-kits`; cenas grandes por fotos/nuvem de pontos (pycolmap) `ai-wide-area-modeling`; logos/mascotes `mascot-logo-reconstruction`.
2. Materiais e texturas: `blender-pbr-materials`, `blender-materials`, `blender-uv-texturing`, `atlas-uv-fitting`, `texture-driven-mesh-fitting`, `closed-surface-uv-coverage`,
   `blender-texture-baking`, `blender-retopology-uv`. Luz e câmera: `blender-lighting-lookdev`, `blender-lighting`, `reference-look-calibration`, `blender-weather-fx`, `blender-camera-framing`,
   `blender-cameras`.
3. Animação: `blender-animation`, `cc-blender-animation`, `texture-state-animation`, `orbital-hud-motion`, `animation-quality-gate`, `blender-simulation`.
4. Conferência e render: `blender-asset-qa`, `quality-refinement-autoloop`, `blender-rendering`, `cc-blender-rendering`, `blender-compositing`.
5. Entrega: `blender-export-pipelines`, `blender-export`, `blender-game-optimization`; modelos prontos, conversão e lote: `kiln`, `blender-pipeline-automation`; ciclo gerar-olhar-corrigir:
   `3dmodel`. Personagens, roupas, cabelo e jogos só se pedido (`blender-character-rigging`, `blender-clothing`, `blender-hair-grooming`, `game-asset-modeling` e outras game-*).
Modelos prontos (carros, pessoas, plantas, móveis, objetos complexos): prefira o Sketchfab via search_assets/import_asset (se desligado, ative no addon: use_sketchfab=True e sketchfab_api_key='proxy-injected'; o token real está no ambiente). Só licença CC0 ou CC Attribution, nunca NonCommercial; otimize com `3d-asset-optimization` e registre autor, link e licença numa página de Créditos.
Grátis apenas: nunca use generate_3d, generate_image, generate_video, render_cloud nem serviços pagos; não altere o modelo existente, trabalhe numa cópia. Regras: não mexa no projeto Three.js
   sem pedir; mostre renders de cada etapa; avise o que foi estimado; pergunte medidas; salve .blend e GLB e faça commit a cada etapa que funcionar.
No fim, registre no `napkin` os acertos, as correções do usuário e as medidas confirmadas.
PADRÃO DE QUALIDADE OBRIGATÓRIO (vale sempre, sem o usuário pedir): 1) nenhum objeto real visível pode ser cubo/cilindro cru; modele a forma de verdade (perfil girado, chanfros, espessura, detalhes). 2) nada atravessando, flutuando ou afundado; papéis e placas com espessura. 3) materiais reais (madeira com veios, metal, vidro/plástico transparente, desgaste). 4) antes de entregar, aproxime a câmera em cada objeto, compare com as fotos e corrija o que parecer bloco ou falso; repita até passar. 5) entregue em alta resolução (≥1920 px), antes e depois lado a lado, dizendo o que ainda está estimado. 6) nunca mude posições aprovadas.
