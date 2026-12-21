#!/usr/bin/env python3
"""Gera site-189/js/dados.js com o catálogo de mods 1.8.9.

Fontes:
  - Modrinth (API pública, sem chave): ícone, versão 1.8.9 Forge e URL de download.
  - CurseForge via cfwidget.com (API pública): ícone, arquivo 1.8.9 e URL direta do CDN.
  - GitHub Releases / páginas oficiais: links fixos.
  - PVPRP (páginas públicas dos packs): texturas 8x/16x/32x, .zip oficial e downloads.
  - PacksMC (páginas públicas dos packs): texturas manuais 16x/32x da categoria 1.8.9
    (top 100 por downloads; o download é pela página do PacksMC, sem link direto).
  - GitHub Releases do próprio site (tag texturas-1.8.9-v1): 56 pacotes de textura 1.8.9
    enviados pelo mantenedor do catálogo, com link direto de download; o Summer 16x do
    PacksMC também ganha download direto por esse Release (RELEASE_UPGRADE).

Uso:  python ferramentas/gerar_dados.py
"""
import html
import json
import re
import sys
import time
import urllib.parse
import urllib.request
from datetime import date
from pathlib import Path

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

RAIZ = Path(__file__).resolve().parent.parent
SAIDA = RAIZ / "js" / "dados.js"
UA = "site-mods-189/1.0 (gerador de catalogo; contato: local)"

CATEGORIAS = [
    {"id": "desempenho", "nome": "Desempenho", "descricao": "Mais FPS, menos lag e menos uso de memória.",
     "cor": "#a3e635", "icone": "bolt"},
    {"id": "pvp", "nome": "PvP & HUD", "descricao": "Animações, keystrokes, CPS, armadura, crosshair e câmera.",
     "cor": "#fb7185", "icone": "target"},
    {"id": "hypixel", "nome": "Bedwars & Skywars", "descricao": "Stats, AutoGG, HUDs e utilitários do Hypixel.",
     "cor": "#38bdf8", "icone": "swords"},
    {"id": "survival", "nome": "Survival & QoL", "descricao": "Mapas, receitas, inventário, mineração e construção.",
     "cor": "#34d399", "icone": "pickaxe"},
    {"id": "visual", "nome": "Visual & Áudio", "descricao": "Gráficos, som, motion blur e HUDs personalizados.",
     "cor": "#a78bfa", "icone": "sparkles"},
    {"id": "texturas", "nome": "Texturas PvP", "descricao": "Pacotes de textura 8x, 16x, 32x, 256x e de céu para PvP, Bedwars e Skywars.",
     "cor": "#fb923c", "icone": "palette"},
]

# ---------------------------------------------------------------------------
# CATÁLOGO
# fonte: "mr" (Modrinth) | "cf" (CurseForge, download direto) | "cf-pagina" (página de arquivos)
#        "github" (release direto) | "oficial" | "busca"
# papel: "principal" | "alternativa" | "dependencia" | "opcional"
# ---------------------------------------------------------------------------
MODS = [
    # ============================ DESEMPENHO ============================
    dict(id="optifine", nome="OptiFine", cat="desempenho", fonte="oficial", papel="principal",
         url="https://optifine.net/downloads", versao="HD U M5 (1.8.9)", compat="1.8.9",
         desc="O mod mais importante do pacote: aumenta muito o FPS, adiciona zoom (tecla R), shaders, luz dinâmica e ajustes gráficos finos.",
         tags=["FPS", "Zoom", "Shaders"], nota="Baixe o arquivo OptiFine_1.8.9_HD_U_M5.jar na página oficial."),
    dict(id="patcher", nome="PolyPatcher", cat="desempenho", fonte="mr", slug="patcher", papel="principal",
         desc="Correções de bugs do Minecraft vanilla, melhorias de QoL e ganho de desempenho — sucessor do Patcher do Sk1er para 1.8.9.",
         tags=["FPS", "Correções"]),
    dict(id="foamfix", nome="FoamFix", cat="desempenho", fonte="mr", slug="foamfix", papel="principal",
         desc="Reduz o uso de memória RAM e acelera o carregamento com otimizações diretas no código do jogo.",
         tags=["Memória"]),
    dict(id="betterfps", nome="BetterFps", cat="desempenho", fonte="cf", slug="betterfps", papel="principal",
         desc="Otimiza algoritmos internos do jogo (números aleatórios, renderização e mais) para ganhar FPS.",
         tags=["FPS"]),
    dict(id="fps-reducer", nome="FPS Reducer", cat="desempenho", fonte="cf", slug="fps-reducer", papel="principal",
         desc="Reduz automaticamente o FPS quando você está AFK ou com a janela minimizada, economizando CPU e bateria.",
         tags=["AFK", "FPS"]),
    dict(id="fastcraft", nome="FastCraft", cat="desempenho", fonte="cf-pagina", papel="principal",
         url="https://www.curseforge.com/minecraft/mc-mods/fastcraft/files?version=1.8.9", compat="1.8.9",
         desc="Otimiza o carregamento e a renderização de chunks, ajudando em mundos grandes e com muitos blocos.",
         tags=["Chunks"], nota="Baixe o arquivo para 1.8.9 na página de arquivos."),
    dict(id="memoryfix", nome="MemoryFix", cat="desempenho", fonte="github", papel="principal",
         url="https://github.com/prplz/MemoryFix", versao="1.8.9", compat="1.8.9",
         desc="Corrige vazamentos de memória conhecidos do 1.8.9 — muito usado no Hypixel para evitar travadas após várias partidas.",
         tags=["Memória", "Hypixel"], nota="O repositório não publica release na aba Releases; o download costuma ficar no README."),
    dict(id="mousedelayfix", nome="MouseDelayFix", cat="desempenho", fonte="github", papel="principal",
         repo="https://github.com/prplz/MouseDelayFix", versao="1.0.1", compat="1.8.9",
         downloadUrl="https://github.com/prplz/MouseDelayFix/releases/download/1.0.1/MouseDelayFix-1.0.1.jar",
         arquivo="MouseDelayFix-1.0.1.jar",
         desc="Remove o atraso de input introduzido no Minecraft 1.8, deixando a mira mais responsiva.",
         tags=["Input", "PvP"]),
    dict(id="hitdelayfix", nome="HitDelayFix", cat="desempenho", fonte="busca", papel="principal", busca="HitDelayFix",
         desc="Remove o delay de 0,5 s entre acertos do 1.8. Muito usado no PvP, mas é 'use por sua conta e risco'.",
         tags=["PvP", "Cautela"], nota="Alguns servidores não permitem. Verifique as regras antes de usar."),
    dict(id="texfix", nome="TexFix V", cat="desempenho", fonte="cf", slug="texfix", papel="principal",
         desc="Libera da RAM os sprites de textura não animados depois que já foram enviados para a GPU, reduzindo o consumo de memória — útil com muitos mods e pacotes de textura.",
         tags=["Memória", "Texturas"], nota="Cliente apenas; compatível com FoamFix e com a grande maioria dos mods."),
    dict(id="tcpnodelaymod", nome="TcpNoDelayMod", cat="desempenho", fonte="github", papel="principal",
         repo="https://github.com/prplz/TcpNoDelayMod", versao="2.0", compat="1.8.9",
         downloadUrl="https://github.com/prplz/TcpNoDelayMod/releases/download/2.0/TcpNoDelayMod-2.0.jar",
         arquivo="TcpNoDelayMod-2.0.jar",
         desc="Ativa o TCP_NODELAY no socket do Minecraft para desligar o algoritmo de Nagle, reduzindo pequenos atrasos no envio de pacotes — ajuda na responsividade em servidores.",
         tags=["Rede", "Latência", "Ping"], nota="Do mesmo autor do MemoryFix e MouseDelayFix (prplz); atua só na rede, sem modificar o jogo."),

    # ============================ PvP & HUD ============================
    dict(id="animations", nome="OverflowAnimations", cat="pvp", fonte="mr", slug="animations", papel="principal",
         desc="Traz as animações clássicas do 1.7 (swing, comer, bloco, espada) e outras opções para o 1.8.9. Fork do Animatium feito pela Polyfrost.",
         tags=["Animações", "1.7"]),
    dict(id="old-animations-mod", nome="Old Animations Mod", cat="pvp", fonte="cf", slug="old-animations-mod", papel="alternativa",
         desc="As famosas animações do 1.7 do OrangeMarshall: hits, blocos, comer, arco e muito mais.",
         tags=["Animações", "1.7"]),
    dict(id="better-sprinting", nome="Better Sprinting", cat="pvp", fonte="mr", slug="better-sprinting", papel="principal",
         desc="Controle completo de sprint e sneak: toggle sprint, toggle sneak, sprint dentro de inventários e opções de voo.",
         tags=["Sprint", "Toggle"]),
    dict(id="evergreenhud", nome="EvergreenHUD", cat="pvp", fonte="mr", slug="evergreenhud", papel="principal",
         desc="HUD personalizável com FPS, CPS, keystrokes, armadura, poções, coordenadas, bússola/direção, ping e muito mais — tudo em um mod só.",
         tags=["HUD", "FPS", "CPS", "Bússola"]),
    dict(id="inventoryhudplus", nome="InventoryHUD+", cat="pvp", fonte="mr", slug="inventoryhudplus", papel="principal",
         desc="Mostra na tela o inventário completo, a armadura/equipamento e os efeitos de poção ativos com o tempo restante — substituto do StatusEffectHUD e do ArmorStatusHUD.",
         tags=["Poções", "Armadura", "Inventário", "HUD"],
         nota="Do DmitryLovin (downloads oficiais pelo Modrinth). Por padrão, O abre os ajustes e I liga/desliga o HUD."),
    dict(id="lunar-keystrokes", nome="Lunar Keystrokes", cat="pvp", fonte="mr", slug="lunar-keystrokes", papel="principal",
         desc="Mostra as teclas WASD, cliques e espaço na tela com visual estilo Lunar Client; tamanho, cor e posição configuráveis.",
         tags=["Keystrokes", "HUD"]),
    dict(id="keystrokes", nome="Canelex Keystrokes Revamp", cat="pvp", fonte="mr", slug="keystrokes", papel="alternativa",
         desc="Releitura do clássico mod de keystrokes do Canelex: leve, limpo e configurável.",
         tags=["Keystrokes", "HUD"]),
    dict(id="cpsdisplay", nome="CPSDisplay", cat="pvp", fonte="mr", slug="cpsdisplay", papel="principal",
         desc="Exibe os cliques por segundo (CPS) esquerdo e direito, com opções de estilo, cor e posição.",
         tags=["CPS", "HUD"]),
    dict(id="freelook", nome="Freelook (Perspective Mod)", cat="pvp", fonte="mr", slug="freelook-oneconfig", papel="principal",
         desc="Olhe ao redor sem girar o personagem usando uma tecla de freelook, com configuração simples.",
         tags=["Câmera", "PvP"], nota="Alguns servidores restringem freelook; confira as regras."),
    dict(id="perspective-mod-redux", nome="Perspective Mod Redux", cat="pvp", fonte="mr", slug="perspective-mod-redux", papel="alternativa",
         desc="Versão alternativa do Perspective Mod com visão em 360° e ajustes extras.",
         tags=["Câmera", "PvP"], nota="Alguns servidores restringem freelook; confira as regras."),
    dict(id="torohealth", nome="ToroHealth Damage Indicators", cat="pvp", fonte="cf", slug="torohealth-damage-indicators", papel="principal",
         desc="Mostra a vida da criatura ou jogador que você está olhando, com barra e número.",
         tags=["Vida", "HUD"]),
    dict(id="custom-crosshair", nome="Custom Crosshair", cat="pvp", fonte="mr", slug="custom-crosshair", papel="principal",
         desc="Personalize o crosshair: cor, tamanho, estilo, contorno e até mira dinâmica.",
         tags=["Crosshair"]),
    dict(id="polycrosshair", nome="PolyCrosshair", cat="pvp", fonte="mr", slug="crosshair", papel="alternativa",
         desc="Crosshair extremamente configurável da Polyfrost, com dezenas de estilos e efeitos.",
         tags=["Crosshair"]),
    dict(id="betterhurtcam", nome="BetterHurtCam", cat="pvp", fonte="mr", slug="legacy-betterhurtcam", papel="principal",
         desc="Permite ajustar com um controle deslizante o balanço da câmera ao levar dano (hurtCameraEffect), deixando a mira mais estável em PvP.",
         tags=["Câmera", "PvP"], nota="No Modrinth o pacote vem com o Essential Mod embutido."),
    dict(id="damagetint", nome="DamageTint (HitColor)", cat="pvp", fonte="mr", slug="damagetint", papel="principal",
         desc="Muda a cor do flash vermelho que mobs e jogadores recebem ao levar dano: cor e opacidade configuráveis, fade suave e cores próprias para críticos e acertos em quem está bloqueando com espada.",
         tags=["Visual", "PvP", "Entidades"], nota="Do time Polyfrost (OneConfig embutido no jar)."),
    dict(id="polysprint", nome="PolySprint (Toggle Sprint/Sneak)", cat="pvp", fonte="mr", slug="polysprint", papel="alternativa",
         desc="Toggle sprint e sneak da Polyfrost: ative e desative com uma tecla, mantenha o estado após reiniciar, use teclas separadas das normais e acompanhe o estado no HUD.",
         tags=["Sprint", "Toggle", "HUD"], nota="Alternativa ao Better Sprinting — os dois fazem toggle sprint/sneak; escolha apenas um."),
    dict(id="vanillahud", nome="VanillaHUD", cat="pvp", fonte="mr", slug="vanillahud", papel="principal",
         desc="Transforma os elementos do HUD vanilla (hotbar, barra de ação, título, scoreboard/sidebar, tablist e bossbar) em componentes que você pode mover, escalar e esconder com um editor visual.",
         tags=["HUD", "Scoreboard", "Hotbar"], nota="Do time Polyfrost (OneConfig embutido no jar)."),
    dict(id="sidebar-mod", nome="Sidebar Mod Reloaded", cat="pvp", fonte="github", papel="principal",
         repo="https://github.com/Alexdoru/SidebarMod", versao="2.1", compat="1.8.9",
         downloadUrl="https://github.com/Alexdoru/SidebarMod/releases/download/1.1/1.8.9.Sidebar.Mod.Reloaded.v1.1.jar",
         arquivo="1.8.9.Sidebar.Mod.Reloaded.v1.1.jar",
         desc="Personaliza a sidebar (placar lateral): escala, sombra, números vermelhos, cor de fundo com chroma e reset rápido — continuação do Sidebar Mod Revamp.",
         tags=["Sidebar", "Scoreboard", "HUD"], nota="O RAR traz o Sidebar Mod Revamp 2.0 (canelex, powns); o download direto é o Sidebar Mod Reloaded 2.1 (release 1.1) do Alexdoru, continuação com os mesmos autores e funções."),
    dict(id="pingtag", nome="PingTag Mod", cat="pvp", fonte="oficial", papel="principal",
         url="https://hypixel.net/threads/pingtag-mod-by-powns-mod-showcase.1329387/", fonteNome="Hypixel Forums (powns)",
         versao="4.0", compat="1.8.9", autor="powns",
         desc="Mostra o ping de cada jogador acima da cabeça em tempo real, com cores, tamanho, prefixo/sufixo e tag pessoal configuráveis.",
         tags=["Ping", "HUD", "PvP"], nota="O download original (powns.dev) está fora do ar; o link é o tópico oficial do autor no fórum do Hypixel, com o vídeo de apresentação."),
    dict(id="powns-coords-hud", nome="Powns' Coords HUD", cat="pvp", fonte="oficial", papel="principal",
         url="https://www.youtube.com/watch?v=xOI7N8JuTzQ", fonteNome="YouTube (vídeo de lançamento)",
         versao="1.0", compat="1.8.9", autor="powns",
         desc="HUD de coordenadas totalmente configurável: coordenadas com casas decimais e prefixo, direção, bioma, rosto da skin e exibição no chat, com escala e sombra ajustáveis.",
         tags=["HUD", "Coordenadas", "Bússola", "Bioma"], nota="O download original (download.powns.dev/coordsmod189) está fora do ar; o link é o vídeo de lançamento do Refraction mostrando o mod em ação."),
    dict(id="oldanimationsmod", nome="OldAnimationsMod", cat="pvp", fonte="oficial", papel="alternativa",
         url="https://oldanimationsmod.net/index.php?page=downloads", versao="2.7.1 (Forge 1.8.9)", compat="1.8.9", autor="Spiderfrog",
         desc="Animações do 1.7 (hits, blocos, comer, arco e espada) com cosméticos e gadgets extras, na versão Forge 1.8.9 'Animations & Cosmetics' 2.7.1.",
         tags=["Animações", "1.7", "Cosmético"], nota="Projeto diferente do Old Animations Mod (OrangeMarshall) e do OverflowAnimations — escolha um de animações. Na página oficial, baixe o arquivo 'OldAnimationsMod-Animations & Cosmetics v2.7.1 MC: Forge1.8.9'."),

    # ======================= BEDWARS & SKYWARS =======================
    dict(id="autogg-reimagined", nome="AutoGG Reimagined", cat="hypixel", fonte="mr", slug="autogg-reimagined", papel="principal",
         desc="Diz 'gg' automaticamente no fim das partidas do Hypixel; frase, delay e condições totalmente configuráveis.",
         tags=["AutoGG", "Hypixel", "Skywars", "Bedwars"]),
    dict(id="autoggplus", nome="AutoGG+", cat="hypixel", fonte="mr", slug="autoggplus", papel="alternativa",
         desc="Outra opção de AutoGG para Hypixel, com frases e gatilhos personalizáveis.",
         tags=["AutoGG", "Hypixel"]),
    dict(id="autotip", nome="AutoTip", cat="hypixel", fonte="mr", slug="autotip", papel="principal",
         desc="Dá /tip em todos os jogadores online automaticamente para ganhar coins e XP extras no Hypixel.",
         tags=["AutoTip", "Hypixel"]),
    dict(id="hyinfo", nome="HyInfo", cat="hypixel", fonte="mr", slug="hyinfo", papel="principal",
         desc="Mostra nível do Hypixel, estrelas de Bedwars e Skywars e divisão de Duels na tablist e acima dos nomes.",
         tags=["Stats", "Levelhead", "Bedwars", "Skywars"]),
    dict(id="bedwars-level-head", nome="BedWars Level Head", cat="hypixel", fonte="mr", slug="bedwars-level-head", papel="alternativa",
         desc="Fork enxuto do Levelhead focado em mostrar a estrela de Bedwars acima da cabeça dos jogadores.",
         tags=["Bedwars", "Stats"]),
    dict(id="nickhider", nome="NickHider", cat="hypixel", fonte="busca", papel="principal", busca="NickHider",
         desc="Troca os nomes dos jogadores por 'You' (e o seu por outro nome) para gravar vídeos sem expor ninguém.",
         tags=["Gravação", "Privacidade"]),
    dict(id="quickplay", nome="QuickPlay", cat="hypixel", fonte="github", papel="principal",
         repo="https://github.com/QuickPlayMod/QuickPlay", versao="2.0.8", compat="1.8.9",
         downloadUrl="https://github.com/QuickPlayMod/quickplay/releases/download/2.0.8/Quickplay-1.8.9-2.0.8.jar",
         arquivo="Quickplay-1.8.9-2.0.8.jar",
         desc="Entra em Bedwars, Skywars, Duels e outros jogos do Hypixel com um clique, sem decorar comandos /play.",
         tags=["Hypixel", "Atalhos", "Bedwars", "Skywars"]),
    dict(id="hytils", nome="Hytils Reborn", cat="hypixel", fonte="mr", slug="hytils", papel="principal",
         desc="Mod de QoL para Hypixel: esconde spam do chat, melhora a tablist, mensagens de guilda, alertas e dezenas de ajustes.",
         tags=["Hypixel", "QoL"]),
    dict(id="chattriggers", nome="ChatTriggers", cat="hypixel", fonte="mr", slug="chattriggers", papel="principal",
         desc="Plataforma de scripts em JavaScript para Forge 1.8.9: rode módulos prontos (stats, timers, menus) ou crie os seus.",
         tags=["Scripts", "Hypixel"], nota="Instale apenas módulos legítimos; alguns módulos da comunidade podem ser cheat."),
    dict(id="bedwar-mod", nome="BedWar Mod", cat="hypixel", fonte="mr", slug="bedwar-mod", papel="alternativa",
         desc="Mod completo para Bedwars no Hypixel: estatísticas suas e dos outros, HUDs de recursos, timers e overlays de jogo.",
         tags=["Bedwars", "Stats", "HUD"],
         nota="Conflita com o Inventory Tweaks: ao iniciar, o BedWar Mod abre a interface de configuração antes do Inventory Tweaks ficar pronto e o jogo crasha (NullPointerException). Use o Bedwars Mod."),
    dict(id="bedwars-mod", nome="Bedwars Mod", cat="hypixel", fonte="mr", slug="bedwars-mod", papel="principal",
         desc="Mod de QoL para Bedwars no Hypixel com melhorias de HUD, mensagens e utilitários.",
         tags=["Bedwars", "QoL"]),
    dict(id="compact-bedwars-hud", nome="Compact BedWars HUD", cat="hypixel", fonte="mr", slug="compact-bedwars-hud", papel="principal",
         desc="HUD compacto de Bedwars com timers de TNT, contagem de recursos e lã, efeitos de kill, mensagens e editor arrastável.",
         tags=["Bedwars", "HUD"]),
    dict(id="bwchatstats", nome="Bedwars Chat Stats", cat="hypixel", fonte="mr", slug="bwchatstats", papel="principal",
         desc="Envia para o chat do seu party as estatísticas dos inimigos (estrelas, FKDR e WLR combinados) no Bedwars.",
         tags=["Bedwars", "Stats"]),
    dict(id="statsify", nome="Mellow (Statsify)", cat="hypixel", fonte="mr", slug="statsify", papel="principal",
         desc="Utilitário de Bedwars: veja estatísticas e tags do Hypixel direto na tablist, sem precisar de API key.",
         tags=["Bedwars", "Stats"]),
    dict(id="bwhelper", nome="BWHelper", cat="hypixel", fonte="mr", slug="bwhelper", papel="alternativa",
         desc="Mostra estatísticas de Bedwars quando seu nick é mencionado nos lobbies e permite consultar jogadores por comando.",
         tags=["Bedwars", "Stats"]),
    dict(id="blockoverlay", nome="BlockOverlay", cat="hypixel", fonte="busca", papel="principal", busca="BlockOverlay",
         desc="Destaca o bloco que você está mirando com um contorno colorido, no estilo dos clientes de PvP.",
         tags=["Visual", "PvP"]),

    # ========================= SURVIVAL & QoL =========================
    dict(id="xaeros-minimap", nome="Xaero's Minimap", cat="survival", fonte="mr", slug="xaeros-minimap", papel="principal",
         desc="Minimapa no canto da tela com terreno, jogadores, mobs e waypoints; um dos mais populares do Minecraft.",
         tags=["Mapa", "Waypoints"]),
    dict(id="xaeros-world-map", nome="Xaero's World Map", cat="survival", fonte="mr", slug="xaeros-world-map", papel="principal",
         desc="Mapa de mundo em tela cheia mostrando tudo que você já explorou; combina perfeitamente com o minimapa do Xaero.",
         tags=["Mapa"]),
    dict(id="journeymap", nome="JourneyMap", cat="survival", fonte="cf", slug="journeymap", papel="alternativa",
         desc="Minimapa e mapa em tela cheia com waypoints, ponto de morte, mapa do servidor e integração com o mundo.",
         tags=["Mapa", "Waypoints"]),
    dict(id="voxelmap", nome="VoxelMap-Updated", cat="survival", fonte="mr", slug="voxelmap-updated", papel="alternativa",
         desc="Minimapa e mapa de mundo com waypoints e visual limpo, em versão atualizada para 1.8.9.",
         tags=["Mapa"]),
    dict(id="jei", nome="JEI (Just Enough Items)", cat="survival", fonte="mr", slug="jei", papel="principal",
         desc="Veja receitas de craft e usos de qualquer item direto no inventário; essencial para survival modado.",
         tags=["Receitas"]),
    dict(id="notenoughitems", nome="NotEnoughItems (NEI)", cat="survival", fonte="cf-pagina", papel="alternativa",
         url="https://www.curseforge.com/minecraft/mc-mods/notenoughitems/files?version=1.8.9", compat="1.8.9",
         desc="Alternativa clássica ao JEI: receitas, usos, histórico de craft e utilitários de inventário.",
         tags=["Receitas"], nota="Baixe o arquivo para 1.8.9 na página de arquivos."),
    dict(id="waila", nome="Waila", cat="survival", fonte="cf", slug="waila", papel="dependencia",
         versao="1.6.0-B3",
         desc="Mostra o que você está olhando: nome do bloco, mod de origem, ferramenta necessária e informações do bloco.",
         tags=["Info", "Dependência"],
         nota="Necessário para o WAILA Harvestability e o Dynamic Surroundings. O build 1.6.0-B3 é marcado para 1.8.8/1.8.9 no CurseForge e funciona no Forge 1.8.9."),
    dict(id="waila-harvestability", nome="WAILA Harvestability", cat="survival", fonte="cf", slug="waila-harvestability", papel="principal",
         desc="Complemento do Waila que mostra se a ferramenta atual consegue colher o bloco e qual o nível de mineração.",
         tags=["Info", "Ferramentas"], deps=["waila"]),
    dict(id="inventory-tweaks", nome="Inventory Tweaks", cat="survival", fonte="cf", slug="inventory-tweaks", papel="principal",
         desc="Organiza e ordena inventários e baús com um clique, substitui ferramentas quebradas e facilita o gerenciamento.",
         tags=["Inventário"]),
    dict(id="mouse-tweaks", nome="Mouse Tweaks", cat="survival", fonte="cf", slug="mouse-tweaks", papel="principal",
         desc="Melhora o arrasto de itens no inventário: move pilhas inteiras, distribui e coleta itens com o mouse.",
         tags=["Inventário"]),
    dict(id="veinminer", nome="VeinMiner", cat="survival", fonte="cf", slug="veinminer", papel="principal",
         desc="Minera a veia inteira de minério (ou corta a árvore inteira) segurando a tecla de ativação.",
         tags=["Mineração", "Survival"]),
    dict(id="fast-leaf-decay", nome="Fast Leaf Decay", cat="survival", fonte="cf", slug="fast-leaf-decay", papel="principal",
         desc="As folhas caem rapidinho depois de cortar a árvore, sem esperar minutos.",
         tags=["Survival"]),
    dict(id="dynamic-lights", nome="Dynamic Lights", cat="survival", fonte="cf", slug="dynamic-lights", papel="opcional",
         desc="Tochas e itens luminosos na mão iluminam o ambiente em tempo real (o OptiFine já tem algo parecido).",
         tags=["Iluminação"]),
    dict(id="iron-chests", nome="Iron Chests", cat="survival", fonte="cf", slug="iron-chests", papel="principal",
         desc="Adiciona baús de ferro, ouro, diamante, obsidiana e outros, com muito mais espaço que o baú comum.",
         tags=["Armazenamento"]),
    dict(id="schematica", nome="Schematica", cat="survival", fonte="cf", slug="schematica", papel="principal",
         desc="Mostra uma 'planta' (schematic) no mundo para você construir com precisão; ótimo para builds grandes.",
         tags=["Build", "Blueprints"], deps=["lunatriuscore"]),
    dict(id="lunatriuscore", nome="LunatriusCore", cat="survival", fonte="cf", slug="lunatriuscore", papel="dependencia",
         desc="Biblioteca necessária para o funcionamento do Schematica.",
         tags=["Dependência"]),
    dict(id="schematica-reloaded", nome="Schematica Reloaded", cat="survival", fonte="mr", slug="schematica", papel="alternativa",
         desc="Fork do Schematica com recursos modernos, atualizado para 1.8.9.",
         tags=["Build", "Blueprints"]),
    dict(id="replaymod", nome="ReplayMod", cat="survival", fonte="mr", slug="replaymod", papel="principal",
         desc="Grava suas partidas e permite assistir de qualquer ângulo, com câmera livre — perfeito para clipes e edição.",
         tags=["Gravação", "Clipes"]),
    dict(id="itemphysic-lite", nome="ItemPhysic Lite", cat="survival", fonte="cf", slug="itemphysic-lite", papel="principal",
         desc="Itens dropados e na mão ganham física e animações mais bonitas, sem exageros.",
         tags=["Imersão"]),
    dict(id="dropstackkeybind", nome="DropstackKeybind", cat="survival", fonte="cf", slug="dropstackkeybind", papel="principal",
         desc="Adiciona uma tecla configurável (em Controles) para largar a pilha inteira do item selecionado de uma vez, sem abrir o inventário — útil em servidores como o Hypixel.",
         tags=["Inventário", "Atalhos", "Hypixel"], nota="Mod pequeno e em beta no CurseForge; não é aprovado oficialmente pelo Hypixel (use por conta e risco)."),
    dict(id="betterdrop", nome="BetterDrop", cat="survival", fonte="oficial", papel="principal",
         url="https://hypixel.net/threads/forge-mod-better-drop-mod-never-drop-items-on-accident-again.2168782/", fonteNome="Hypixel Forums (powns)",
         compat="1.8.9", autor="powns",
         desc="Trava itens para você não largá-los sem querer: os comandos /lockitem, /locktype (inventário, hotkey ou ambos) e /toggledropinfo controlam o que pode ser dropado da hotbar ou do inventário.",
         tags=["Inventário", "QoL", "Hotbar"], nota="O download original (download.powns.dev) está fora do ar; o link é o tópico oficial do autor no fórum do Hypixel, com a descrição e os comandos."),
    dict(id="fastrecraft", nome="FastRecraft", cat="survival", fonte="oficial", papel="principal",
         url="https://www.youtube.com/watch?v=DRajkadcHyU", fonteNome="YouTube (vídeo de apresentação)",
         versao="1.0", compat="1.8.9", autor="Stenox",
         desc="Adiciona receitas sem forma para craftar ensopado de cogumelo (mushroom stew) na bancada: tigela + cacto, tigela + cacau, tigela + sementes de abóbora ou tigela + flor vermelha + flor amarela.",
         tags=["Receitas", "Survival", "Sopa"], nota="Sem página oficial ativa: o link é um vídeo antigo que apresenta o mod (o download original circula por links MediaFire na descrição)."),
    dict(id="fyus-waypoints", nome="Fyu's Waypoints", cat="survival", fonte="oficial", papel="principal",
         url="https://web.archive.org/web/20201006031124/https://github.com/GitFyu/WaypointsMod", fonteNome="GitHub (arquivado)",
         compat="1.8.9", autor="Fyu / 2Pi",
         desc="Permite criar waypoints direto no jogo (apenas em multiplayer), com menu próprio, escolha de cor e marcador no mundo — ficou famoso pelos waypoints de Fairy Souls no SkyBlock.",
         tags=["Waypoints", "Mapa", "Skyblock"], nota="O repositório oficial (GitFyu/WaypointsMod) saiu do ar; o link abre a página arquivada no Wayback Machine. Não há página oficial de download ativa."),

    # ========================= VISUAL & ÁUDIO =========================
    dict(id="polyblur", nome="PolyBlur (Motion Blur)", cat="visual", fonte="mr", slug="polyblur", papel="principal",
         desc="Aplica motion blur suave na câmera, com várias opções de intensidade e qualidade.",
         tags=["Câmera", "Efeitos"]),
    dict(id="fullbrightplus", nome="Fullbright Plus", cat="visual", fonte="mr", slug="fullbrightplus", papel="principal",
         desc="Deixa o jogo totalmente iluminado (sem escuro em cavernas) e ainda ajuda no desempenho.",
         tags=["Visibilidade", "FPS"]),
    dict(id="minecraftcapes", nome="MinecraftCapes", cat="visual", fonte="mr", slug="minecraftcapes", papel="principal",
         desc="Permite usar capas personalizadas visíveis para qualquer pessoa que também use o mod.",
         tags=["Cosmético"]),
    dict(id="chunk-animator", nome="Chunk Animator", cat="visual", fonte="cf", slug="chunk-animator", papel="principal",
         desc="Anima os chunks surgindo suavemente ao carregar, em vez de aparecerem do nada.",
         tags=["Imersão", "Chunks"]),
    dict(id="better-foliage", nome="Better Foliage", cat="visual", fonte="cf", slug="better-foliage", papel="principal",
         desc="Folhas, grama e árvores mais detalhadas e volumosas, com opções para preservar o FPS.",
         tags=["Gráficos"]),
    dict(id="sound-filters", nome="Sound Filters", cat="visual", fonte="cf", slug="sound-filters", papel="principal",
         desc="Aplica reverberação e abafamento de som conforme o ambiente (cavernas, água, salas fechadas).",
         tags=["Áudio"]),
    dict(id="dynamic-surroundings", nome="Dynamic Surroundings", cat="visual", fonte="cf", slug="dynamic-surroundings", papel="principal",
         desc="Sons e efeitos ambientais: pássaros, vento, passos por material, respiração e muito mais.",
         tags=["Áudio", "Imersão"], deps=["waila"]),
    dict(id="ingame-info-xml", nome="InGame Info XML", cat="visual", fonte="cf", slug="ingame-info-xml", papel="principal",
         desc="Crie HUDs totalmente personalizados com arquivos XML: FPS, coordenadas, ping, durabilidade, relógio e qualquer dado do jogo.",
         tags=["HUD", "Customização"]),
    dict(id="5zig", nome="5zig Reborn", cat="visual", fonte="oficial", papel="principal",
         url="https://5zigreborn.eu/", versao="1.8.9–1.15.2", compat="1.8.9",
         desc="HUD clássico e completo com dezenas de módulos: FPS, CPS, coordenadas, armadura, poções, servidor, capas e mais.",
         tags=["HUD", "All-in-one"], nota="Escolha o download para Minecraft 1.8.9 no site oficial."),
    dict(id="polytime", nome="PolyTime (Time Changer)", cat="visual", fonte="mr", slug="polytime", papel="principal",
         desc="Muda a hora do dia só no seu cliente, sem alterar o tempo no servidor: slider para qualquer horário, teclas [ e ] para avançar ou voltar e opção de usar o horário real da sua região.",
         tags=["Mundo", "Horário", "Visual"], nota="Do time Polyfrost (OneConfig embutido no jar)."),
    dict(id="timechanger", nome="TimeChanger", cat="visual", fonte="github", papel="alternativa",
         repo="https://github.com/Alexdoru/Revamped-TimeChanger", versao="3.0", compat="1.8.9",
         downloadUrl="https://github.com/Alexdoru/Revamped-TimeChanger/releases/download/3.0/TimeChanger-3.0.jar",
         arquivo="TimeChanger-3.0.jar",
         desc="Muda a hora do mundo só no seu cliente com comandos para dia, anoitecer, noite, hora acelerada e voltar ao tempo vanilla — o clássico TimeChanger do Fyu/2Pi com versão revamped do Alexdoru.",
         tags=["Mundo", "Horário", "Visual"], nota="Alternativa ao PolyTime — escolha um dos dois. O RAR traz o TimeChanger 1.0; o link direto baixa o Revamped TimeChanger 3.0."),
    dict(id="fastchat", nome="FastChat", cat="visual", fonte="oficial", papel="principal",
         url="https://web.archive.org/web/20230722035822/https://2pi.pw/mods/fastchat", fonteNome="Página oficial (arquivada)",
         versao="1.0", compat="1.8.9", autor="Fyu / 2Pi",
         desc="Deixa o fundo do chat transparente em vez da caixa cinza, deixando a tela mais limpa e ajudando no FPS — o 'clear chat' standalone para 1.7.10–1.8.9.",
         tags=["Chat", "Interface", "FPS"], nota="O site oficial (2pi.pw) está fora do ar; o link abre a página oficial arquivada no Wayback Machine, de onde dá para baixar o FastChat 1.0."),
    dict(id="resource-pack-manager", nome="Resource Pack Manager", cat="visual", fonte="github", papel="principal",
         repo="https://github.com/gatooooooo/aycy-mod-archive", url="https://github.com/gatooooooo/aycy-mod-archive/tree/main/ResourcePackManager",
         versao="1.2", compat="1.8.9", autor="Aycy",
         downloadUrl="https://raw.githubusercontent.com/gatooooooo/aycy-mod-archive/main/ResourcePackManager/Resource_Pack_Manager_1.2.jar",
         arquivo="Resource_Pack_Manager_1.2.jar",
         desc="Gerenciador de pacotes de textura dentro do jogo: navegue por pastas e subpastas, veja ícones e descrições dos pacotes, pesquise, ordene e ative ou desative packs sem sair do Minecraft.",
         tags=["Resource Packs", "Interface"], nota="Mod descontinuado pelo Aycy; o download direto vem de um arquivo comunitário no GitHub (gatooooooo/aycy-mod-archive) com o mesmo jar 1.2 do pacote original."),
]


# ---------------------------------------------------------------------------
# TEXTURAS 16x (resource packs) — lista baseada no ranking de texturas PvP
# 1.8.9 do minecraft.pl (https://minecraft.pl/pt-br/texturas-pvp/1-8-9).
# Todos os pacotes são 16x e têm arquivo para 1.8.9 no Modrinth.
# fonte: "rp" (Modrinth resource pack; loaders=["minecraft"])
# ---------------------------------------------------------------------------
TEXTURAS = [
    dict(id="dysfunctionals-pvp", nome="Dysfunctional's PvP Resource Pack", cat="texturas", fonte="rp",
         slug="dysfunctionals-pvp-resource-pack", autor="Dysfunctional Entertainment (Hexangle)",
         arquivo="Dysfunctional's PvP Resource Pack.zip",
         desc="Texturas do Minecraft 1.14+ portadas para o 1.8.9: espadas curtas, cores mais saturadas nos blocos e ajustes do Vanilla Tweaks.",
         tags=["16x", "PvP", "Estilo 1.14+"]),
    dict(id="xe-16x", nome="Xe 16x", cat="texturas", fonte="rp", slug="xenon.",
         autor="bhop4real", arquivo="Xe 16x.zip",
         desc="Pacote para Practice (Nodebuff, Boxing, Sumo), Skywars e Bedwars, com duas variantes (Xe e Xe Lite), sons, fonte e GUI novos.",
         tags=["16x", "Practice", "Bedwars", "Skywars"],
         nota="O desfoque de movimento só funciona na variante completa e com OptiFine. No Modrinth há versões das duas variantes."),
    dict(id="pxrple-16x", nome="Pxrple 16x", cat="texturas", fonte="rp", slug="pxrple-16x",
         autor="Flame packs (ItsFlare)", arquivo="Pxrple 16x.zip",
         desc="Feito para Bedwars e lutas com fireball: espadas que ocupam menos a tela, céu e hotbar personalizados, poções, maçãs douradas e totens menores.",
         tags=["16x", "Bedwars", "PvP"]),
    dict(id="whitenight-pvp", nome="WhiteNight PvP", cat="texturas", fonte="rp", slug="whitenight-pvp",
         autor="Pitchi", arquivo="WhiteNight PvP.zip",
         desc="Visual branco e limpo: lã e blocos naturais novos, inventário e hotbar personalizados, sons ao colocar blocos, fogo baixo e itens na mão reduzidos.",
         tags=["16x", "PvP", "Bedwars"]),
    dict(id="eclipse-pvp", nome="Eclipse PvP", cat="texturas", fonte="rp", slug="eclipse-pvp",
         autor="FIRESTAR09_10", arquivo="Eclipse PvP.zip",
         desc="Tema escuro com diamantes cinza e lã suavizada; ferramentas, armaduras, TNT, vara de pesca, tesoura e fireballs novas, além de GUI, HUD e partículas escuras.",
         tags=["16x", "PvP", "Tema escuro"]),
    dict(id="ad-astra-16x", nome="Ad Astra 16x", cat="texturas", fonte="rp", slug="ad_astra",
         autor="Nayxo", arquivo="Ad Astra 16x.zip",
         desc="Tema espacial azul com itens pretos e contornos coloridos nos recursos.",
         tags=["16x", "Bedwars", "Espacial"],
         nota="O autor criou o pacote combinando os pacotes Bonsai (HoodiePacks) e Devilled (WolfAva)."),
    dict(id="dragonfruit-16x", nome="Dragonfruit 16x", cat="texturas", fonte="rp", slug="dragonfruit",
         autor="Nayxo", arquivo="Dragonfruit 16x.zip",
         desc="Tema roxo inspirado em pitaya, focado em Bedwars e baseado no Bonsai (HoodiePacks). O autor também lançou versões vermelha e amarela.",
         tags=["16x", "Bedwars", "Tema roxo"]),
    dict(id="creelay-pvp", nome="Creelay PVP", cat="texturas", fonte="rp", slug="creelay-1.8.9",
         autor="crelay", arquivo="Creelay PVP.zip",
         desc="Pacote verde para PvP e Bedwars com barras de metal animadas, espadas curtas, inventário transparente, céu personalizado e texturas novas para os blocos principais do PvP.",
         tags=["16x", "PvP", "Bedwars"],
         nota="O projeto foi arquivado no Modrinth: ainda dá para baixar os arquivos, mas não recebe mais atualizações."),
]


# ---------------------------------------------------------------------------
# TEXTURAS PvP 8x, 16x e 32x — pacotes mais baixados do PVPRP (https://pvprp.com)
# com tag de versão 1.8, ordenados por downloads (o PVPRP não tem pacotes 36x).
# fonte: "pvprp" — o gerador consulta a página do pack, confere a versão 1.8 e o
# .zip oficial (downloadUrl) com HEAD. "direto": False marca os que precisam ser
# baixados pela página (arquivo .7z, .txt com links externos ou .zip com pasta
# extra). O PVPRP não envia cabeçalho CORS: o navegador salva o .zip com o nome
# original do servidor (com códigos §); o instalador .ps1 usa o campo "arquivo".
# Ícones locais em img/texturas/<pid>.png (pack.png ou banner do pack).
# ---------------------------------------------------------------------------
TEXTURAS_PVPRP = [
    # ---------------------------- 16x ----------------------------
    dict(id="bombies-180k-16x", pid="6858", nome="Bombies 180k 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="Tory", arquivo="Bombies 180k [16x].zip",
         desc="Pacote 16x do Tory com espadas de diamante ciano curtas, pérolas do End combinando e hotbar escura com detalhes ciano. Tem céus personalizados separados para dia, pôr do sol e noite.",
         tags=["16x", "PvP", "Espadas curtas", "Céu personalizado", "Azul"]),
    dict(id="bombies-80k-16x", pid="240", nome="Bombies 80k 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="Tory", arquivo="Bombies 80k [16x].zip",
         desc="A versão 80k do Bombies: espadas de diamante ciano, pérolas do End verdes e hotbar escura com borda azul. Os céus personalizados trazem camadas de nuvens, pôr do sol e estrelas. A variante com espadas curtas também está no catálogo.",
         tags=["16x", "PvP", "Céu personalizado", "Azul"]),
    dict(id="midnight-16x", pid="1132", nome="midnight 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="Zuxt e looshy", arquivo="midnight 16x.zip",
         desc="Tema escuro e noturno de Zuxt com looshy: céu e lua personalizados, texturas CTM, GUI e fonte próprias e animações. Um dos pacotes 16x mais baixados do PVPRP.",
         tags=["16x", "PvP", "Tema escuro", "Céu personalizado"]),
    dict(id="ranked-bedwars-16x", pid="683", nome="Ranked Bedwars 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="Tory", arquivo="Ranked Bedwars [16x].zip",
         desc="Feito para Bedwars ranqueado: espadas de diamante ciano curvadas, pérolas do End combinando, hotbar escura com contorno ciano, lãs coloridas e céus personalizados.",
         tags=["16x", "Bedwars", "PvP", "Céu personalizado", "Azul"]),
    dict(id="fruitful-chifruit-100k-16x", pid="1258", nome="FruitFul! Chifruit 100k 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="InkKat_", arquivo="FruitFul Chifruit 100k [16x].zip",
         desc="Pacote comemorativo de 100k downloads da Chifruit (InkKat_): tema frutado em ciano e azul, texturas totalmente personalizadas, espadas inclinadas, lãs, céu personalizado e animações.",
         tags=["16x", "Bedwars", "Skywars", "PvP", "Céu personalizado", "Ciano"]),
    dict(id="cropfault-16x", pid="1173", nome="CropFault 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="Boss Bunny", arquivo="CropFault [16x].zip",
         desc="Feito por Boss Bunny (com desat) para os 300k do trycs: mais de 2.000 texturas CTM, céus personalizados, fonte e GUI próprias, lãs e animações — visual colorido para PvP e Bedwars.",
         tags=["16x", "PvP", "Bedwars", "Céu personalizado"]),
    dict(id="bombies-80k-short-swords-16x", pid="241", nome="Bombies 80k - short swords 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="Tory", arquivo="Bombies 80k - short swords [16x].zip",
         desc="A versão 80k do Bombies com espadas curtas, que ocupam menos a tela e deixam a mira mais livre. Mantém as pérolas verdes, a hotbar azul e os céus personalizados do pacote original.",
         tags=["16x", "PvP", "Espadas curtas", "Céu personalizado", "Azul"]),
    dict(id="azura-16x", pid="884", nome="azura 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="keno", arquivo="azura [16x].zip",
         desc="Pacote de keno (feito para Specular) com tema azul-turquesa: mais de mil texturas CTM, céu personalizado, 32 texturas de lã, GUI e fonte próprias, animações e pinturas novas.",
         tags=["16x", "PvP", "Céu personalizado", "Ciano"]),
    dict(id="lunar-16x", pid="232", nome="Lunar 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="Tory", arquivo="Lunar [16x].zip",
         desc="Tema noturno e lunar do Tory: céu e luar personalizados, texturas CTM, 64 texturas de lã, GUI e fonte próprias, animações e pinturas novas.",
         tags=["16x", "PvP", "Tema lunar", "Céu personalizado"]),
    dict(id="vaporwave-16x", pid="451", nome="Vaporwave 16x", cat="texturas", fonte="pvprp", res="16x",
         autor="MrKrqbs", arquivo="Vaporwave [16x].zip",
         desc="Estética vaporwave em laranja, roxo e rosa: céu personalizado com sol e montanhas em neon, 256 texturas CTM, fonte própria, GUI e animações — e ajuda no FPS.",
         tags=["16x", "PvP", "Bedwars", "Skywars", "Céu personalizado", "Vaporwave"]),

    # ---------------------------- 32x ----------------------------
    dict(id="bedwars-v2-32x", pid="535", nome="Bedwars v2 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="Tory", arquivo="Bedwars v2 [32x].zip",
         desc="Versão 2 do pacote de Bedwars do Tory em 32x: espadas de diamante azul-claro, pérolas do End em forma de anel, lãs 32x detalhadas, hotbar escura, interface azul e céus personalizados.",
         tags=["32x", "Bedwars", "PvP", "Céu personalizado", "Azul"]),
    dict(id="ranked-32x", pid="313", nome="Ranked 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="Mek", arquivo="Ranked [32x].zip",
         desc="Pacote 32x do Mek para partidas ranqueadas: mais de 1.800 texturas CTM, céu personalizado, fonte e GUI próprias e animações.",
         tags=["32x", "Ranked", "PvP", "Céu personalizado"]),
    dict(id="ranked-black-white-32x", pid="380", nome="Ranked (Black & White) 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="Mek", arquivo="Ranked [32x] - Black & White.zip",
         desc="A versão preto e branco do Ranked 32x do Mek: o mesmo conjunto de texturas e CTM do pacote original, com paleta monocromática de alto contraste.",
         tags=["32x", "Ranked", "PvP", "Preto e branco"]),
    dict(id="nebula-32x", pid="9301", nome="nebula 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="looshy", arquivo="nebula [32x].zip",
         desc="Feito por looshy para os 300k do intel: tema espacial em azul e ciano, espadas finas, mais de 1.800 texturas CTM, céu personalizado, lãs e animações. Muito usado em Bridge, Ranked e Skywars.",
         tags=["32x", "PvP", "Bedwars", "Bridge", "Skywars", "Espadas finas", "Céu personalizado"]),
    dict(id="rossweisse-32x", pid="12579", nome="Rossweisse 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="Akqme", arquivo="Rossweisse [32x].zip",
         desc="Pacote temático de anime do Akqme: mais de 2.500 texturas CTM, texturas animadas, céu personalizado, fonte e GUI próprias. É um dos arquivos mais pesados do catálogo (72 MB).",
         tags=["32x", "Anime", "Bedwars", "Bridge", "Céu personalizado", "Animado"]),
    dict(id="scope-revamp-32x", pid="168", nome="Scope Revamp 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="iSparkton", arquivo="Scope Revamp [32x].zip",
         desc="Releitura do clássico Scope em 32x: espadas de diamante finas com cabo preto e prateado, pérolas do End azuis, hotbar preta e céu personalizado.",
         tags=["32x", "PvP", "Céu personalizado", "Azul"]),
    dict(id="marin-kitagawa-32x", pid="4931", nome="Marin Kitagawa 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="Akqme", direto=False,
         desc="Pacote temático da Marin Kitagawa (Sono Bisque Doll) feito por Akqme: visual de anime com texturas animadas, céu personalizado, itens e GUI temáticos para Bedwars e PvP.",
         tags=["32x", "Anime", "Bedwars", "PvP", "Céu personalizado", "Animado"],
         nota="A página do PVPRP entrega um arquivo .txt com links do MediaFire; escolha o link \"Pack 1.7.10-1.8.9\"."),
    dict(id="simply-bombies-200k-32x", pid="10803", nome="simply (bombies 200k) 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="looshy", arquivo="simply (bombies 200k) [32x].zip",
         desc="Feito por looshy para os 200k do Tory (Bombies): tema azul e ciano com espadas finas, mais de 1.900 texturas CTM, céu personalizado, lãs e foco em FPS. Muito usado em Bridge e Ranked.",
         tags=["32x", "PvP", "Bedwars", "Bridge", "Ranked", "Espadas finas", "Céu personalizado", "Azul"]),
    dict(id="thelasteve-5k-32x", pid="1403", nome="TheLaSteve's 5k Pack 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="barbei", arquivo="TheLaSteves 5k Pack [32x].zip",
         desc="Pacote comemorativo de 5k do barbei em 32x: céu personalizado, texturas CTM, fonte e GUI próprias, animações e até sons personalizados.",
         tags=["32x", "PvP", "Céu personalizado", "Sons personalizados"]),
    dict(id="laze-32x", pid="311", nome="lazE 32x", cat="texturas", fonte="pvprp", res="32x",
         autor="looshy e Zuxt", arquivo="lazE [32x].zip",
         desc="Feito por looshy e Zuxt em 32x: mais de 1.800 texturas CTM, texturas CIT para itens, céu personalizado, fonte e GUI próprias, lãs e animações.",
         tags=["32x", "PvP", "Céu personalizado"]),

    # ---------------------------- 8x ----------------------------
    dict(id="zion-8x", pid="715", nome="Zion & 8x", cat="texturas", fonte="pvprp", res="8x",
         autor="Chr7st", direto=False,
         desc="O pacote 8x mais baixado do PVPRP: tema de céu noturno com céu e nuvens personalizados, 25 sons novos, GUI própria, partículas e texturas animadas — tudo em 8x para renderizar rápido e liberar FPS.",
         tags=["8x", "PvP", "Céu noturno", "Sons personalizados"],
         nota="O .zip oficial vem com uma pasta dentro (o pack.mcmeta não fica na raiz). Baixe pela página do PVPRP, extraia e coloque a pasta \"Zion 8x - Night Sky\" em resourcepacks."),
    dict(id="zoomed-8x", pid="1111", nome="Zoomed [] 8x", cat="texturas", fonte="pvprp", res="8x",
         autor="SpacyLmao e Retrø", arquivo="Zoomed [8x].zip",
         desc="Pacote 8x de Retrø e SpacyLmao com visual ciano e azul: 170 texturas CTM, fonte e GUI próprias, animações, partículas e pinturas novas.",
         tags=["8x", "PvP", "Ciano"]),
    dict(id="god-pack-8-8x", pid="13924", nome="God Pack 8 8x", cat="texturas", fonte="pvprp", res="8x",
         autor="TakYz", direto=False,
         desc="Pacote 8x focado em FPS e leveza: 372 texturas de blocos, 46 de itens, GUI e armaduras em 8x para computadores fracos rodarem o jogo com mais fluidez.",
         tags=["8x", "FPS", "PvP"],
         nota="O download é um arquivo .7z: baixe pela página do PVPRP, extraia com 7-Zip ou WinRAR e coloque a pasta extraída (\"God Pack [FPS] 8x8\") em resourcepacks."),
    dict(id="default-edit-300kb-8x", pid="18776", nome="Default Edit (menos de 300 KB) 8x", cat="texturas", fonte="pvprp", res="8x",
         autor="darioxkkj", arquivo="Default Edit [8x].zip",
         desc="Edição do visual padrão em 8x com menos de 300 KB: lãs, espadas curtas, céu personalizado, overlay, fonte e GUI próprias — leve, rápido de baixar e feito para ganhar FPS.",
         tags=["8x", "Default Edit", "Bedwars", "Skywars", "Céu personalizado", "FPS"]),
    dict(id="vaes-8x", pid="691", nome="Vaes 8x", cat="texturas", fonte="pvprp", res="8x",
         autor="toileh", arquivo="Vaes 8x.zip",
         desc="Pacote 8x do toileh com 22 texturas de céu personalizado, dezenas de texturas CTM, colormap e lightmap próprios, GUI, fonte e animações.",
         tags=["8x", "PvP", "Céu personalizado"]),
    dict(id="netran-8x", pid="20158", nome="NeTrAn 8x", cat="texturas", fonte="pvprp", res="8x",
         autor="momaas", arquivo="NeTrAn [8x].zip",
         desc="Pacote 8x do momaas focado em FPS para Bedwars, Bridge e Ranked: edição do default com espadas longas, lãs, céu personalizado e GUI própria.",
         tags=["8x", "Bedwars", "Bridge", "Ranked", "Default Edit", "Céu personalizado", "FPS"]),
    dict(id="huh-8x", pid="18800", nome="Huh 8x", cat="texturas", fonte="pvprp", res="8x",
         autor="PVPRP", arquivo="Huh 8x.zip",
         desc="Pacote 8x de PvP para Bedwars e Duels com visual minimalista em preto e verde, 64 texturas de lã, fonte e GUI próprias e pinturas novas — pensado para aumentar o FPS.",
         tags=["8x", "Bedwars", "Duels", "PvP", "FPS"]),
]

# ---------------------------------------------------------------------------
# TEXTURAS DO PACKSMC (itens manuais: o botão "Baixar" abre a página do pack)
# Top 100 da categoria 1.8.9 do packsmc.com filtrado em 16x/32x (59 + 21 = 80).
# O PacksMC não libera link direto do .zip: o link abaixo já abre o pack em ?version=1.8.9,
# onde o site converte o upload original (1.21) para 1.8.9 e libera o download com conta grátis.
# ---------------------------------------------------------------------------
NOTA_PACKSMC = (
    "Download grátis só pela página do PacksMC (conta grátis; alguns autores pedem passar pelo Discord antes). "
    "O link já abre o pack na versão 1.8.9 e o PacksMC converte e monta o .zip na hora."
)


def _pmc(id, slug, nome, res, autor, downloads, desc, tags):
    return dict(
        id=id, nome=nome, cat="texturas", fonte="packsmc", fonteNome="PacksMC", res=res,
        slug=slug, autor=autor, desc=desc, tags=tags, tipo="textura", nota=NOTA_PACKSMC,
        papel="principal", compat="1.8.9", deps=[], downloadUrl=None, downloads=downloads,
        url=f"https://packsmc.com/pack/{slug}?version=1.8.9",
        icon=f"img/texturas/pmc-{slug}.png",
    )


TEXTURAS_PACKSMC = [
    _pmc("pmc-swight-v3", "swight-v3-d5e1021c", "Swight V3", "16x", "Sub2jiro", 56073,
         "Pacote 16x por Sub2jiro para UHC, Sword, SMP, Axe e Nether Pot: visual azul, ciano e roxo com céu e GUI personalizados, fonte própria, partículas e texturas animadas; atualizado com brilho de encantamento e ferramentas novas.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-pigblack", "pigblack-d86ff953", "PigBlack", "16x", "PigmanMC", 46381,
         "Pacote 16x preto e ciano por PigmanMC (Pigmen) para PvP: elytra, fogos e partículas em preto, mais de 300 modelos 3D, céu e GUI personalizados, sons próprios, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Ciano"]),
    _pmc("pmc-baseballbeans-clean-pack", "baseballbeans-clean-pack-648d8668", "BaseballBeans Clean Pack", "16x", "BaseballBeans", 39812,
         "Pacote 16x limpo por BaseballBeans para PvP: texturas nítidas em azul, ciano e magenta, 59 texturas animadas, mais de 300 modelos 3D, fonte, GUI, sons e partículas personalizados e fogo baixo.",
         ["16x", "PvP", "Modelos 3D", "Sons personalizados", "GUI personalizada", "Azul"]),
    _pmc("pmc-melody-pack", "melody-pack-2ead5f60", "Melody Pack", "32x", "Fabriicio", 23214,
         "Pacote 32x por Fabriicio para UHC, Crystal, Nether Pot, SMP e Mace: tema azul, magenta e rosa com céu e GUI próprios, fonte personalizada, 22 texturas animadas, partículas e fogo baixo.",
         ["32x", "PvP", "UHC", "Crystal", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Azul"]),
    _pmc("pmc-v1ktor2slow-txp", "v1ktor2slow-txp-5554f984", "V1ktor2slow TxP", "16x", "V1ktor2slow", 22992,
         "Pacote 16x clean por V1ktor2slow, baseado no Diasmp: detalhes em ciano e vermelho, céu e fonte personalizados, 26 texturas animadas, sons e partículas próprios e fogo baixo; bom para vários kits.",
         ["16x", "PvP", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Ciano"]),
    _pmc("pmc-zansblack", "zansblack-a2d508d5", "ZansBlack", "16x", "Zansyz", 21520,
         "Pacote 16x preto e ciano por Zansyz para Crystal, Sword, Mace, SMP e Axe: espadas menores, escudo baixo, totem pequeno e animado, céu e GUI personalizados, sons próprios, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Crystal", "Sword", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Azul"]),
    _pmc("pmc-bloodlust", "bloodlust-28e8d691", "BloodLust", "32x", "Fabriicio", 19919,
         "Pacote 32x vermelho por Fabriicio para UHC, Sword, Crystal, Nether Pot e SMP: visual agressivo em vermelho e preto, céu e GUI personalizados, fonte própria, 36 texturas animadas e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Vermelho"]),
    _pmc("pmc-vanilla-3d-crystal-by-marlowww", "vanilla-3d-crystal-by-marlowww-1d1125ed", "Vanilla+ 3D crystal by Marlowww", "32x", "RomyraaaX", 19562,
         "Pacote 32x vanilla+ criado por Marlowww e enviado por RomyraaaX, focado em Crystal e UHC: cristais e itens em 3D, texturas em ciano, magenta e vermelho, GUI e fonte personalizadas, sons e partículas próprios e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Modelos 3D", "Sons personalizados", "GUI personalizada", "Ciano"]),
    _pmc("pmc-hollow-knight-pack", "hollow-knight-pack-7366743d", "Hollow Knight Pack", "16x", "Fabriicio", 13912,
         "Pacote 16x temático de Hollow Knight por Fabriicio: visual azul e vermelho para UHC, Crystal, Mace, Nether Pot e SMP, céu e GUI próprios, modelos 3D, texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Crystal", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Azul"]),
    _pmc("pmc-dewier-20k", "dewier-20k-e1d92088", "Dewier 20k", "16x", "Technolot", 12291,
         "Pacote 16x comemorativo de 20k por Technolot (edição Dewier): visual ciano e roxo para UHC, Sword, SMP, Bedwars e Soup, com céu, GUI e fonte personalizados, 20 texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-karma", "karma-3c3439c0", "KARMA", "16x", "Reficamon", 11776,
         "Pacote 16x KARMA por Reficamon, tema cristão em vermelho e preto portado do Bedrock: foco em Spear, Mace, Sword, SMP e Nether Pot, céu e GUI personalizados, sons próprios e fogo baixo.",
         ["16x", "PvP", "Spear", "Mace", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Ciano"]),
    _pmc("pmc-lluri-100k-pack", "lluri-100k-pack-94064576", "lluri 100k pack", "16x", "lluri", 10411,
         "Pacote 16x comemorativo de 100k do lluri: visual ciano para UHC, Sword, Mace, SMP e Nether Pot, com céu e GUI personalizados, 246 modelos 3D, 14 texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-doly-50000", "doly-50000-af0aa44b", "Doly 50000", "32x", "BaseballBeans", 10150,
         "Pacote 32x Doly 50000 por BaseballBeans: tema ciano para UHC, Sword, Crystal, Mace e SMP, céu e GUI próprios, fonte e sons personalizados, modelos 3D, texturas animadas e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Ciano"]),
    _pmc("pmc-sin-32x", "sin-32x-f44bb210", "Sin 32x", "32x", "Technolot", 10046,
         "Pacote 32x Sin por Technolot para UHC, Sword, Bedwars, Bow e Soup: visual neutro com céu e GUI personalizados, fonte própria, texturas animadas, partículas e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada"]),
    _pmc("pmc-ashen", "ashen-1fc56c55", "Ashen", "16x", "Pepf_", 9731,
         "Pacote 16x de fantasia sombria por Pepf_ para PvP: visual escuro com detalhes em vermelho, 177 modelos 3D, céu e GUI personalizados, partículas, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Vermelho"]),
    _pmc("pmc-marin-kitagawa-pvp-pack", "marin-kitagawa-pvp-pack-7e494b4a", "Marin Kitagawa PvP Pack", "32x", "v3xant", 8380,
         "Pacote 32x temático da Marin Kitagawa (Sono Bisque Doll) enviado por v3xant, com crédito à Shymaa pelo pack original: tema laranja de anime para PvP, céu e GUI personalizados, sons próprios e texturas animadas. O catálogo já tem outra versão de Marin Kitagawa (via PVPRP).",
         ["32x", "PvP", "Céu personalizado", "Sons personalizados", "GUI personalizada", "Laranja"]),
    _pmc("pmc-janpan-private", "janpan-private-5de153c0", "Janpan Private", "16x", "Technolot", 8063,
         "Pacote 16x Janpan Private por Technolot: visual ciano e vermelho para UHC, Sword, Bedwars, Bow e Soup, com céu, GUI e fonte personalizados, 12 modelos 3D, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-duolingo-pack", "duolingo-pack-9085f400", "Duolingo Pack", "32x", "Fabriicio", 7715,
         "Pacote 32x temático do Duolingo por Fabriicio: cores verde, ciano e roxo para UHC, Nether Pot, Mace, SMP e Crystal, com céu e GUI próprios, fonte personalizada, modelos 3D e fogo baixo.",
         ["32x", "PvP", "UHC", "NetherPot", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-swight", "swight-7b21ea76", "swight", "16x", "Goonaim", 7686,
         "Pacote 16x estilo vanilla por Goonaim: visual azul e ciano com 478 modelos 3D, céu, GUI e fonte personalizados, partículas e 20 texturas animadas.",
         ["16x", "PvP", "Vanilla", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Azul"]),
    _pmc("pmc-radiate-32x", "radiate-32x-be4cc028", "Radiate 32x", "32x", "Technolot", 7354,
         "Pacote 32x Radiate por Technolot (comemorativo de 200k): paleta magenta, roxo e vermelho para PvP, céu e GUI personalizados, 14 texturas animadas, partículas e fogo baixo.",
         ["32x", "PvP", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Magenta"]),
    _pmc("pmc-karma-prismatic", "karma-prismatic-d064511b", "KARMA Prismatic", "16x", "Reficamon", 6399,
         "Pacote 16x KARMA Prismatic por Reficamon: versão colorida do KARMA para Spear, Mace, SMP, Nether Pot e Sword, com 38 texturas animadas, céu e GUI personalizados, sons próprios e fogo baixo.",
         ["16x", "PvP", "Spear", "Mace", "Céu personalizado", "Modelos 3D", "Sons personalizados"]),
    _pmc("pmc-daviale-500-subs", "daviale-500-subs-abd4911b", "Daviale 500 subs", "16x", "Fabriicio", 6362,
         "Pacote 16x comemorativo de 500 inscritos por Fabriicio (Daviale): tema laranja para UHC, Sword, Crystal, Nether Pot e SMP, céu e GUI personalizados, 24 texturas animadas e partículas.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Laranja"]),
    _pmc("pmc-9blue1fault-8f16x80", "9blue1fault-8f16x80-3c015776", "9Blue1fault 8f16x80", "16x", "BaseballBeans", 6214,
         "Pacote 16x 9Blue1fault por BaseballBeans: visual azul e roxo para UHC, Sword, Crystal, SMP e Mace, com céu e GUI personalizados, fonte e sons próprios, texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Sons personalizados", "GUI personalizada", "Azul"]),
    _pmc("pmc-supreme", "supreme-7452b8cf", "Supreme", "16x", "Fabriicio", 6000,
         "Pacote 16x Supreme por Fabriicio: visual vermelho para UHC, Sword, Crystal, Nether Pot e SMP, com céu e GUI personalizados, fonte e sons próprios, 15 modelos 3D, texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Vermelho"]),
    _pmc("pmc-glorious", "glorious-2c4a6adf", "GLORIOUS", "16x", "Speck_YT", 5536,
         "Pacote 16x GLORIOUS por Speck_YT: paleta ciano e magenta para UHC, Sword, Nether Pot, SMP e Axe, com céu e GUI personalizados, fonte própria, partículas, texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-tridan-texture-pack", "tridan-texture-pack-4645673e", "TriDan Texture Pack", "16x", "Slowkie_", 5283,
         "Pacote 16x TriDan por Slowkie_: visual ciano e vermelho para Axe, SMP, Bedwars, UHC e Sword, com escudo e espada baixos, 60 modelos 3D, céu e GUI personalizados, sons próprios e fogo baixo.",
         ["16x", "PvP", "Axe", "SMP", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Ciano"]),
    _pmc("pmc-zansflowerpack", "zansflowerpack-b5442af0", "ZansFlowerPack", "16x", "Zansyz", 5168,
         "Pacote 16x ZansFlowerPack por Zansyz: blocos, armaduras e brilho personalizados em ciano, magenta e roxo para Sword, Crystal, Mace, UHC e Bedwars, além de GUI, fonte, sons, partículas, 18 texturas animadas e sem fogo.",
         ["16x", "PvP", "Sword", "Crystal", "Modelos 3D", "Sons personalizados", "GUI personalizada", "Ciano"]),
    _pmc("pmc-summer-16x", "summer-16x-6b374f4c", "Summer 16x", "16x", "Technolot", 5095,
         "Pacote 16x Summer por Technolot: tema de verão em ciano e roxo para Bedwars, Skywars, Fireball, UHC e Boxing, com céu e GUI personalizados, fonte própria, 17 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Bedwars", "Skywars", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-fallen-angel", "fallen-angel-0f70d0e9", "Fallen Angel", "16x", "Technolot", 5083,
         "Pacote 16x Fallen Angel por Technolot: visual ciano com 329 modelos 3D para PvP, céu e GUI personalizados, fonte e sons próprios, 19 texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Ciano"]),
    _pmc("pmc-faith-war-32", "faith-war-32-d4026238", "Faith War 32", "32x", "koreapoludniowa", 4731,
         "Pacote 32x Faith War (3K PACKS) por koreapoludniowa: tema ciano e laranja com céu e GUI personalizados, fonte própria, 16 texturas animadas, partículas e fogo baixo.",
         ["32x", "PvP", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-snowfall", "snowfall-b9c4e63d", "Snowfall", "16x", "Reficamon", 4605,
         "Pacote 16x Snowfall por Reficamon: tema de neve em ciano para UHC, Sword, Mace, Spear e SMP, com céu e GUI personalizados, sons próprios, 15 texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Ciano"]),
    _pmc("pmc-jadenman-resource-pack", "jadenman-resource-pack-9908dfff", "Jaden_MAN RESOURCE PACK", "16x", "wasd", 4506,
         "Pacote 16x overlay por wasd inspirado no Resource Pack do Jaden_MAN (feito por itzjarrett_/WASD): texturas em ciano e vermelho para aplicar por cima de outro pacote em PvP.",
         ["16x", "PvP", "Overlay", "Ciano"]),
    _pmc("pmc-phantom-16x", "phantom-16x-8f7c4cbf", "Phantom 16x", "16x", "Technolot", 4457,
         "Pacote 16x Phantom por Technolot com 103 texturas animadas: visual azul e roxo para Bedwars, Skywars, Bridge, Boxing e Fireball, céu e GUI personalizados, fonte e sons próprios e fogo baixo.",
         ["16x", "PvP", "Bedwars", "Skywars", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Azul"]),
    _pmc("pmc-bombies-fault-16x", "bombies-fault-16x-0e8bf13f", "bombies-fault-16x", "16x", "BaseballBeans", 4113,
         "Pacote 16x bombies-fault por BaseballBeans: mistura do estilo Bombies com Fault em rosa para UHC, Sword, Crystal, Mace e SMP, com GUI e fonte personalizadas, partículas e 8 texturas animadas.",
         ["16x", "PvP", "UHC", "Sword", "GUI personalizada", "Fonte personalizada", "Texturas animadas", "Rosa"]),
    _pmc("pmc-rhythm-16x", "rhythm-16x-d90e99b2", "Rhythm 16x", "16x", "Technolot", 4023,
         "Pacote 16x Rhythm por Technolot: visual azul, ciano e roxo para PvP, com céu e GUI personalizados, fonte e sons próprios, partículas, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Azul"]),
    _pmc("pmc-frixions-winter-pack", "frixions-winter-pack-2930545a", "Frixion's Winter Pack", "16x", "Frixion", 4020,
         "Pacote 16x de inverno por Frixion: tema gelado em ciano com GUI personalizada, partículas, texturas animadas e fogo baixo para PvP.",
         ["16x", "PvP", "GUI personalizada", "Texturas animadas", "Fogo baixo", "Ciano"]),
    _pmc("pmc-dewier-5k", "dewier-5k-2d49223e", "Dewier 5k", "16x", "Technolot", 3954,
         "Pacote 16x comemorativo de 5k por Technolot (edição Dewier): visual ciano e roxo para UHC, Sword, Bow, Bedwars e Soup, com céu, GUI e fonte personalizados, 22 texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-mr-blue-sky", "mr-blue-sky-4f15fccf", "Mr Blue Sky", "32x", "Fabriicio", 3748,
         "Pacote 32x Mr Blue Sky por Fabriicio: tema azul para UHC, Sword, Crystal, Nether Pot e SMP, com céu e GUI personalizados, fonte e sons próprios, 28 texturas animadas, modelos 3D e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Azul"]),
    _pmc("pmc-venom-v3-32x", "venom-v3-32x-87dc44f5", "Venom V3 32x", "32x", "Technolot", 3684,
         "Pacote 32x Venom V3 por Technolot: visual azul para PvP, céu e GUI personalizados, fonte própria, 9 texturas animadas, partículas e fogo baixo.",
         ["32x", "PvP", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-christmas-v2-16x", "christmas-v2-16x-413652ef", "Christmas+ V2 16x", "16x", "monkeyfog", 3505,
         "Pacote 16x natalino Christmas+ V2 por monkeyfog: cores verde e vermelho para Sword, Crystal, UHC, Mace e Spear, com céu e GUI personalizados, sons próprios, 21 modelos 3D, 24 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Sword", "Crystal", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Verde"]),
    _pmc("pmc-wine-32x", "wine-32x-8da422c2", "Wine 32x", "32x", "Technolot", 3293,
         "Pacote 32x Wine por Technolot: visual vinho em ciano e roxo para UHC, Sword, Soup, Bedwars e SMP, com céu e GUI personalizados, fonte própria, 10 texturas animadas e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-lunveros-texure-pack", "lunveros-texure-pack-905113ba", "Lunvero's Texure Pack!", "16x", "Lunvero", 3274,
         "Pacote 16x de Lunvero focado em PvP: visual limpo para UHC, Sword, Mace e Crystal, com 305 modelos 3D, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Modelos 3D", "Fogo baixo"]),
    _pmc("pmc-1-egirl-exposed-for-cheating", "1-egirl-exposed-for-cheating-696202a8", "#1 Egirl EXPOSED For Cheating", "16x", "Technolot", 3029,
         "Pacote 16x temático por Technolot para PvP: visual ciano com céu e GUI personalizados e fogo baixo.",
         ["16x", "PvP", "Céu personalizado", "GUI personalizada", "Fogo baixo", "Ciano"]),
    _pmc("pmc-caliente-fps-boost", "caliente-fps-boost-5e03881a", "Caliente [FPS BOOST]", "16x", "Technolot", 2948,
         "Pacote 16x Caliente por Technolot com foco em FPS: visual roxo e vermelho para Bedwars, UHC, Skywars, Bridge e Duels, céu e GUI personalizados, fonte própria, 10 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Bedwars", "UHC", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Roxo"]),
    _pmc("pmc-lumexs-tung-tung-pack", "lumexs-tung-tung-pack-94fc5d3f", "LUMEXS Tung Tung Pack", "32x", "smartmend (LUMEXScom)", 2939,
         "Pacote 32x temático do Tung Tung Sahur enviado por smartmend (LUMEXScom): sons personalizados de hit e totem, espada 3D e itens em tons de marrom para SMP, Nether Pot, Lifesteal, Dia Pot e Spear.",
         ["32x", "PvP", "SMP", "NetherPot", "Modelos 3D", "Sons personalizados", "Magenta"]),
    _pmc("pmc-scim-16x", "scim-16x-21f29607", "Scim 16x", "16x", "Technolot", 2903,
         "Pacote 16x Scim por Technolot: visual ciano e roxo para UHC, Sword, Bedwars, Bow e Soup, com céu e GUI personalizados, fonte própria, 11 texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-qwesta-16x-aqua", "qwesta-16x-aqua-d70d006b", "Qwesta 16x (Aqua)", "16x", "Technolot", 2892,
         "Pacote 16x Qwesta (Aqua) por Technolot: tema aquático em azul e roxo para Skywars, Bedwars, Fireball, Bridge e Boxing, com céu e GUI personalizados, fonte própria, 10 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Skywars", "Bedwars", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-spiritual-32x", "spiritual-32x-f2a6c476", "Spiritual 32x", "32x", "meowspirit", 2883,
         "Pacote 32x Spiritual por meowspirit: visual azul e roxo para UHC, Sword, Bedwars, Bow e Soup, com céu e GUI personalizados, fonte própria, texturas animadas e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-caelus-16x", "caelus-16x-6602af6e", "Caelus 16x", "16x", "Technolot", 2865,
         "Pacote 16x Caelus por Technolot: visual azul para Crystal, SMP e Survival, com céu e GUI personalizados, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Crystal", "SMP", "Céu personalizado", "GUI personalizada", "Texturas animadas", "Azul"]),
    _pmc("pmc-brilluxes-xmas-pack", "brilluxes-xmas-pack-da71df24", "Brilluxe's Xmas pack", "16x", "Brilluxe", 2702,
         "Pacote 16x natalino por Brilluxe: refaz espadas, machados, totem e pérolas com GUI, partículas e 273 modelos 3D próprios em azul e rosa, para Spear, Crystal e Mace.",
         ["16x", "PvP", "Spear", "Crystal", "Modelos 3D", "GUI personalizada", "Texturas animadas", "Azul"]),
    _pmc("pmc-violetia-16x", "violetia-16x-97730f5a", "Violetia 16x", "16x", "Technolot", 2684,
         "Pacote 16x Violetia por Technolot: tema violeta para Bedwars, UHC, Boxing, Fireball e Bridge, com céu e GUI personalizados, fonte e sons próprios, 11 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Bedwars", "UHC", "Céu personalizado", "Sons personalizados", "GUI personalizada", "Roxo"]),
    _pmc("pmc-sharpness-300k", "sharpness-300k-b29eb8ca", "Sharpness 300k", "16x", "Fabriicio", 2669,
         "Pacote 16x comemorativo de 300k por Fabriicio (Sharpness): visual ciano, magenta e vermelho para UHC, Crystal, Mace, Nether Pot e SMP, com GUI e fonte personalizadas, 15 texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Crystal", "Modelos 3D", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-crispy-hit-sound-some-edits", "crispy-hit-sound-some-edits-57727dc8", "crispy hit sound + some edits", "16x", "tymon kobo", 2598,
         "Pacote 16x de tymon kobo focado em Sword PvP: o famoso som de hit \"crispy\" com alguns ajustes visuais e um modelo 3D extra.",
         ["16x", "PvP", "Sword", "Modelos 3D", "Sons personalizados"]),
    _pmc("pmc-wisteria-121", "wisteria-121-b41af71e", "Wisteria 1.21+", "16x", "Technolot", 2571,
         "Pacote 16x Wisteria por Technolot: visual azul, magenta e roxo para Crystal, SMP e Survival, com céu e GUI personalizados, fonte própria, 6 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Crystal", "SMP", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-liquidation", "liquidation-6ee43886", "Liquidation", "32x", "Technolot", 2478,
         "Pacote 32x Liquidation por Technolot: visual azul e roxo para UHC, Sword, Bedwars, Bow e Soup, com céu e GUI personalizados, fonte própria, 8 texturas animadas e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-azura-revamp", "azura-revamp-d03a78d1", "azura Revamp.", "16x", "Technolot", 2384,
         "Pacote 16x azura Revamp por Technolot: releitura do azura em azul e roxo para UHC, Sword, SMP, Bedwars e Soup, com céu e GUI personalizados, fonte própria, 8 texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Azul"]),
    _pmc("pmc-queue-32x", "queue-32x-f0d0dc8e", "Queue 32x", "32x", "Technolot", 2350,
         "Pacote 32x Queue por Technolot: visual ciano e roxo para UHC, Sword, Bow, Bedwars e Soup, com céu e GUI personalizados, fonte própria, 10 texturas animadas e fogo baixo.",
         ["32x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-karma-gold-white", "karma-gold-white-1324db16", "KARMA Gold White", "16x", "Reficamon", 2247,
         "Pacote 16x KARMA Gold White por Reficamon: versão dourada e branca do KARMA para Sword, Mace, Spear, Nether Pot e UHC, com 38 texturas animadas, céu e GUI personalizados, sons próprios e fogo baixo.",
         ["16x", "PvP", "Sword", "Mace", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Amarelo"]),
    _pmc("pmc-spirited-16x-revamp", "spirited-16x-revamp-7cb157c2", "Spirited 16x REVAMP", "16x", "Technolot", 2198,
         "Pacote 16x Spirited REVAMP por Technolot: visual ciano e roxo para Bedwars, Skywars, UHC, Bridge e Duels, com céu e GUI personalizados, partículas, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Bedwars", "Skywars", "Céu personalizado", "GUI personalizada", "Texturas animadas", "Ciano"]),
    _pmc("pmc-garou", "garou-0e23cdd7", "GAROU", "32x", "Technolot", 2186,
         "Pacote 32x GAROU por Technolot: visual ciano para PvP, com 16 modelos 3D, 32 texturas animadas, céu e GUI personalizados, fonte própria, partículas e fogo baixo.",
         ["32x", "PvP", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-swight-v3-f6677ddd", "swight-v3-f6677ddd", "Swight V3 (builderbeast14)", "16x", "builderbeast14", 2176,
         "Pacote 16x Swight V3 enviado por builderbeast14: visual ciano e roxo para Sword e Mace, com céu e GUI personalizados, fonte própria, partículas e textura animada. É um envio separado do Swight V3 original (por Sub2jiro), também presente no catálogo.",
         ["16x", "PvP", "Sword", "Mace", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-bedwars", "bedwars-bceca8b1", "bedwars", "16x", "ron3", 2104,
         "Pacote 16x \"bedwars\" por ron3: visual azul e roxo focado em Bedwars, com céu e GUI personalizados, fonte própria, 9 texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "Bedwars", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-moxiez-16x", "moxiez-16x-97c5f5db", "Moxiez 16x", "16x", "Technolot", 2076,
         "Pacote 16x Moxiez por Technolot: visual rosa e roxo para Bedwars, Skywars, UHC, Fireball e Boxing, com 402 modelos 3D, céu e GUI personalizados, fonte própria e fogo baixo.",
         ["16x", "PvP", "Bedwars", "Skywars", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Rosa"]),
    _pmc("pmc-999", "999-e2ab0875", "999", "32x", "Technolot", 2009,
         "Pacote 32x 999 por Technolot: tema vermelho para PvP, com 41 texturas animadas, 7 modelos 3D, céu e GUI personalizados, fonte e sons próprios, partículas e fogo baixo.",
         ["32x", "PvP", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Vermelho"]),
    _pmc("pmc-argon-16x", "argon-16x-178e55cc", "Argon 16x", "16x", "Technolot", 1983,
         "Pacote 16x Argon por Technolot: visual roxo para UHC, Sword, Bedwars, Bow e Soup, com 252 modelos 3D, céu e GUI personalizados, fonte e sons próprios, 10 texturas animadas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "Modelos 3D", "Sons personalizados", "Roxo"]),
    _pmc("pmc-nico-fruit-16x-12111", "nico-fruit-16x-12111-b1d56027", "nico fruit 16x 1.21.11+", "16x", "Bengalith", 1943,
         "Pacote 16x nico fruit (feito por kenohw para notnico, enviado por Bengalith): tema colorido em azul, ciano, magenta e vermelho para Bedwars, UHC, Sword, Nether Pot e SMP, com céu e GUI personalizados, 21 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Bedwars", "UHC", "Céu personalizado", "GUI personalizada", "Texturas animadas", "Azul"]),
    _pmc("pmc-dewier-140k-12111", "dewier-140k-12111-f820378d", "Dewier 140k 1.21.11", "16x", "Bengalith", 1911,
         "Pacote 16x Dewier 140k convertido por Bengalith: visual ciano e laranja para Sword, UHC, SMP e Nether Pot, com céu e GUI personalizados, fonte própria, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Sword", "UHC", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-verizon-wifi", "verizon-wifi-9dbaeb0b", "Verizon Wifi", "16x", "Technolot", 1855,
         "Pacote 16x Verizon Wifi por Technolot: visual neutro de meme para PvP, com céu e GUI personalizados, fonte própria, 8 texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "Céu personalizado", "GUI personalizada", "Fonte personalizada"]),
    _pmc("pmc-mirkos-christmas-pack-12111", "mirkos-christmas-pack-12111-4e131bc0", "Mirko's Christmas Pack (1.21.11)", "16x", "MirkoJK", 1849,
         "Pacote 16x natalino por MirkoJK: praticamente todos os itens de PvP ganharam visual de Natal, com espadas de candy cane, 2.615 modelos 3D, GUI e sons personalizados e fogo baixo.",
         ["16x", "PvP", "Sword", "UHC", "Modelos 3D", "Sons personalizados", "GUI personalizada", "Azul"]),
    _pmc("pmc-treasure-16x", "treasure-16x-2971a387", "Treasure 16x", "16x", "Technolot", 1819,
         "Pacote 16x Treasure por Technolot: visual azul e roxo para Bedwars, Skywars, Fireball, Boxing e Bridge, com céu e GUI personalizados, fonte própria, texturas animadas e fogo baixo.",
         ["16x", "PvP", "Bedwars", "Skywars", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-jecs-black-hole-pack", "jecs-black-hole-pack-fecd5393", "Jec's Black Hole Pack", "16x", "_Jec", 1812,
         "Pacote 16x Jec's Black Hole por _Jec: visual escuro para Crystal, Spear, Mace, FFA e Duels, com céu e GUI personalizados, fonte própria, 10 texturas animadas e fogo baixo.",
         ["16x", "PvP", "Crystal", "Spear", "Céu personalizado", "GUI personalizada", "Fonte personalizada"]),
    _pmc("pmc-burst", "burst-b54d2d6e", "Burst", "16x", "Technolot", 1811,
         "Pacote 16x Burst por Technolot: visual ciano e roxo para UHC, Sword, Bedwars, Bow e Soup, com céu e GUI personalizados, fonte própria, 13 texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-way2heaven", "way2heaven-42a84be4", "Way2Heaven", "16x", "Technolot", 1796,
         "Pacote 16x Way2Heaven por Technolot: paleta azul e laranja para Crystal, SMP, Bedwars, Skywars e Survival, com 11 modelos 3D, céu e GUI personalizados, fonte própria e fogo baixo.",
         ["16x", "PvP", "Crystal", "SMP", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Azul"]),
    _pmc("pmc-dewier-150k", "dewier-150k-f5739e54", "Dewier 150k", "32x", "Dewier", 1757,
         "Pacote 32x Dewier 150k por Dewier: visual ciano e roxo para PvP competitivo, com céu e GUI personalizados, fonte própria, 2 modelos 3D, texturas animadas, partículas e fogo baixo.",
         ["32x", "PvP", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-girls-last-tour", "girls-last-tour-dd964807", "Girl´s Last Tour", "16x", "SillyKoyuki", 1743,
         "Pacote 16x inspirado em Girls' Last Tour por SillyKoyuki: visual preto e branco de mangá com detalhes em laranja para UHC, Sword, Crystal, Nether Pot e SMP, GUI personalizada, 3 modelos 3D, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Modelos 3D", "GUI personalizada", "Texturas animadas", "Laranja"]),
    _pmc("pmc-psd1-500k-pack", "psd1-500k-pack-fe03bc7c", "PSD1 500k pack", "16x", "pratham pratham kapoor", 1716,
         "Pacote 16x comemorativo de 500k do PSD1 (enviado por pratham pratham kapoor): visual ciano e vermelho para Crystal, UHC, SMP, Nether Pot e Lifesteal, com 322 modelos 3D, 388 texturas animadas, céu e GUI personalizados e fogo baixo.",
         ["16x", "PvP", "Crystal", "UHC", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-aquamarine-32x", "aquamarine-32x-140ce63c", "Aquamarine 32x", "32x", "AiroKun", 1636,
         "Pacote 32x Aquamarine por AiroKun: tema água-viva em ciano, com céu e GUI personalizados, fonte própria, 19 texturas animadas, partículas e fogo baixo.",
         ["32x", "PvP", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
    _pmc("pmc-qfault-16x", "qfault-16x-7e6f3bc1", "qFault 16x", "16x", "Technolot", 1626,
         "Pacote 16x qFault por Technolot: visual ciano e roxo para UHC, Sword, Soup, Bedwars e SMP, com céu e GUI personalizados, fonte própria, texturas animadas, partículas e fogo baixo.",
         ["16x", "PvP", "UHC", "Sword", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Ciano"]),
    _pmc("pmc-farcilif-private-16x", "farcilif-private-16x-83ad5617", "Farcilif Private 16x", "16x", "Technolot", 1616,
         "Pacote 16x Farcilif Private por Technolot: visual azul, ciano e roxo para PvP, com céu e GUI personalizados, fonte própria, partículas, textura animada e fogo baixo.",
         ["16x", "PvP", "Céu personalizado", "GUI personalizada", "Fonte personalizada", "Azul"]),
    _pmc("pmc-auric-32x-bedwars-fps-boost-189", "auric-32x-bedwars-fps-boost-189-21573334", "Auric 32x | Bedwars FPS Boost (1.8.9)", "32x", "_kaaam", 1586,
         "Pacote 32x Auric (Bedwars FPS Boost) por _kaaam: visual ciano e roxo para Bedwars, Skywars, FFA, Duels e minigames, voltado a FPS, com céu e GUI personalizados, fonte própria, 3 modelos 3D, texturas animadas e fogo baixo.",
         ["32x", "PvP", "Bedwars", "Skywars", "Céu personalizado", "Modelos 3D", "GUI personalizada", "Ciano"]),
]



# ---------------------------------------------------------------------------
# TEXTURAS DO GITHUB RELEASES (pasta de packs enviada pelo mantenedor do catálogo)
# 56 pacotes novos + o Summer 16x do PacksMC, que ganhou download direto pelo Release.
# Os .zip ficam em https://github.com/mimasmimas/mimasmimas.github.io/releases
# ---------------------------------------------------------------------------
RELEASE_TAG = "texturas-1.8.9-v1"
RELEASE_REPO = "mimasmimas/mimasmimas.github.io"
RELEASE_PAGINA = f"https://github.com/{RELEASE_REPO}/releases/tag/{RELEASE_TAG}"
RELEASE_BASE = f"https://github.com/{RELEASE_REPO}/releases/download/{RELEASE_TAG}"

NOTA_RELEASE = (
    "Arquivo .zip hospedado no GitHub Releases do site (pacote enviado pelo mantenedor do catálogo); "
    "os créditos são dos autores originais."
)
NOTA_CEU = (
    NOTA_RELEASE + " É um pacote só de céu (mcpatcher/sky): no 1.8.9 funciona com OptiFine e pode ser "
    "ativado junto com o seu pacote de texturas principal."
)
NOTA_NORMALIZADO = (
    " O .zip original vinha com uma pasta raiz e lixo do macOS; o arquivo foi reorganizado com "
    "pack.mcmeta na raiz para funcionar no 1.8.9."
)
NOTA_RAR = " O arquivo original era um .rar; foi convertido para .zip sem alterar o conteúdo."


def _rel(id, nome, res, autor, desc, tags, nota=None):
    arquivo = f"{id}.zip"
    return dict(
        id=id, nome=nome, cat="texturas", fonte="release", fonteNome="GitHub Releases", res=res,
        autor=autor, arquivo=arquivo, desc=desc, tags=tags, tipo="textura",
        nota=nota or NOTA_RELEASE, papel="principal", compat="1.8.9", deps=[],
        downloadUrl=f"{RELEASE_BASE}/{arquivo}", url=RELEASE_PAGINA,
        icon=f"img/texturas/{id}.png", downloads=0,
    )


TEXTURAS_RELEASE = [
    _rel('rel-purplo-16x', 'Purplo 16x', '16x', 'FreezingPurple',
         'Pacote 16x roxo e rosa de FreezingPurple feito para xswetz: blocos e itens essenciais do PvP, céu e GUI personalizados e texturas animadas.',
         ['16x', 'PvP', 'Tema roxo', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-8bits-retro-gvng', '8Bits Retro Gvng', '16x', 'Chill',
         'Pacote 16x com estética retrô e synthwave: blocos e itens repaginados, céu e GUI personalizados, fonte e sons próprios e 24 texturas animadas.',
         ['16x', 'PvP', 'Retrô', 'Céu personalizado', 'Sons personalizados', 'GUI personalizada', 'Fonte personalizada']),
    _rel('rel-kore-16x', 'korE 16x', '16x', 'vucs',
         'Pacote 16x de vucs com visual vermelho e rosa: centenas de texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte e sons próprios e 15 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'Sons personalizados', 'Vermelho', 'Rosa']),
    _rel('rel-sirius-16x', 'Sirius 16x', '16x', 'Kingjaa',
         'Pacote 16x azul de Kingjaa: blocos e itens repaginados, céu e GUI personalizados, fonte própria, modelos extras e 10 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Azul']),
    _rel('rel-smoke-16x', 'Smoke 16x', '16x', 'soyqwerty',
         'Pacote 16x de soyqwerty com visual noturno em azul e laranja: mais de 900 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 13 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'GUI personalizada', 'Tema escuro']),
    _rel('rel-emilia-sky', 'Emilia Sky', 'Céu', 'xThonyG',
         'Céu personalizado de xThonyG para OptiFine com a Emilia: nuvens e campo de estrelas em 1024x e propriedades de céu para o mundo. Não altera blocos nem itens — combine com outro pacote 16x.',
         ['Céu personalizado', 'OptiFine', 'Anime'], NOTA_CEU),
    _rel('rel-nightshade-16x', 'NightShade 16x', '16x', 'B0ltBlade_',
         'Pacote 16x de B0ltBlade_ com tema escuro e detalhes em roxo: blocos e itens repaginados, céu e GUI personalizados, fonte própria, 116 sons e 14 texturas animadas.',
         ['16x', 'PvP', 'Tema escuro', 'Céu personalizado', 'Sons personalizados', 'GUI personalizada']),
    _rel('rel-montfault-16x', 'MontFault 16x', '16x', 'Rh56',
         "Mont's 50k Pack, feito por Rh56: pacote 16x com blocos e itens repaginados, texturas CTM, céu e GUI personalizados, fonte própria e 10 texturas animadas.",
         ['16x', 'PvP', '50k', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-purp-16x', 'Purp 16x', '16x', 'Rh56',
         'Pacote 16x roxo de Rh56: blocos e itens repaginados, mais de 900 texturas CTM, céu e GUI personalizados, fonte própria e 16 texturas animadas.',
         ['16x', 'PvP', 'Tema roxo', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-kyozan-16x', 'Kyozan 16x', '16x', 'Flyne',
         'Kyozan, o pacote Momento 4.5k de Flyne: 16x com mais de 800 texturas CTM, 218 modelos 3D, céu e GUI personalizados, fonte própria e 17 texturas animadas.',
         ['16x', 'PvP', 'Momento 4.5k', 'CTM', 'Céu personalizado', 'Modelos 3D', 'GUI personalizada']),
    _rel('rel-annora-16x', 'Annora 16x', '16x', 'Kingjaa',
         'Pacote 16x de Kingjaa: blocos e itens repaginados, céu personalizado, GUI própria, fonte e 9 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Azul']),
    _rel('rel-pristine-16x', 'Pristine 16x Default Break', '16x', 'Rh56',
         'Pristine 16x Default Break, o pacote de 200k do Guiny feito por Rh56: blocos e itens repaginados, CTM, céu e GUI personalizados, fonte própria e 8 texturas animadas.',
         ['16x', 'PvP', '200k', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-lgx-16x', 'Lgx_ 16x', '16x', 'Lgx_',
         'Pacote de 100 inscritos do Lgx_: 16x com mais de 1.700 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 14 texturas animadas.',
         ['16x', 'PvP', '100 subs', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-nino-nakano-16x', 'Nino Nakano 16x', '16x', 'xThonyG',
         'Pacote 16x de xThonyG inspirado na Nino Nakano (Gotoubun no Hanayome): tema rosa, blocos e itens do PvP, céu e GUI personalizados, fonte própria e 14 texturas animadas.',
         ['16x', 'PvP', 'Anime', 'Céu personalizado', 'GUI personalizada', 'Rosa']),
    _rel('rel-ruby-hoshino-16x', 'Ruby Hoshino 16x', '16x', 'xThonyG',
         'Pacote 16x de xThonyG inspirado na Ruby Hoshino (Oshi no Ko): tema vermelho e rosa, blocos e itens do PvP, céu e GUI personalizados e 12 texturas animadas.',
         ['16x', 'PvP', 'Anime', 'Céu personalizado', 'GUI personalizada', 'Vermelho']),
    _rel('rel-yuki-suou-16x', 'Yuki Suou 16x', '16x', 'xThonyG',
         'Pacote 16x de xThonyG inspirado na Yuki Suou (Roshidere): tema azul e branco, blocos e itens do PvP, céu e GUI personalizados, fonte própria e 14 texturas animadas.',
         ['16x', 'PvP', 'Anime', 'Céu personalizado', 'GUI personalizada', 'Azul']),
    _rel('rel-sakura-night-sky', 'Sakura Night Sky', 'Céu', 'Yuruze',
         'Céu noturno de Yuruze para OptiFine: campo de estrelas em alta resolução e propriedades de céu para o mundo. Não altera blocos nem itens — combine com outro pacote 16x.',
         ['Céu personalizado', 'OptiFine', 'Noturno'], NOTA_CEU),
    _rel('rel-pokemon-16x-32x', 'Pokémon! 16x-32x', '16x', 'Kr4k_',
         'Pacote 16x (com itens em 32x) de Kr4k_ com tema Pokémon: blocos em 16x, 35 itens em 32x, modelos inspirados em Pokémon, céu e GUI personalizados, 22 sons próprios e 12 texturas animadas.',
         ['16x', 'Itens 32x', 'Pokémon', 'Céu personalizado', 'Modelos 3D', 'Sons personalizados'], NOTA_RELEASE + ' O autor chama o pacote de 16x-32x: a maioria das texturas é 16x, com 35 itens em 32x.'),
    _rel('rel-top-right-corner-16x', 'Top Right Corner 16x', '16x', 'Rh56',
         'Pacote 16x de Rh56 feito para NosDaemon pelos 30k: blocos e itens repaginados, céu e GUI personalizados, fonte própria e 22 texturas animadas.',
         ['16x', 'PvP', '30k', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-eclipse-16x', 'Eclipse 16x', '16x', '_whosnoahx',
         'Eclipse 16x, de _whosnoahx: mais de 900 texturas CTM, 1.595 modelos, céu e GUI personalizados, fonte e sons próprios, 17 texturas animadas e 142 texturas de entidades. É um pacote diferente do Eclipse PvP (FIRESTAR09_10) que também está no catálogo.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'Modelos 3D', 'Tema escuro']),
    _rel('rel-amoral-v2-16x', 'Amoral V2 16x', '16x', 'Wyvernishpacks',
         "Amoral V2 16x, de Wyvernishpacks ('the poison returns...'): tema verde e preto, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 11 texturas animadas.",
         ['16x', 'PvP', 'Céu personalizado', 'Verde', 'Tema escuro']),
    _rel('rel-rias-gremory-16x', 'Rias Gremory 16x', '16x', 'Akqme',
         'Pacote 16x de Akqme inspirado na Rias Gremory (High School DxD): tema vermelho, mais de 900 texturas CTM, 862 blocos e 383 itens repaginados, céu e GUI personalizados, fonte própria e 54 texturas animadas.',
         ['16x', 'PvP', 'Anime', 'CTM', 'Céu personalizado', 'Vermelho']),
    _rel('rel-venom-16x-revamp-sem-soundpack', 'Venom 16x Revamp (sem soundpack)', '16x', 'Jaxxthatsall & Rh56',
         'Revamp do Venom/Grape 16x (baseado no Bombies 80k de Tory) por Jaxxthatsall e Rh56, a partir do 1k do Viprah: mais de 1.100 texturas CTM, céu e GUI personalizados, fonte própria e 10 texturas animadas. Esta versão vem sem o pacote de sons.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'Tema roxo', 'Revamp do Bombies 80k']),
    _rel('rel-naruto-256x', 'Naruto 256x', '256x', 'Tory',
         'Pacote Naruto do Tory: blocos em 16x para manter o FPS e itens detalhados em 64x–256x (espadas, armaduras, pérolas e maçãs), mais de 900 texturas CTM, céu e GUI personalizados, fonte própria e 22 texturas animadas.',
         ['256x', '16x', 'PvP', 'Naruto', 'Anime', 'CTM', 'Itens em alta resolução'], NOTA_RELEASE + ' O autor identifica o pacote como 256x: os blocos são 16x e os itens/GUI vêm em resoluções maiores (64x a 256x).'),
    _rel('rel-immortal-16x', 'IMMORTAL 16x', '16x', 'Mxrg',
         'IMMORTAL 16x, revamp do Bombies 180k de Tory feito por Mxrg: tema escuro com detalhes em roxo, blocos e itens repaginados, céu e GUI personalizados, fonte e sons próprios e 18 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'Tema roxo', 'Revamp do Bombies 180k', 'Sons personalizados']),
    _rel('rel-spectre-16x', 'Spectre 16x', '16x', 'zuxt',
         'Spectre, o pacote de 25k do NosDaemon feito por zuxt: 16x em tons de azul e ciano, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 14 texturas animadas.',
         ['16x', 'PvP', '25k', 'Céu personalizado', 'GUI personalizada', 'Azul']),
    _rel('rel-venom-16x-revamp', 'VENOM 16x Revamp', '16x', 'Flakeout',
         'VENOM 16x Revamp, editado por Flakeout a partir do Venom/Grape (revamp do Bombies 80k de Tory): blocos e itens repaginados, céu e GUI personalizados, fonte própria, 6 modelos e 13 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'Tema roxo', 'Revamp do Bombies 80k', 'Modelos 3D']),
    _rel('rel-xenovia-quarta-16x', 'Xenovia Quarta 16x', '16x', 'Akqme',
         'Pacote 16x de Akqme inspirado na Xenovia Quarta (High School DxD): tema azul, quase 2.000 texturas CTM, 392 blocos e 117 itens repaginados, céu e GUI personalizados, fonte própria e 22 texturas animadas.',
         ['16x', 'PvP', 'Anime', 'CTM', 'Céu personalizado', 'Azul']),
    _rel('rel-wigchig-16x', 'WigChig 16x', '16x', 'Rh56',
         "WigChig's 10k Pack, feito por Rh56: pacote 16x com blocos e itens repaginados, CTM, céu e GUI personalizados, 5 modelos e 10 texturas animadas.",
         ['16x', 'PvP', '10k', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-backzy-blue-16x', 'Backzy Blue 16x', '16x', 'Tory',
         'Pacote 16x azul de Tory: blocos e itens repaginados, cama e escada em modelo 3D, céu personalizado, GUI própria e 22 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Modelos 3D', 'Azul']),
    _rel('rel-bubblerose-default-16x', 'BubbleRose Default 16x', '16x', 'tenoch_alan e yuruze',
         'Pacote 16x de tenoch_alan e yuruze: visual claro em azul e branco, mais de 1.600 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 22 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'GUI personalizada', 'Azul']),
    _rel('rel-incline-16x', 'Incline 16x', '16x', 'Pengu, Jaxx e Rh56',
         'Pacote 16x de Pengu, Jaxx e Rh56: quase 1.000 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 12 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-musa-16x', 'Musa 16x', '16x', 'Magma e Rh56',
         'Pacote 16x de Magma e Rh56: blocos e itens repaginados, céu e GUI personalizados, fonte própria e 10 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-impact-16x', 'Impact 16x', '16x', 'barbei',
         'Pacote 16x de barbei: mais de 3.300 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 23 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-mori-16x', 'MORI 16x', '16x', 'xswetz',
         'Pacote 16x de xswetz: blocos e itens repaginados, 35 arquivos de céu personalizado, GUI e fonte próprias, 68 sons e 28 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Sons personalizados']),
    _rel('rel-natura-x-16x', 'Natura X 16x', '16x', 'zBuilderch',
         'Pacote 16x de zBuilderch: mais de 2.500 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria, 108 sons, 40 modelos e 34 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'Sons personalizados', 'Modelos 3D']),
    _rel('rel-darkness-16x', 'Darkness 16x', '16x', 'Soundyzx',
         'Pacote 16x sombrio de Soundyzx: mais de 800 texturas CTM, 214 modelos, blocos e itens repaginados, céu e GUI personalizados, fonte e 82 sons próprios e 26 texturas animadas.',
         ['16x', 'PvP', 'Tema escuro', 'CTM', 'Céu personalizado', 'Modelos 3D']),
    _rel('rel-kotoamatsukami-16x', 'Kotoamatsukami 16x', '16x', 'Rispekt',
         'Pacote 16x de Rispekt com tema Kotoamatsukami (Naruto): mais de 1.500 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 18 texturas animadas.',
         ['16x', 'PvP', 'Naruto', 'Anime', 'CTM', 'Céu personalizado', 'Vermelho']),
    _rel('rel-segmental-fracture-16x', 'Segmental Fracture 16x', '16x', 'gamerknight_999',
         "Segmental Fracture, o AJB's 10k pack feito por gamerknight_999: pacote 16x com blocos e itens repaginados, GUI própria com 41 texturas, fonte e 9 texturas animadas.",
         ['16x', 'PvP', '10k', 'GUI personalizada', 'Roxo']),
    _rel('rel-im-dating-your-mother-16x', 'Im Dating Your Mother 16x', '16x', 'Pengu e Mario',
         'Pacote 16x de Pengu e Mario para os 100k do Technolot: blocos e itens repaginados (com algumas texturas em 20x), GUI ampliada com 74 texturas, céu próprio e 5 texturas animadas.',
         ['16x', 'PvP', '100k', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-marboro-16x', 'Marboro 16x', '16x', 'itz_Badcombo',
         'Pacote 16x de itz_Badcombo com tema Marboro: blocos e itens repaginados, céu e GUI personalizados, fonte própria, 13 sons e 17 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Sons personalizados']),
    _rel('rel-diablo-16x', 'Diablo 16x', '16x', 'coronic',
         'Pacote 16x de coronic com tema vermelho e laranja: mais de 1.700 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 11 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'Vermelho', 'GUI personalizada']),
    _rel('rel-notyaxo-100subs-16x', 'Notyaxo 100subs 16x', '16x', 'Crit2X',
         'Pacote 16x de Crit2X para os 100 inscritos do Notyaxo: mais de 900 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte e sons próprios e 18 texturas animadas.',
         ['16x', 'PvP', '100 subs', 'CTM', 'Céu personalizado', 'Sons personalizados']),
    _rel('rel-jaties-16x', 'Jaties 16x', '16x', 'qanh',
         'Pacote 16x de qanh para o JaluMC: blocos e itens repaginados, céu e GUI personalizados, fonte própria e 11 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Roxo']),
    _rel('rel-kburisu-16x', 'Kburisu 16x', '16x', 'Flyne',
         'Pacote 16x de Flyne (xflyne): mais de 800 texturas CTM, 218 modelos 3D, blocos e itens repaginados, GUI e fonte próprias e 16 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Modelos 3D', 'GUI personalizada', 'Roxo']),
    _rel('rel-8k-mohammad1665', '8k Mohammad1665', '16x', 'Mohammad1665',
         'Pacote 16x de Mohammad1665 para os 8k: mais de 1.300 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 13 texturas animadas.',
         ['16x', 'PvP', '8k', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-fusion-16x', 'Fusion 16x', '16x', 'Bananess, Luminight e Tyler',
         'Pacote 16x de Bananess, Luminight e Tyler feito para Technolot: mais de 800 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria e 12 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-june-16x-dark', 'June 16x Dark', '16x', 'paaralysed',
         'Versão escura do June 16x, por paaralysed: mais de 1.700 texturas CTM, blocos e itens repaginados, 18 arquivos de céu, GUI personalizada e 13 texturas animadas.',
         ['16x', 'PvP', 'Tema escuro', 'CTM', 'Céu personalizado', 'GUI personalizada'], NOTA_RELEASE + NOTA_NORMALIZADO),
    _rel('rel-june-16x', 'June 16x', '16x', 'paaralysed',
         'Pacote 16x de paaralysed: mais de 1.700 texturas CTM, blocos e itens repaginados, 18 arquivos de céu, GUI personalizada e 13 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'GUI personalizada'], NOTA_RELEASE + NOTA_NORMALIZADO),
    _rel('rel-zephyr-16x', 'Zephyr 16x', '16x', 'xSadfoxs',
         'Pacote 16x de xSadfoxs: mais de 800 texturas CTM, 329 itens repaginados, 35 arquivos de céu, GUI personalizada e 25 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'GUI personalizada']),
    _rel('rel-retro-16x', 'Retro 16x', '16x', 'Charx',
         'Pacote 16x retrô de Charx (@Charxiscito): blocos e itens repaginados, céu e GUI personalizados, fonte própria, 218 modelos e 16 texturas animadas.',
         ['16x', 'PvP', 'Retrô', 'Céu personalizado', 'GUI personalizada', 'Modelos 3D']),
    _rel('rel-wedles-16x', 'WedLes 16x', '16x', '',
         'Pacote 16x WedLes (WediaMC) com visual ciano e roxo: mais de 900 texturas CTM, blocos e itens repaginados, céu e GUI personalizados, fonte própria, 3 sons e 29 texturas animadas.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'Ciano', 'Roxo']),
    _rel('rel-dragonfruit-tyler-16x', 'Dragonfruit 16x (Tyler)', '16x', 'Tyler',
         'Dragonfruit 16x de Tyler: tema rosa e frutado, mais de 900 texturas CTM, 34 arquivos de céu, blocos e itens repaginados, GUI e fonte próprias, 218 modelos e 16 texturas animadas. É um pacote diferente do Dragonfruit 16x do Nayxo, que também está no catálogo.',
         ['16x', 'PvP', 'CTM', 'Céu personalizado', 'Rosa', 'GUI personalizada'], NOTA_RELEASE + NOTA_NORMALIZADO),
    _rel('rel-guava-16x', 'Guava 16x', '16x', 'Joely123_',
         'Pacote 16x portado por Joely123_: blocos e itens repaginados, 481 modelos, GUI personalizada, 5 sons próprios e 5 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Modelos 3D']),
    _rel('rel-lkoi-16x-revamp', 'lkoi 16x Revamp', '16x', 'kaof',
         'Pacote 16x de kaof (lkoi 16x Revamp): blocos e itens repaginados, céu e GUI personalizados, fonte própria e 14 texturas animadas.',
         ['16x', 'PvP', 'Céu personalizado', 'GUI personalizada', 'Rosa']),
    _rel('rel-smp-16x', 'SMP 16x', '16x', 'Artin',
         'Pacote 16x de Artin (smp 16x): blocos e itens repaginados, 14 arquivos de céu, GUI personalizada, fonte própria, 26 sons, 6 modelos e 12 texturas animadas.',
         ['16x', 'PvP', 'SMP', 'Céu personalizado', 'GUI personalizada', 'Sons personalizados'], NOTA_RELEASE + NOTA_RAR),
]

# Summer 16x: o .zip da pasta é o mesmo pacote do PacksMC (créditos a Aryo136 no pack.mcmeta);
# o item existente ganha o download direto pelo GitHub Releases.
RELEASE_UPGRADE = {
    "pmc-summer-16x": {
        "downloadUrl": f"{RELEASE_BASE}/summer-16x.zip",
        "arquivo": "summer-16x.zip",
        "nota": (
            "O .zip 1.8.9 é hospedado no GitHub Releases do site (mesmo pacote enviado ao PacksMC, "
            "com créditos a Aryo136 no pack.mcmeta); a página do PacksMC continua disponível como alternativa."
        ),
    },
}

# ---------------------------------------------------------------------------
# HELPERS
# ---------------------------------------------------------------------------

def http_json(url, timeout=25):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


def http_status(url, method="HEAD", timeout=25):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}, method=method)
        with urllib.request.urlopen(req, timeout=timeout) as r:
            return r.status, dict(r.headers)
    except Exception as e:
        return getattr(e, "code", 0), {}


def cdn_cf(file_id, filename):
    return (f"https://mediafilez.forgecdn.net/files/{file_id // 1000}/{file_id % 1000:03d}/"
            + urllib.parse.quote(filename))


def enriquecer_mr(mod):
    slug = mod["slug"]
    p = http_json(f"https://api.modrinth.com/v2/project/{slug}")
    q = urllib.parse.urlencode({"game_versions": json.dumps(["1.8.9"]), "loaders": json.dumps(["forge"])})
    vs = http_json(f"https://api.modrinth.com/v2/project/{slug}/version?{q}")
    if not vs:
        raise RuntimeError(f"sem versão 1.8.9 forge no Modrinth: {slug}")
    vs.sort(key=lambda v: v.get("date_published", ""), reverse=True)
    v = vs[0]
    arqs = v.get("files") or []
    arq = next((f for f in arqs if f.get("primary")), arqs[0])
    mod.update({
        "fonte": "modrinth", "fonteNome": "Modrinth", "slug": slug, "projectId": p["id"],
        "url": f"https://modrinth.com/mod/{slug}",
        "icon": p.get("icon_url"), "versao": v.get("version_number"), "arquivo": arq.get("filename"),
        "downloadUrl": arq.get("url"), "compat": "1.8.9", "downloads": p.get("downloads", 0),
    })
    if not mod.get("nota") and v.get("version_type") == "alpha":
        mod["nota"] = "Versão alpha no Modrinth; teste antes de usar em partidas importantes."
    return mod


def enriquecer_rp(mod):
    """Resource pack (textura) do Modrinth: versão 1.8.9 com loader 'minecraft'."""
    slug = mod["slug"]
    slug_q = urllib.parse.quote(slug, safe="")
    p = http_json(f"https://api.modrinth.com/v2/project/{slug_q}")
    q = urllib.parse.urlencode({"game_versions": json.dumps(["1.8.9"]), "loaders": json.dumps(["minecraft"])})
    vs = http_json(f"https://api.modrinth.com/v2/project/{slug_q}/version?{q}")
    if not vs:
        raise RuntimeError(f"sem versão 1.8.9 de resource pack no Modrinth: {slug}")
    vs.sort(key=lambda v: v.get("date_published", ""), reverse=True)
    v = vs[0]
    arqs = v.get("files") or []
    arq = next((f for f in arqs if f.get("primary")), arqs[0])
    url = arq.get("url")
    status, _ = http_status(url, "HEAD")
    if status not in (200, 206):
        status = 0
    mod.update({
        "tipo": "textura", "fonte": "modrinth", "fonteNome": "Modrinth", "slug": slug, "projectId": p["id"],
        "url": f"https://modrinth.com/resourcepack/{slug}",
        "icon": p.get("icon_url"), "versao": v.get("version_number"),
        "arquivo": mod.get("arquivo") or arq.get("filename"), "res": mod.get("res") or "16x",
        "downloadUrl": url if status == 200 else None, "compat": "1.8.9",
        "downloads": p.get("downloads", 0), "arquivoOriginal": arq.get("filename"),
    })
    if status != 200:
        mod["url"] = f"https://modrinth.com/resourcepack/{slug}/versions"
        mod["nota"] = (mod.get("nota") + " " if mod.get("nota") else "") + \
            "O download direto não pôde ser verificado; baixe pela página de versões."
    return mod


PVPRP_UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
            "(KHTML, like Gecko) Chrome/126.0 Safari/537.36")
NOTA_PVPRP = ("Arquivo .zip hospedado no PVPRP; a página do PVPRP pede para visitar o canal do criador "
              "para apoiar o autor.")


def http_text(url, timeout=30):
    req = urllib.request.Request(url, headers={"User-Agent": PVPRP_UA, "Accept-Language": "en-US,en;q=0.9"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return r.read().decode("utf-8", "replace")


def limpar_html(s):
    s = re.sub(r"<script.*?</script>|<style.*?</style>", " ", s or "", flags=re.S | re.I)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def pvprp_download_ok(url, timeout=25):
    for metodo, extra in (("HEAD", {}), ("GET", {"Range": "bytes=0-3"})):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": PVPRP_UA, **extra}, method=metodo)
            with urllib.request.urlopen(req, timeout=timeout) as r:
                if r.status in (200, 206):
                    return True
        except Exception:
            continue
    return False


def enriquecer_pvprp(mod):
    """Textura do PVPRP: lê a página do pack, confere a tag 1.8 e o .zip oficial (downloadUrl)."""
    pid = str(mod["pid"])
    url_pagina = f"https://pvprp.com/pack?p={pid}"
    mod.update({
        "tipo": "textura", "fonte": "pvprp", "fonteNome": "PVPRP", "compat": "1.8.9",
        "url": url_pagina, "icon": f"img/texturas/{pid}.png", "downloadUrl": None,
    })
    try:
        h = http_text(url_pagina)
    except Exception as e:
        print(f"  ! AVISO: página do PVPRP não verificada ({pid}): {e}")
        return mod
    m = re.search(r'title="([\d,]+) total downloads"', h)
    if m:
        mod["downloads"] = int(m.group(1).replace(",", ""))
    j = h.find("class='pack-tags-list'")
    tags_html = h[j:j + 6000] if j >= 0 else ""
    versoes = [v for v, _ in re.findall(r"search\?v=([^'\"&]+)'[^>]*class='pack-tags'>([^<]+)</a>", tags_html)]
    if versoes and "1.8" not in versoes:
        print(f"  ! AVISO: pack {pid} do PVPRP não lista a versão 1.8: {versoes}")
    if "Support the Creator" in h and not mod.get("nota"):
        mod["nota"] = NOTA_PVPRP
    if not mod.get("direto", True):
        return mod
    m = re.search(r'attr\("href",\s*"(assets/packs/[^"]+)"\)', h)
    dl_path = m.group(1).split("?d=")[0] if m else ""
    dl_url = "https://pvprp.com/" + dl_path if dl_path else ""
    if not dl_url.lower().endswith(".zip"):
        print(f"  ! AVISO: pack {pid} do PVPRP não tem .zip pronto ({dl_path or 'sem link'})")
        return mod
    if pvprp_download_ok(dl_url):
        mod["downloadUrl"] = dl_url
        mod["arquivo"] = mod.get("arquivo") or urllib.parse.unquote(dl_path.split("/")[-1])
    else:
        print(f"  ! AVISO: download do PVPRP não verificado: {dl_url}")
    return mod


def enriquecer_cf(mod, dados=None):
    slug = mod["slug"]
    if dados is None:
        dados = http_json(f"https://api.cfwidget.com/minecraft/mc-mods/{slug}")
    files = [f for f in (dados.get("files") or []) if (f.get("name") or "").lower().endswith(".jar")]
    exatos = [f for f in files if "1.8.9" in (f.get("versions") or [])]
    compativeis = [f for f in files if any(v in ("1.8.8", "1.8") for v in (f.get("versions") or []))]
    if exatos:
        escolhido, compat = max(exatos, key=lambda f: f.get("uploaded_at") or ""), "1.8.9"
    elif compativeis:
        escolhido, compat = max(compativeis, key=lambda f: f.get("uploaded_at") or ""), "1.8.x"
    else:
        raise RuntimeError(f"sem arquivo 1.8.x no CurseForge (cfwidget): {slug}")
    fid, nome = escolhido["id"], escolhido["name"]
    url = cdn_cf(fid, nome)
    status, headers = http_status(url, "HEAD")
    if status != 200:
        # Alguns CDNs recusam HEAD; tenta um GET de 1 byte.
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0", "Range": "bytes=0-0"})
        try:
            with urllib.request.urlopen(req, timeout=25) as r:
                status = r.status
        except Exception as e:
            status = getattr(e, "code", 0)
    mod.update({
        "fonte": "curseforge", "fonteNome": "CurseForge", "slug": slug,
        "url": f"https://www.curseforge.com/minecraft/mc-mods/{slug}",
        "icon": dados.get("thumbnail"), "versao": mod.get("versao") or escolhido.get("version"), "arquivo": nome,
        "display": escolhido.get("display"), "fileId": fid, "compat": compat,
        "downloadUrl": url if status == 200 else None,
    })
    if status != 200:
        mod["url"] = f"https://www.curseforge.com/minecraft/mc-mods/{slug}/files/{fid}"
        mod["fonte"] = "cf-pagina"
        mod["fonteNome"] = "CurseForge"
        mod.setdefault("nota", "O download direto não pôde ser verificado; baixe pela página do arquivo.")
    elif compat != "1.8.9":
        base = f"Build {mod.get('versao')} para Minecraft {compat} — compatível com 1.8.9 na prática, mas não é um build 1.8.9 oficial."
        mod["nota"] = (mod.get("nota") + " " + base) if mod.get("nota") else base
    if not mod.get("nota") and compat == "1.8.9":
        pass
    return mod


def enriquecer_github(mod):
    repo = mod.get("repo")
    mod.setdefault("fonteNome", "GitHub")
    if repo:
        mod.setdefault("url", repo)
    if mod.get("downloadUrl"):
        status, _ = http_status(mod["downloadUrl"], "HEAD")
        if status != 200:
            print(f"  ! AVISO: download GitHub não verificado ({status}): {mod['downloadUrl']}")
    return mod


def enriquecer_pagina(mod):
    if mod["fonte"] == "cf-pagina":
        mod.setdefault("fonteNome", "CurseForge")
        if not mod.get("versao"):
            try:
                d = http_json(f"https://api.cfwidget.com/minecraft/mc-mods/{mod['url'].split('/mc-mods/')[1].split('/')[0]}")
                mod["icon"] = d.get("thumbnail")
            except Exception:
                pass
    elif mod["fonte"] == "oficial":
        mod.setdefault("fonteNome", "Site oficial")
    elif mod["fonte"] == "busca":
        q = urllib.parse.quote(mod["busca"])
        mod["url"] = ("https://www.curseforge.com/minecraft/search?class=mc-mods&version=1.8.9&search=" + q)
        mod["fonteNome"] = "CurseForge (busca)"
        mod.setdefault("compat", "1.8.9")
        mod.setdefault("nota", "A página de busca já vem filtrada para 1.8.9; escolha o arquivo 1.8.9 do mod.")
    return mod


def enriquecer_release(mod):
    """Textura hospedada no GitHub Releases do próprio site (arquivo conferido no upload)."""
    arquivo = mod.get("arquivo") or f"{mod['id']}.zip"
    mod.update({
        "tipo": "textura", "fonte": "release", "fonteNome": "GitHub Releases", "compat": "1.8.9",
        "url": RELEASE_PAGINA, "icon": f"img/texturas/{mod['id']}.png",
        "arquivo": arquivo, "downloadUrl": f"{RELEASE_BASE}/{arquivo}", "downloads": 0,
    })
    status, _ = http_status(mod["downloadUrl"], "HEAD")
    if status != 200:
        print(f"  ! AVISO: download do GitHub Releases não verificado ({status}): {mod['downloadUrl']}")
    return mod


def main():
    saida = []
    erros = []
    total_texturas = len(TEXTURAS) + len(TEXTURAS_PVPRP) + len(TEXTURAS_PACKSMC) + len(TEXTURAS_RELEASE)
    for i, base in enumerate(MODS + TEXTURAS + TEXTURAS_PVPRP + TEXTURAS_PACKSMC + TEXTURAS_RELEASE, 1):
        mod = dict(base)
        mod.setdefault("tipo", "mod")
        mod.setdefault("nota", "")
        mod.setdefault("papel", "principal")
        mod.setdefault("compat", "1.8.9")
        mod.setdefault("deps", [])
        mod.setdefault("downloadUrl", None)
        try:
            fonte = mod["fonte"]
            if fonte == "mr":
                enriquecer_mr(mod)
            elif fonte == "rp":
                enriquecer_rp(mod)
            elif fonte == "pvprp":
                enriquecer_pvprp(mod)
            elif fonte == "cf":
                enriquecer_cf(mod)
            elif fonte == "github":
                enriquecer_github(mod)
            elif fonte == "release":
                enriquecer_release(mod)
            else:
                enriquecer_pagina(mod)
        except Exception as e:
            erros.append((mod["id"], repr(e)))
            print(f"[{i:02}] ERRO {mod['id']}: {e}")
            mod["fonteNome"] = mod.get("fonteNome") or mod["fonte"]
            mod.setdefault("url", "")
        up = RELEASE_UPGRADE.get(mod["id"])
        if up:
            mod.update(up)
        saida.append(mod)
        direto = "direto" if mod.get("downloadUrl") else "página"
        print(f"[{i:02}] {mod['id']:24} {mod['fonte']:10} {mod.get('compat',''):6} {direto:7} v={mod.get('versao','')} | {mod.get('arquivo','')}")
        time.sleep(0.05)

    meta = {
        "nome": "NOVA",
        "versao": "1.8.9",
        "edicao": "Forge",
        "geradoEm": date.today().isoformat(),
        "total": len(saida),
        "totalMods": len(MODS),
        "totalTexturas": total_texturas,
        "categorias": CATEGORIAS,
        "forge": {
            "versao": "1.8.9",
            "url": "https://files.minecraftforge.net/net/minecraftforge/forge/index_1.8.9.html",
            "recomendado": "14.23.5.2859 / 2860",
        },
        "pastaMods": r"%APPDATA%\.minecraft\mods",
        "pastaResourcepacks": r"%APPDATA%\.minecraft\resourcepacks",
        "texturasFonte": "https://minecraft.pl/pt-br/texturas-pvp/1-8-9",
        "texturasFontePvprp": "https://pvprp.com/",
        "texturasFontePacksmc": "https://packsmc.com/texture-packs/1-8-9",
        "texturasFonteRelease": RELEASE_PAGINA,
    }
    dados = {"meta": meta, "mods": saida}
    SAIDA.parent.mkdir(parents=True, exist_ok=True)
    SAIDA.write_text("// Gerado automaticamente por ferramentas/gerar_dados.py — não edite à mão.\n"
                     "window.CATALOGO = " + json.dumps(dados, ensure_ascii=False, indent=2) + ";\n", encoding="utf-8")
    diretos = sum(1 for m in saida if m.get("downloadUrl"))
    print(f"\nOK: {len(saida)} itens ({len(MODS)} mods + {total_texturas} texturas) | {diretos} com download direto | {len(saida) - diretos} abrem página | erros: {len(erros)}")
    print("Arquivo:", SAIDA)


if __name__ == "__main__":
    main()
