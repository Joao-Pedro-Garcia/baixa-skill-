# Instalar no computador (Windows)

Instruções para o Claude Code rodando localmente. O dono deste repositório quer no computador as skills que já usa na nuvem, o Blender e o Sketchfab. Não altere nenhum projeto dele (inclusive o jogo do Roblox).

## 1. Skills
- Clone este repositório, branch `claude/ecstatic-lovelace-fcv4kg`, numa pasta temporária. Se não houver Git: `winget install Git.Git`.
- Copie cada pasta de `.claude\skills` para `%USERPROFILE%\.claude\skills`. Se já existir uma com o mesmo nome, não substitua; avise no final.
- Clone `https://github.com/fletcherholt/3dmodel-skill` (commit `857c241`) e copie para `%USERPROFILE%\.claude\skills\3dmodel-skill`, sem a pasta `.git`.
- Não rode `setup-ambiente-baixa-skill.sh`: ele é só para Linux.

## 2. Programas
- Blender 5.2 ou mais novo. Se faltar: `winget install BlenderFoundation.Blender`.
- Se faltarem: Python, Node.js e uv (`winget install astral-sh.uv`).
- pip: `yt-dlp youtube-transcript-api numpy scipy pillow opencv-python-headless scikit-image`.
- npm: `npm install -g sculta-3d@0.4.7`.

## 3. BlenderMCP
- `uvx mcp-for-blender==2.6.7 install-addon`
- Registre na configuração de usuário do Claude Code o servidor MCP `blender`: comando `uvx mcp-for-blender==2.6.7`, variáveis `DISABLE_TELEMETRY=true` e `BLENDER_MCP_DISABLE_TELEMETRY=true`.
- Nunca use os recursos pagos: `generate_3d`, `generate_image`, `generate_video`, `render_cloud`.

## 4. Sketchfab
- Abra o Blender e ligue a opção do Sketchfab no BlenderMCP.
- O token fica salvo só no ambiente da nuvem e não vem junto. O usuário cola uma vez no painel do Blender. Nunca peça o token no chat.
- Use só modelos CC0 ou CC Attribution (nunca NonCommercial) e registre os créditos.

## 5. Diferenças em relação à nuvem
- No `/blender3d`, ignore os comandos com `xvfb-run`: aqui o Blender abre na tela.
- Para o Roblox, exporte nos formatos e limites de malha e textura dele, conferindo na documentação atual.

## No fim
Confira tudo e diga o que instalou, o que já existia e o que falhou. Peça para fechar e abrir o aplicativo do Claude, para os comandos novos aparecerem.
