---
name: agente
description: Divide o trabalho entre subagentes. Use em /agente ou quando houver várias tarefas independentes, ou um plano de implementação com tarefas separadas para executar com subagentes.
---
**/agente: trabalho com subagentes (carregue a skill escolhida com a ferramenta Skill e siga-a)**.
1. Escolha o modo:
   - **Plano pronto** (um plano com tarefas, por exemplo de `writing-plans`): use `subagent-driven-development`. Um subagente novo por tarefa, revisão depois de cada uma, na sessão atual.
   - **Tarefas soltas e independentes** (2 ou mais problemas sem estado compartilhado e sem ordem entre si, como bugs em arquivos diferentes ou pesquisas separadas): use `dispatching-parallel-agents`. Um subagente por tarefa, todos em paralelo.
   - **Tarefas que dependem umas das outras** ou que mexem nos mesmos arquivos: não divida. Faça em sequência ou monte primeiro um plano com `writing-plans`.
2. Antes de disparar, diga ao usuário em uma linha quantos subagentes vai usar e o que cada um faz.
3. No fim, junte os resultados, confira com `verification-before-completion` e apresente um resumo único.
