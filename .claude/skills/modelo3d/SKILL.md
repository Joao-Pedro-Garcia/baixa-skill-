---
name: modelo3d
description:  Fluxo completo para um modelo 3D de alta qualidade em Three.js (web). Use quando o usuário digitar /modelo3d ou pedir para criar, refazer ou melhorar um modelo 3D em Three.js
  (prédio, posto, peça, carretilha) a partir de fotos, vídeos ou descrição. Para Blender use /blender3d.
---
**/modelo3d: modelo 3D top em Three.js (carregue cada skill com a ferramenta Skill; não use as skills de Blender aqui)**. 1. Referências: vídeo com `watch` (falhou? `--engine local` ou partes com
   `--start/--end`); fotos com `threejs-reference-reading`. Rota: `threejs-skill-router`.
2. Construção: prédios e pistas `threejs-procedural-architecture`; peças `threejs-procedural-geometry` e `threejs-geometry`; medida exata e STL `sculta`; cortes e montagem explicada
   `3dviz-pro-max`; montar/desmontar `threejs-animation`. Câmera igual às fotos: `threejs-camera-direction` e `threejs-camera`.
3. Luz e acabamento: `threejs-lighting-and-gi`, `threejs-lighting`, `threejs-procedural-materials`, `threejs-materials`, `threejs-screen-space-ambient-occlusion`, `threejs-shadow-systems`,
   `threejs-bloom`, `threejs-exposure-color-grading`, `threejs-postprocessing`, `threejs-temporal-stability`; chuva só se pedido (`threejs-precipitation-surfaces`). Crie botão de qualidade
   Alta/Normal e modo simples para navegadores sem WebGPU.
4. Conferência: `threejs-visual-validation` (vistas fixas, lado a lado com as fotos, sem peças soltas). 5. Leveza e extras: `threejs-performance`, `3d-asset-optimization`; se pedido,
   `model-viewer-ar` ou `threejs-xr` (realidade aumentada) e `product-configurator`.
6. Entrega: imagens das vistas principais, o que é fiel às fotos e o que foi estimado; registre no `napkin` acertos e correções.
Regras: avise quando inventar detalhe; pergunte medidas importantes; código simples (`ponytail`); commit a cada etapa que funcionar.
PADRÃO DE QUALIDADE OBRIGATÓRIO (vale sempre, sem o usuário pedir): 1) nenhum objeto real visível pode ser cubo/cilindro cru; modele a forma de verdade (perfil girado, chanfros, espessura, detalhes). 2) nada atravessando, flutuando ou afundado; papéis e placas com espessura. 3) materiais reais (madeira com veios, metal, vidro/plástico transparente, desgaste). 4) antes de entregar, aproxime a câmera em cada objeto, compare com as fotos e corrija o que parecer bloco ou falso; repita até passar. 5) entregue em alta resolução (≥1920 px), antes e depois lado a lado, dizendo o que ainda está estimado. 6) nunca mude posições aprovadas.
