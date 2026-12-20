# NOVA 1.8.9 — site do modpack

🌐 **Site publicado:** https://mimasmimas.github.io/

Repositório: https://github.com/mimasmimas/mimasmimas.github.io

Site estático (HTML + CSS + JavaScript, sem build) com o catálogo de **88 mods e 35 texturas 8x, 16x e 32x para Minecraft 1.8.9 Forge**:
desempenho, PvP & HUD, Bedwars & Skywars, Survival & QoL, Visual & Áudio e Texturas PvP.

- Catálogo pesquisável com filtros por categoria, busca, ordenação e "só download direto".
- **102 itens com download direto** (70 mods + 32 texturas, via Modrinth, CDN do CurseForge, GitHub e PVPRP) e **21 itens que abrem uma página para download manual** (18 mods e 3 texturas — página oficial, tópico do autor, página arquivada, vídeo de apresentação ou página do PVPRP).
- A lista de mods foi ampliada com os mods do pacote **Mods SATT** (1.8.9) que ainda não estavam no catálogo; os repetidos foram ignorados.
- A categoria **Texturas PvP** reúne 35 pacotes de textura para 1.8.9: 8 pacotes 16x do ranking do [minecraft.pl](https://minecraft.pl/pt-br/texturas-pvp/1-8-9) (download direto pelo Modrinth) e 27 pacotes selecionados entre os mais baixados do [PVPRP](https://pvprp.com/) com versão 1.8 (7 de 8x, 10 de 16x e 10 de 32x — o PVPRP não tem pacotes 36x), com ícones locais em `img/texturas/`.
- Link **Análise** no menu do topo (ao lado de Mods) e seção `#analise`: baixa o script `analisar-pc-nova-1.8.9.ps1`, gerado no navegador com o catálogo completo. Ele roda **100% localmente no PC do visitante** (nada é enviado pela internet): mostra Windows, RAM, CPU, GPU, Java, Forge 1.8.9, pastas `.minecraft\mods` e `resourcepacks`, fala os nomes dos 88 mods recomendados pelo site (instalados x faltando, por categoria), confere dependências e dá dicas conforme o PC. No final pergunta se o visitante quer instalar os mods recomendados que faltam (com download direto) + **1 textura aleatória** (sorteada com `Get-Random` entre as 32 diretas), sem sobrescrever nada, e lista os manuais com links.
- Botão **Baixar todos** que gera um instalador PowerShell (`instalar-mods-nova-1.8.9.ps1`): baixa os 70 mods para `%APPDATA%\.minecraft\mods` e **1 textura sorteada aleatoriamente entre as 32 diretas** (8x, 16x e 32x) para `%APPDATA%\.minecraft\resourcepacks`; os 21 itens manuais aparecem listados no final. O download tem cerca de 105 MB em média (70 mods ≈ 88 MB + 1 textura ≈ 17 MB).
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
├── js/app.js               # filtros, cards, downloads, instalador .ps1 e analisador do PC (.ps1)
├── img/texturas/           # ícones (256x256) das texturas do PVPRP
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

O script consulta a API pública do Modrinth, o cfwidget (CurseForge), o GitHub e as páginas públicas dos packs do PVPRP
(e verifica cada URL direta do CDN e do PVPRP) antes de gerar `js/dados.js`. Requer apenas Python 3 e internet.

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

- Os arquivos dos mods e das texturas **não são hospedados aqui**: os botões apontam para Modrinth, CurseForge, GitHub, PVPRP e sites oficiais dos autores.
- A lista de texturas foi baseada no ranking de texturas PvP para 1.8.9 do minecraft.pl (8 pacotes 16x no Modrinth) e nas texturas mais baixadas do PVPRP com versão 1.8 (27 pacotes: 7 de 8x, 10 de 16x e 10 de 32x; o PVPRP não tem pacotes 36x). Repetidos (FruitFul 32x, Dysfunctional's 8x) foram ignorados; o Potato Craft 8x ficou de fora porque, apesar da tag 1.8, usa a estrutura de pastas de versões 1.13+ (`textures/block`, `textures/item`, `pack_format` 64) e não funciona no 1.8.9.
- Três texturas do PVPRP abrem a página para baixar: **Zion & 8x** (o `.zip` oficial vem com uma pasta extra dentro — extraia e coloque a pasta em `resourcepacks`), **God Pack 8 8x** (arquivo `.7z` — extraia com 7-Zip/WinRAR) e **Marin Kitagawa 32x** (a página entrega um `.txt` com links do MediaFire — use o link "Pack 1.7.10-1.8.9").
- O PVPRP não envia cabeçalho CORS: o download individual pelo navegador salva o `.zip` com o nome original do servidor (com códigos `§` de cor); o instalador `.ps1` e o analisador salvam a textura sorteada com nome limpo (sem `§`, com a resolução entre colchetes).
- Os scripts `.ps1` gerados pelo site usam `System.Net.WebClient` para baixar os arquivos (e não `Invoke-WebRequest -OutFile`): no Windows PowerShell 5.1 o `-OutFile` falha com `[` e `]` no nome do arquivo, comuns nas texturas do PVPRP e em alguns mods.
- O Windows bloqueia scripts `.ps1` baixados por padrão (política de execução `Restricted`): clicar em "Abrir" no arquivo ou usar "Executar com PowerShell" abre uma janela que fecha na hora com erro. Por isso o site orienta a abrir o Windows PowerShell e colar o comando com `-ExecutionPolicy Bypass`, que libera só aquele script: `powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\analisar-pc-nova-1.8.9.ps1"` (e o equivalente para `instalar-mods-nova-1.8.9.ps1`). O botão "Copiar comando" copia esse comando.
- O analisador `analisar-pc-nova-1.8.9.ps1` e o instalador `instalar-mods-nova-1.8.9.ps1` não ficam hospedados no repositório: são gerados no navegador a partir de `js/dados.js` e baixados como arquivos de texto. A análise roda offline; a rede só é usada se o visitante responder `S` para instalar os mods que faltam + 1 textura aleatória.
- A página do PVPRP costuma pedir para visitar o canal do criador para apoiar o autor; o link direto do catálogo usa o `.zip` oficial hospedado no PVPRP sem esse passo.
- Mods marcados como **1.8.x** (ArmorStatusHUD, StatusEffectHUD, DirectionHUD, bspkrsCore e Dynamic Lights) são builds para 1.8 usados no 1.8.9 na prática, mas não são builds 1.8.9 oficiais.
- **HitDelayFix** e **Freelook** podem ser restritos em alguns servidores — o uso é por conta e risco do jogador.
- Alguns mods antigos do pacote **Mods SATT** (BetterDrop, PingTag Mod, Powns' Coords HUD, FastChat, FastRecraft, Fyu's Waypoints e OldAnimationsMod) não têm download direto verificado: o botão abre o tópico do autor, o vídeo de apresentação, a página oficial ou a página arquivada no Wayback Machine. O **Resource Pack Manager** (descontinuado pelo Aycy) baixa direto de um arquivo comunitário no GitHub com o mesmo jar 1.2 original.
- Projeto não afiliado à Mojang Studios ou Microsoft. Todos os mods e texturas pertencem aos seus respectivos autores.
