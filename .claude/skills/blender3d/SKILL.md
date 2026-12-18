---
name: blender3d
description: >-
  Fluxo completo de modelagem 3D no Blender (Kiln, Reference Modeling, Blender Agent Skills, 3dmodel).
  Use quando o usuário digitar /blender3d ou pedir para modelar, texturizar, renderizar ou exportar no Blender.
---
# /blender3d: modelo 3D no Blender, do zero à exportação (carregue cada skill com a ferramenta Skill)
0. Blender: com ferramentas mcp__blender__* use o BlenderMCP (porta 9876 fechada? rode `(nohup xvfb-run -a -s "-screen 0 1600x1000x24" blender >/tmp/blender-mcp.log 2>&1 &)`).
   Sem elas, use `blender -b arquivo.blend -P script.py` pelo terminal. Planeje com `blender-core`; unidades, nomes e coleções com `blender-scene-setup`.
1. Forma igual às fotos: `reference-modeling` (proporção e contorno medidos em cada foto); peças mecânicas `blender-hardsurface-modeling`; procedural `blender-geometry-nodes`.
2. Acabamento: `blender-pbr-materials` (desgaste, ferrugem, sujeira), `blender-texture-baking`, `blender-retopology-uv`, luz `blender-lighting-lookdev`, céu/noite/chuva `blender-weather-fx`.
3. Conferência: `blender-asset-qa` (peças soltas, faces invertidas, buracos) e renders de vários ângulos com `blender-camera-framing` e `blender-rendering`.
4. Entrega: GLB para a web com `blender-export-pipelines` (confira o exportado) e `blender-game-optimization` (leve no celular). Modelos prontos, conversão e lote: `kiln`.
   Ciclo gerar, renderizar, olhar e corrigir: `3dmodel`. Desenhos técnicos/vistas: `wireframe-to-3d`, `reference-to-3d`, `multiview-fit-loop`.
   Cenas grandes a partir de fotos/nuvem de pontos (COLMAP, pycolmap instalado): `ai-wide-area-modeling`. Projeto completo: `blender-pro-workflow`.
Grátis apenas: nunca use generate_3d, generate_image, generate_video, render_cloud nem serviços pagos; não altere o modelo existente, trabalhe numa cópia.
Regras: não mexa no projeto Three.js sem pedir; mostre renders de cada etapa; avise o que foi estimado; pergunte medidas; salve .blend e GLB e faça commit a cada etapa que funcionar.
