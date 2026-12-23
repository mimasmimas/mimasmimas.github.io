# NOVA 1.8.9 — site do modpack

🌐 **Site publicado:** https://mimasmimas.github.io/

Repositório: https://github.com/mimasmimas/mimasmimas.github.io

Site estático (HTML + CSS + JavaScript, sem build) com o catálogo de **84 mods e 171 texturas (8x, 16x, 32x, 256x e pacotes de céu) para Minecraft 1.8.9 Forge**:
desempenho, PvP & HUD, Bedwars & Skywars, Survival & QoL, Visual & Áudio e Texturas PvP.

- Catálogo pesquisável com filtros por categoria, busca, ordenação e "só download direto". Há também filtros combináveis por **resolução** (`8x`, `16x`, `32x`, `256x` e `Céu`) e por **fonte** (`Modrinth`, `CurseForge`, `GitHub`, `PVPRP`, `PacksMC`, `GitHub Releases` e `Site oficial / páginas`), com as contagens de cada opção nos menus.
- **Minha lista** (favoritos): cada card tem um botão de coração que adiciona/remove o item de uma lista salva só no navegador (`localStorage`, chave `nova189.minhaLista.v1`, formato `{versao: 1, itens: [ids]}` na ordem do catálogo). O botão **Minha lista** no topo (com contador) abre um painel para revisar e remover itens, **ver só a minha lista** como filtro (`#soMinhaLista`), **exportar** (`minha-lista-nova-1.8.9.json`), **importar** um `.json` (objeto `{versao, itens}` ou array direto de IDs; desconhecidos e duplicados são ignorados), **limpar** e gerar o **instalador personalizado**.
- **Instalador personalizado** (`instalar-minha-lista-nova-1.8.9.ps1`): gerado no navegador só com os itens marcados em Minha lista. Baixa os itens com download direto (inclusive alternativas escolhidas) para `%APPDATA%\.minecraft\mods` ou `%APPDATA%\.minecraft\resourcepacks` conforme o tipo, sem sobrescrever arquivos; os itens manuais entram apenas como links no final do script (e o comando PowerShell só aparece quando há pelo menos um download direto). Roda com `powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\instalar-minha-lista-nova-1.8.9.ps1"`.
- **Lightbox do ícone / galeria**: o ícone dos 233 itens com imagem virou um botão que abre a visualização ampliada com imagem 256px, categoria, badges, descrição, metadados (fonte, resolução, arquivo, autor, versão e compatibilidade) e ações — **Baixar** (nos diretos) ou **Abrir página** (nos manuais), favorito (**Minha lista** / **Na minha lista**) e **Copiar link**. A URL recebe `?item=id` enquanto a visualização está aberta (`?item=id` no carregamento abre o item direto) e o parâmetro é removido ao fechar no X, no fundo ou com `Esc`. Os 22 itens sem imagem mantêm o ícone de letra.
- **156 itens com download direto** (67 mods + 89 texturas, via Modrinth, CDN do CurseForge, GitHub, GitHub Releases do próprio site, PVPRP e Summer 16x do PacksMC) e **99 itens que abrem uma página para download manual** (17 mods e 82 texturas — página oficial, tópico do autor, página arquivada, vídeo de apresentação, página do PVPRP ou página do PacksMC).
- Dos 84 mods, **69 são recomendados** (54 com download direto + 15 que abrem página) e **15 são alternativos** (13 com download direto + 2 manuais): a instalação automática (site, instalador `.ps1`, analisador `.ps1` e Nova Launcher) instala só os mods recomendados com download direto + 1 textura sorteada entre todas as 89 texturas diretas; os alternativos continuam no catálogo com botão "Baixar" individual e são listados à parte.
- A lista de mods foi ampliada com os mods do pacote **Mods SATT** (1.8.9) que ainda não estavam no catálogo; os repetidos foram ignorados.
- A categoria **Texturas PvP** reúne 171 pacotes de textura para 1.8.9: 8 pacotes 16x do ranking do [minecraft.pl](https://minecraft.pl/pt-br/texturas-pvp/1-8-9) (download direto pelo Modrinth), 27 pacotes selecionados entre os mais baixados do [PVPRP](https://pvprp.com/) com versão 1.8 (7 de 8x, 10 de 16x e 10 de 32x — o PVPRP não tem pacotes 36x), 80 pacotes do [PacksMC](https://packsmc.com/texture-packs/1-8-9) (59 de 16x e 21 de 32x: todos os pacotes 16x/32x do top 100 da categoria 1.8.9 do site, que também não tem 36x) e **56 pacotes enviados pelo mantenedor do catálogo** no [GitHub Releases do site](https://github.com/mimasmimas/mimasmimas.github.io/releases/tag/texturas-1.8.9-v1) (tag `texturas-1.8.9-v1`: 53 de 16x, 1 de 256x — Naruto 256x — e 2 pacotes só de céu para OptiFine — Emilia Sky e Sakura Night Sky; o Pokémon! 16x-32x entra como 16x). O Summer 16x do PacksMC ganhou download direto pelo mesmo Release (`summer-16x.zip`). Ícones locais em `img/texturas/` (256x256) para as 163 texturas do PVPRP, PacksMC e GitHub Releases; as 8 do Modrinth usam o ícone oficial. Do total, 89 texturas têm download direto (8 do Modrinth, 24 do PVPRP, 56 do GitHub Releases e o Summer 16x do PacksMC) e 82 abrem a página do pacote (3 do PVPRP e 79 do PacksMC).
- Link **Nova Launcher** no menu do topo (ao lado de Mods) e seção `#analise`: promove o **Nova Launcher** (`downloads/NovaLauncher.exe`, SHA-256 publicado na página e em `downloads/NovaLauncher.exe.sha256`), um programa para Windows 10/11 que analisa o PC, encontra o `.minecraft` e as instâncias de launchers (oficial, CurseForge, Prism/MultiMC, GDLauncher), deixa escolher a instância Forge 1.8.9, identifica as pastas `mods` e `resourcepacks` e traz uma loja com os 255 itens do catálogo para baixar direto no app (sem passar pelo site) ou abrir a página dos itens manuais (incluindo as texturas do PacksMC), sem sobrescrever arquivos. Baixar o launcher é opcional. Na mesma seção, dentro de um `<details>`, fica o analisador alternativo em PowerShell (`analisar-pc-nova-1.8.9.ps1`), gerado no navegador com o catálogo completo: roda 100% localmente, mostra Windows, RAM, CPU, GPU, Java, Forge 1.8.9 e as pastas do Minecraft, fala os nomes dos 84 mods do site (69 recomendados + 15 alternativos; instalados x faltando, por categoria) e das 171 texturas, confere dependências e dá dicas; se o visitante responder `S`, instala os mods recomendados que faltam (com download direto) + **1 textura aleatória** (sorteada com `Get-Random` entre as 89 diretas), sem sobrescrever nada, e lista os manuais e as alternativas com links.
- Botão **Baixar todos** que gera um instalador PowerShell (`instalar-mods-nova-1.8.9.ps1`): baixa os 54 mods recomendados para `%APPDATA%\.minecraft\mods` e **1 textura sorteada aleatoriamente entre as 89 diretas** (8x, 16x, 32x, 256x e céu) para `%APPDATA%\.minecraft\resourcepacks`; os 99 itens manuais (17 mods e 82 texturas, incluindo as 79 manuais do PacksMC) e os 15 mods alternativos aparecem listados no final. O download tem cerca de 90 MB em média (54 mods ≈ 71 MB + 1 textura ≈ 19 MB).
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
├── js/app.js               # filtros, cards, Minha lista, lightbox, downloads, instalador .ps1 e analisador do PC (.ps1)
├── img/texturas/           # ícones (256x256) das texturas do PVPRP, do PacksMC (pmc-*.png) e do GitHub Releases (rel-*.png)
├── img/launcher.png        # captura da interface do Nova Launcher usada na seção Nova Launcher
├── downloads/
│   ├── NovaLauncher.exe    # executável publicado (Windows 10/11, 64 bits)
│   └── NovaLauncher.exe.sha256
├── launcher/               # código-fonte do Nova Launcher (Python + pywebview + PyInstaller)
│   ├── nova_launcher.py    # entrada do app (janela, --selftest e --smoke)
│   ├── backend/            # hardware, minecraft, analise, catalogo, chaves, downloads, api
│   ├── ui/                 # interface (index.html, style.css, app.js, fontes e ícones das texturas)
│   ├── catalogo.json       # catálogo embutido no exe (gerado a partir de js/dados.js)
│   ├── nova.ico            # ícone do executável
│   └── tools/              # gerar_assets.py (catálogo/ícones/fontes) e gerar_icone.py
├── favicon.svg
├── robots.txt
├── .nojekyll               # GitHub Pages: evita processamento do Jekyll
├── .gitignore              # ignora launcher/build, launcher/dist e __pycache__
├── servir.py               # servidor local de teste
└── ferramentas/gerar_dados.py  # regenera js/dados.js a partir das APIs oficiais
```

## Minha lista, filtros e lightbox

- **Minha lista**: os favoritos ficam no `localStorage` do navegador (chave `nova189.minhaLista.v1`), não são enviados ao site e não sincronizam entre dispositivos. Para levar a lista para outro navegador ou PC, use **Exportar lista (.json)** e **Importar lista** no painel **Minha lista** (o arquivo gerado tem `{"versao": 1, "itens": [...]}`; a importação também aceita um array direto de IDs e soma os itens novos à lista atual).
- **Instalador personalizado**: `instalar-minha-lista-nova-1.8.9.ps1` é gerado no navegador a partir do catálogo e baixa somente os itens marcados com download direto; itens manuais (página do PVPRP/PacksMC, site oficial etc.) aparecem listados com seus links no final do script. Se a lista tiver só itens manuais, o script roda sem baixar nada e apenas mostra os links. Como os demais `.ps1`, usa `System.Net.WebClient` e nunca sobrescreve arquivos.
- **Filtros de resolução e fonte**: os menus `#filtroRes` e `#filtroFonte` combinam entre si, com a busca, com as pílulas de categoria, com "Só download direto" e com "Só minha lista". O botão **Limpar filtros** zera todos esses filtros de uma vez.
- **Lightbox e links individuais**: `?item=<id>` (por exemplo, `https://mimasmimas.github.io/?item=rel-naruto-256x`) abre a visualização ampliada já no carregamento e o botão **Copiar link** gera essa URL. Fechar no X, clicar no fundo ou pressionar `Esc` fecha e remove apenas o parâmetro `item` da URL. Itens sem imagem de ícone não abrem o lightbox.

## Atualizar o catálogo

```powershell
python ferramentas/gerar_dados.py
```

O script consulta a API pública do Modrinth, o cfwidget (CurseForge), o GitHub, as páginas públicas dos packs do PVPRP e as páginas públicas dos 80 packs do PacksMC (e verifica cada URL direta do CDN, do PVPRP e do GitHub Releases do site) antes de gerar `js/dados.js`. Requer apenas Python 3 e internet. Os 80 itens do PacksMC não têm link direto (exceto o Summer 16x, que baixa pelo GitHub Releases): o `url` de cada um abre a página do pacote já com `?version=1.8.9`. As 56 texturas do GitHub Releases são declaradas em `TEXTURAS_RELEASE` com o nome do asset em `arquivo` e baixam de `https://github.com/mimasmimas/mimasmimas.github.io/releases/download/texturas-1.8.9-v1/<arquivo>`.

## Nova Launcher

O **Nova Launcher** (`downloads/NovaLauncher.exe`) é o programa para Windows que acompanha o site — baixar o launcher é opcional. Ele embute o catálogo completo (`launcher/catalogo.json`, gerado a partir de `js/dados.js`) e funciona assim:

- **Início**: mostra o hardware (Windows, RAM, CPU, GPU, Java e a resolução de textura recomendada), encontra o `.minecraft` e as instâncias (launcher oficial + `launcher_profiles.json`, CurseForge, Prism/MultiMC, GDLauncher e pastas adicionadas pelo usuário) e destaca as que têm **Forge 1.8.9**. Para cada instância mostra as pastas `mods` e `resourcepacks` (criando-as se não existirem).
- **Análise do PC**: compara os arquivos da instância com o catálogo (84 mods e 171 texturas: 69 mods recomendados — 54 com download direto + 15 manuais — e 15 alternativos; 89 texturas com download direto e 82 manuais, incluindo as 79 manuais do PacksMC) e mostra o que já está instalado, o que falta (recomendados x alternativos), dependências faltando, texturas recomendadas para o PC e dicas.
- **Loja de mods**: busca, filtros, ordenação e cards dos 255 itens; itens com download direto baixam para `mods` ou `resourcepacks` da instância selecionada sem sobrescrever nada, e os manuais (17 mods e 82 texturas, incluindo as 79 manuais do PacksMC) abrem a página oficial no navegador. O botão de pacote baixa os 54 mods recomendados que faltam + 1 textura recomendada; os 15 mods alternativos ficam para baixar um a um.
- **Fontes**: somente as URLs oficiais do catálogo (Modrinth, CurseForge CDN, GitHub, inclusive o GitHub Releases das texturas, PVPRP e PacksMC) e as páginas oficiais (Forge, Minecraft, site). Configuração em `%APPDATA%\NovaLauncher\config.json` e log em `%APPDATA%\NovaLauncher\nova_launcher.log`.

### Rodar a partir do código

```powershell
python -m pip install pywebview pyinstaller
python launcher\nova_launcher.py
python launcher\nova_launcher.py --selftest launcher_selftest.json
python launcher\nova_launcher.py --smoke launcher_smoke.json --smoke-espera 1.5
```

O `--selftest` confere catálogo, UI, imagens, fontes e chaves de reconhecimento de arquivos; o `--smoke` abre a janela de verdade, espera a interface ficar pronta e grava um JSON com o estado (tela ativa, instâncias, itens etc.).

### Gerar o executável

O `NovaLauncher.exe` é um onefile do PyInstaller (25,8 MB, sem assinatura digital — por isso o site avisa do SmartScreen). A partir da pasta `site-189`:

```powershell
$raiz = (Get-Location).Path
python -m PyInstaller --noconfirm --clean --onefile --windowed --name NovaLauncher `
  --icon "$raiz\launcher\nova.ico" `
  --distpath "$raiz\launcher\dist" --workpath "$raiz\launcher\build" --specpath "$raiz\launcher\build" `
  --add-data "$raiz\launcher\ui;ui" --add-data "$raiz\launcher\catalogo.json;." `
  "$raiz\launcher\nova_launcher.py"
Copy-Item launcher\dist\NovaLauncher.exe downloads\NovaLauncher.exe -Force
```

Os caminhos em `--add-data` precisam ser absolutos (com `--specpath` em `launcher\build`, caminhos relativos quebram). Depois de copiar, gere o `.sha256` e confira se o hash exibido na seção `#analise` do `index.html` é o mesmo:

```powershell
$h = (Get-FileHash downloads\NovaLauncher.exe -Algorithm SHA256).Hash.ToLower()
"$h  NovaLauncher.exe" | Set-Content downloads\NovaLauncher.exe.sha256 -Encoding ascii
$h
```

Quando o catálogo do site mudar (`js/dados.js`), regenere `launcher/catalogo.json`, os ícones das texturas e as fontes antes do build (e, se o logo mudar, o ícone):

```powershell
python launcher\tools\gerar_assets.py
python launcher\tools\gerar_icone.py
```

A captura `img/launcher.png` (1280x830) mostra a interface real do app com dados de exemplo (hardware e caminhos fictícios) para ilustrar a seção Nova Launcher no site.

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

- A maioria dos arquivos dos mods e das texturas **não é hospedada aqui**: os botões apontam para Modrinth, CurseForge, GitHub, PVPRP, PacksMC e sites oficiais dos autores. A exceção são os **56 pacotes de textura** enviados pelo mantenedor do catálogo (53 de 16x, 1 de 256x e 2 só de céu) e o `summer-16x.zip` do Summer 16x, publicados como assets da release pública [texturas-1.8.9-v1](https://github.com/mimasmimas/mimasmimas.github.io/releases/tag/texturas-1.8.9-v1) no GitHub Releases deste repositório (57 assets, ~1,11 GB), com link direto em `downloadUrl`. O `url` desses itens aponta para a página da release e os créditos aos autores originais ficam no `pack.mcmeta` e no card. O site não hospeda mods nem outras texturas.
- Da pasta de pacotes de textura enviada pelo mantenedor foram ignorados: 2 arquivos duplicados exatos (`Pristine 16x` e `Kotoamatsukami 16x` com sufixo `(1)`), 2 arquivos do Bombies idênticos aos já presentes no PVPRP (`Bombies 180k` e `Bombies 80k - short`) e o `OptiFine_1.8.9_HD_U_L5.jar` (mod, já no catálogo). Três `.zip` tiveram a pasta raiz extra removida e o lixo do macOS apagado (`June 16x`, `June 16x Dark` e `Dragonfruit 16x`) e o `smp 16x.rar` foi convertido para `.zip`; os demais entraram sem alteração. O `Summer 16x` do PacksMC é o mesmo pacote de um dos `.zip` (mesmo `pack.png` e créditos a Aryo136), então o item existente ganhou download direto em vez de virar um card duplicado.
- A lista de texturas foi baseada no ranking de texturas PvP para 1.8.9 do minecraft.pl (8 pacotes 16x no Modrinth) e nas texturas mais baixadas do PVPRP com versão 1.8 (27 pacotes: 7 de 8x, 10 de 16x e 10 de 32x; o PVPRP não tem pacotes 36x). Repetidos (FruitFul 32x, Dysfunctional's 8x) foram ignorados; o Potato Craft 8x ficou de fora porque, apesar da tag 1.8, usa a estrutura de pastas de versões 1.13+ (`textures/block`, `textures/item`, `pack_format` 64) e não funciona no 1.8.9.
- As **80 texturas do PacksMC** foram coletadas do top 100 da categoria 1.8.9 de [packsmc.com](https://packsmc.com/texture-packs/1-8-9): todos os pacotes 16x (59) e 32x (21) do ranking por downloads (o PacksMC não tem pacotes 36x — são 6.417 pacotes 16x e 610 de 32x no total). O PacksMC não tem API pública que libere o link do arquivo e o download exige conta grátis (alguns autores pedem passar pelo Discord antes): por isso 79 desses itens são manuais, com `downloadUrl: null` e `url` apontando para a página do pacote já com `?version=1.8.9` (o site converte o upload original 1.21 e monta o `.zip` na hora); o Summer 16x ganhou download direto pelo GitHub Releases do site. Os ícones `img/texturas/pmc-*.png` (256x256) foram baixados do `pack_icon` de cada pacote e convertidos para PNG. Pacotes com nome parecido com outros do catálogo (ex.: Marin Kitagawa PvP Pack, azura Revamp. e o envio separado de Swight V3 por builderbeast14) foram mantidos por serem arquivos diferentes, com aviso na descrição.
- Três texturas do PVPRP abrem a página para baixar: **Zion & 8x** (o `.zip` oficial vem com uma pasta extra dentro — extraia e coloque a pasta em `resourcepacks`), **God Pack 8 8x** (arquivo `.7z` — extraia com 7-Zip/WinRAR) e **Marin Kitagawa 32x** (a página entrega um `.txt` com links do MediaFire — use o link "Pack 1.7.10-1.8.9").
- O PVPRP não envia cabeçalho CORS: o download individual pelo navegador salva o `.zip` com o nome original do servidor (com códigos `§` de cor); o instalador `.ps1` e o analisador salvam a textura sorteada com nome limpo (sem `§`, com a resolução entre colchetes).
- Os scripts `.ps1` gerados pelo site usam `System.Net.WebClient` para baixar os arquivos (e não `Invoke-WebRequest -OutFile`): no Windows PowerShell 5.1 o `-OutFile` falha com `[` e `]` no nome do arquivo, comuns nas texturas do PVPRP e em alguns mods.
- O Windows bloqueia scripts `.ps1` baixados por padrão (política de execução `Restricted`): clicar em "Abrir" no arquivo ou usar "Executar com PowerShell" abre uma janela que fecha na hora com erro. Por isso o site orienta a abrir o Windows PowerShell e colar o comando com `-ExecutionPolicy Bypass`, que libera só aquele script: `powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\Downloads\analisar-pc-nova-1.8.9.ps1"` (e o equivalente para `instalar-mods-nova-1.8.9.ps1`). O botão "Copiar comando" copia esse comando.
- O analisador `analisar-pc-nova-1.8.9.ps1`, o instalador `instalar-mods-nova-1.8.9.ps1` e o instalador personalizado `instalar-minha-lista-nova-1.8.9.ps1` não ficam hospedados no repositório: são gerados no navegador a partir de `js/dados.js` e baixados como arquivos de texto. A análise roda offline; a rede só é usada se o visitante responder `S` para instalar os mods que faltam + 1 textura aleatória (no instalador personalizado, a rede só é usada para baixar os itens com download direto marcados em Minha lista).
- **Minha lista** e o lightbox funcionam inteiramente no navegador: a lista fica no `localStorage` (nada é enviado a servidores) e o link `?item=id` só reabre a visualização do item no site.
- O programa `downloads/NovaLauncher.exe` é o único executável hospedado no repositório (com o hash em `downloads/NovaLauncher.exe.sha256`). Ele não tem certificado de assinatura digital (que é pago), então o SmartScreen do Windows pode avisar que o programa não é reconhecido: o site orienta a clicar em "Mais informações" → "Executar assim mesmo" e mostra o SHA-256 para conferência com `Get-FileHash "$env:USERPROFILE\Downloads\NovaLauncher.exe" -Algorithm SHA256`. O código-fonte fica em `launcher/`. Baixar o launcher é opcional: o site, o instalador `.ps1` e o analisador `.ps1` continuam funcionando sozinhos.
- A página do PVPRP costuma pedir para visitar o canal do criador para apoiar o autor; o link direto do catálogo usa o `.zip` oficial hospedado no PVPRP sem esse passo.
- Mods marcados como **1.8.x** (Dynamic Lights) são builds para 1.8 usados no 1.8.9 na prática, mas não são builds 1.8.9 oficiais. O **Waila 1.6.0-B3** é um build 1.8.8/1.8.9 marcado para 1.8.8 que funciona no Forge 1.8.9 e é exigido pelo WAILA Harvestability e pelo Dynamic Surroundings.
- **StatusEffectHUD 1.27**, **DirectionHUD 1.24** e **bspkrsCore 7.01** saíram do catálogo: os dois primeiros são builds feitos só para o Minecraft 1.8 (não existe versão 1.8.9 no CurseForge) e chamam `new ScaledResolution(Minecraft, int, int)`, método que não existe no 1.8.9 — resultado: `NoSuchMethodError` e crash ao entrar em qualquer mundo (singleplayer ou servidor). O bspkrsCore só existia como dependência deles. No lugar entraram o **InventoryHUD+ 3.2.1** (Modrinth, mod oficial para Forge 1.8.9, com inventário, armadura, poções e durabilidade no HUD; teclas padrão `O` = configurações e `I` = liga/desliga) e o **EvergreenHUD 2.1.7**, que já tem o módulo de bússola/direção (`org/polyfrost/evergreenhud/hud/Direction`) embutido.
- **ArmorStatusHUD 1.29**, **Custom Crosshair Mod 1.5.1** e **BedWar Mod 0.1.7.Pre.1** foram testados com o Forge 1.8.9 e causavam crash ao abrir o jogo (o primeiro declara aceitar só o Minecraft 1.8 e o Forge 1.8.9 aborta a inicialização de todos os mods; o segundo tem um mixin incompatível com o Mixin 0.8.7 do Essential; o terceiro conflita com o Inventory Tweaks). Por isso ArmorStatusHUD e Custom Crosshair Mod saíram do catálogo, o **Bedwars Mod 0.2.5.3** virou o recomendado no lugar do BedWar Mod (que continua no catálogo como alternativa, com o aviso do conflito) e o **Waila 1.6.0-B3** substituiu o Hwyla.
- **HitDelayFix** e **Freelook** podem ser restritos em alguns servidores — o uso é por conta e risco do jogador.
- Alguns mods antigos do pacote **Mods SATT** (BetterDrop, PingTag Mod, Powns' Coords HUD, FastChat, FastRecraft, Fyu's Waypoints e OldAnimationsMod) não têm download direto verificado: o botão abre o tópico do autor, o vídeo de apresentação, a página oficial ou a página arquivada no Wayback Machine. O **Resource Pack Manager** (descontinuado pelo Aycy) baixa direto de um arquivo comunitário no GitHub com o mesmo jar 1.2 original.
- Projeto não afiliado à Mojang Studios ou Microsoft. Todos os mods e texturas pertencem aos seus respectivos autores.
