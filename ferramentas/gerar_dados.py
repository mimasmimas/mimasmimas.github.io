#!/usr/bin/env python3
"""Gera site-189/js/dados.js com o catálogo de mods 1.8.9.

Fontes:
  - Modrinth (API pública, sem chave): ícone, versão 1.8.9 Forge e URL de download.
  - CurseForge via cfwidget.com (API pública): ícone, arquivo 1.8.9 e URL direta do CDN.
  - GitHub Releases / páginas oficiais: links fixos.
  - PVPRP (páginas públicas dos packs): texturas 8x/16x/32x, .zip oficial e downloads.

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
    {"id": "texturas", "nome": "Texturas PvP", "descricao": "Pacotes de textura 8x, 16x e 32x para PvP, Bedwars e Skywars.",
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
         desc="HUD personalizável com FPS, CPS, keystrokes, armadura, poções, coordenadas, ping e muito mais — tudo em um mod só.",
         tags=["HUD", "FPS", "CPS"]),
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
    dict(id="armorstatushud", nome="ArmorStatusHUD", cat="pvp", fonte="cf", slug="armorstatushud", papel="principal",
         desc="Mostra a durabilidade da armadura e dos itens segurados na tela.",
         tags=["Armadura", "HUD"], deps=["bspkrscore"]),
    dict(id="statuseffecthud", nome="StatusEffectHUD", cat="pvp", fonte="cf", slug="statuseffecthud", papel="principal",
         desc="Exibe os efeitos de poção ativos com o tempo restante ao lado da tela.",
         tags=["Poções", "HUD"], deps=["bspkrscore"]),
    dict(id="directionhud", nome="DirectionHUD", cat="pvp", fonte="cf", slug="directionhud", papel="principal",
         desc="Bússola na tela mostrando a direção para onde você está olhando (N, S, L, O).",
         tags=["Bússola", "HUD"], deps=["bspkrscore"]),
    dict(id="bspkrscore", nome="bspkrsCore", cat="pvp", fonte="cf", slug="bspkrscore", papel="dependencia",
         desc="Biblioteca necessária para o funcionamento do ArmorStatusHUD, StatusEffectHUD e DirectionHUD.",
         tags=["Dependência"]),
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
    dict(id="custom-crosshair-mod", nome="Custom Crosshair Mod", cat="pvp", fonte="mr", slug="custom-crosshair-mod", papel="alternativa",
         desc="Personalize a mira: tamanho, cor (incluindo arco-íris), formato, mira dinâmica ao usar arco ou espada, cor adaptativa e até desenhar a sua própria mira (tecla padrão: acento grave).",
         tags=["Crosshair", "HUD"], nota="Projeto diferente do Custom Crosshair (realRobotix) e do PolyCrosshair — escolha apenas um mod de mira. O RAR traz a versão 0.5.1; o Modrinth já tem a 1.5.1 para 1.8.9."),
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
    dict(id="bedwar-mod", nome="BedWar Mod", cat="hypixel", fonte="mr", slug="bedwar-mod", papel="principal",
         desc="Mod completo para Bedwars no Hypixel: estatísticas suas e dos outros, HUDs de recursos, timers e overlays de jogo.",
         tags=["Bedwars", "Stats", "HUD"]),
    dict(id="bedwars-mod", nome="Bedwars Mod", cat="hypixel", fonte="mr", slug="bedwars-mod", papel="alternativa",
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
    dict(id="hwyla", nome="Hwyla", cat="survival", fonte="cf-pagina", papel="principal",
         url="https://www.curseforge.com/minecraft/mc-mods/hwyla/files?version=1.8.9", compat="1.8.9",
         desc="Mostra o que você está olhando: nome do bloco, mod de origem, ferramenta necessária e informações do bloco.",
         tags=["Info", "Survival"], nota="Baixe o arquivo para 1.8.9 na página de arquivos."),
    dict(id="waila-harvestability", nome="WAILA Harvestability", cat="survival", fonte="cf", slug="waila-harvestability", papel="principal",
         desc="Complemento do Hwyla/Waila que mostra se a ferramenta atual consegue colher o bloco e qual o nível de mineração.",
         tags=["Info", "Ferramentas"]),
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
         tags=["Áudio", "Imersão"]),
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
        "icon": dados.get("thumbnail"), "versao": escolhido.get("version"), "arquivo": nome,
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


def main():
    saida = []
    erros = []
    total_texturas = len(TEXTURAS) + len(TEXTURAS_PVPRP)
    for i, base in enumerate(MODS + TEXTURAS + TEXTURAS_PVPRP, 1):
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
            else:
                enriquecer_pagina(mod)
        except Exception as e:
            erros.append((mod["id"], repr(e)))
            print(f"[{i:02}] ERRO {mod['id']}: {e}")
            mod["fonteNome"] = mod.get("fonteNome") or mod["fonte"]
            mod.setdefault("url", "")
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
