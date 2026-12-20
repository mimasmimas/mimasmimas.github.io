# NOVA 1.8.9 — site do modpack

🌐 **Site publicado:** https://mimasmimas.github.io/

Repositório: https://github.com/mimasmimas/mimasmimas.github.io

Site estático (HTML + CSS + JavaScript, sem build) com o catálogo de **69 mods e 8 texturas 16x para Minecraft 1.8.9 Forge**:
desempenho, PvP & HUD, Bedwars & Skywars, Survival & QoL, Visual & Áudio e Texturas 16x.

- Catálogo pesquisável com filtros por categoria, busca, ordenação e "só download direto".
- **66 itens com download direto** (58 mods + 8 texturas 16x, via Modrinth, CDN do CurseForge e GitHub Releases) e **11 mods que abrem a página oficial** já filtrada para 1.8.9.
- A categoria **Texturas 16x** reúne 8 pacotes de textura 16x para 1.8.9 (lista baseada no ranking de texturas PvP 1.8.9 do [minecraft.pl](https://minecraft.pl/pt-br/texturas-pvp/1-8-9)), com download direto pelo Modrinth.
- Botão **Baixar todos** que gera um instalador PowerShell (`instalar-mods-nova-1.8.9.ps1`): mods vão para `%APPDATA%\.minecraft\mods` e texturas `.zip` para `%APPDATA%\.minecraft\resourcepacks`.
- Página de instalação, avisos e FAQ. Nenhum cheat é incluído.

## Rodar localmente

```powershell
cd site-189
python servir.py            # http://127.0.0.1:8090
python servir.py --abrir    # abre o navegador
```

Também funciona abrindo `index.html` direto no navegador (os downloads via Modrinth usam a API pública com CORS liberado).

## Estrutura

```
site-189/
├── index.html              # página única
├── css/style.css           # estilos (tema escuro, responsivo)
├── js/dados.js             # catálogo gerado (não editar à mão)
├── js/app.js               # filtros, cards, downloads, instalador .ps1
├── favicon.svg
├── robots.txt
├── .nojekyll               # GitHub Pages: evita processamento do Jekyll
├── servir.py               # servidor local de teste
└── ferramentas/gerar_dados.py  # regenera js/dados.js a partir das APIs oficiais
```

## Atualizar o catálogo

```powershell
python ferramentas/gerar_dados.py
```

O script consulta a API pública do Modrinth, o cfwidget (CurseForge), o GitHub e verifica cada URL direta do CDN
antes de gerar `js/dados.js`. Requer apenas Python 3 e internet.

## Publicar no GitHub Pages

1. Crie um repositório público chamado `<organizacao>.github.io` (aqui: `mimasmimas.github.io`, na organização `mimasmimas`) e envie o conteúdo desta pasta para a branch `main`.
2. No GitHub: **Settings → Pages → Source: Deploy from a branch → Branch: `main` / `/ (root)` → Save**.
3. Em alguns minutos o site fica na raiz: `https://<organizacao>.github.io/` (aqui: `https://mimasmimas.github.io/`).

Ou, com o GitHub CLI autenticado:

```powershell
gh repo create mimasmimas.github.io --public --source . --push
gh api -X POST repos/mimasmimas/mimasmimas.github.io/pages -f "source[branch]=main" -f "source[path]=/"
```

## Avisos

- Os arquivos dos mods e das texturas **não são hospedados aqui**: os botões apontam para Modrinth, CurseForge, GitHub e sites oficiais dos autores.
- A lista de texturas 16x foi baseada no ranking de texturas PvP para 1.8.9 do minecraft.pl; todos os pacotes listados são 16x e têm arquivo para 1.8.9 no Modrinth.
- Mods marcados como **1.8.x** (ArmorStatusHUD, StatusEffectHUD, DirectionHUD, bspkrsCore e Dynamic Lights) são builds para 1.8 usados no 1.8.9 na prática, mas não são builds 1.8.9 oficiais.
- **HitDelayFix** e **Freelook** podem ser restritos em alguns servidores — o uso é por conta e risco do jogador.
- Projeto não afiliado à Mojang Studios ou Microsoft. Todos os mods pertencem aos seus respectivos autores.
