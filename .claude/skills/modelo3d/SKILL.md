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
