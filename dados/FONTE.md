# Fonte dos dados

`megasena.csv`: resultados oficiais da Mega-Sena (concursos 1 a 3099, 11/03/1996 a 15/12/2026).
Cópia pública do repositório ArthurLacerdaa/mega-analise (commit 63fda21, 21/12/2026),
que atualiza os dados pela API da Caixa. O arquivo foi importado e validado com `msq.py importar`.

Para atualizar: baixe a planilha oficial em Loterias Caixa → Mega-Sena → Download de resultados
e rode `python3 .claude/skills/mega-sena/scripts/msq.py importar Mega-Sena.xlsx`.
