/* ==========================================================================
   NOVA 1.8.9 — catálogo, filtros, downloads e instalador
   ========================================================================== */
(() => {
  'use strict';

  document.documentElement.classList.add('js');

  const D = window.CATALOGO || { meta: {}, mods: [] };
  const MODS = Array.isArray(D.mods) ? D.mods : [];
  const META = D.meta || {};
  const CATS = Array.isArray(META.categorias) ? META.categorias : [];

  const catPorId = Object.fromEntries(CATS.map((c) => [c.id, c]));
  const modPorId = Object.fromEntries(MODS.map((m) => [m.id, m]));
  const ICONE_CAT = {
    desempenho: 'i-bolt', pvp: 'i-target', hypixel: 'i-swords', survival: 'i-pickaxe', visual: 'i-sparkles', texturas: 'i-palette',
  };

  const $ = (sel, raiz = document) => raiz.querySelector(sel);
  const $$ = (sel, raiz = document) => Array.from(raiz.querySelectorAll(sel));

  const estado = { busca: '', cat: 'todos', ordem: 'destaque', soDireto: false };

  const grade = $('#gradeMods');
  const vazio = $('#vazioMods');
  const contagem = $('#contagemMods');
  const inputBusca = $('#busca');
  const limparBusca = $('#limparBusca');
  const pillsWrap = $('#pillsCategoria');
  const checkDireto = $('#soDireto');
  const selectOrdem = $('#ordenar');
  const btnLimpar = $('#limparFiltros');
  const modal = $('#modalTodos');
  const toasts = $('#toasts');

  // ------------------------------------------------------------------ utils
  const esc = (s) => String(s == null ? '' : s)
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

  const normalizar = (s) => String(s || '')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  const fmtData = (iso) => {
    const m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(String(iso || ''));
    return m ? `${m[3]}/${m[2]}/${m[1]}` : (iso || '');
  };

  const temDownloadDireto = (m) => Boolean(m && (m.downloadUrl || m.fonte === 'modrinth'));

  const ehTextura = (m) => Boolean(m && (m.tipo === 'textura' || m.cat === 'texturas'));
  const ehAlternativa = (m) => Boolean(m && m.papel === 'alternativa');
  const listaDiretos = () => MODS.filter(temDownloadDireto);
  const listaManuais = () => MODS.filter((m) => !temDownloadDireto(m));
  const listaTexturas = () => MODS.filter(ehTextura);
  const listaAlternativas = () => MODS.filter(ehAlternativa);
  // Instalação automática (site, instalador .ps1, analisador e Nova Launcher):
  // só mods recomendados (papel diferente de "alternativa") com download direto + 1 textura sorteada.
  const listaAutoInstalaveis = () => MODS.filter((m) => temDownloadDireto(m) && !ehAlternativa(m));
  const listaModsRecomendados = () => listaAutoInstalaveis().filter((m) => !ehTextura(m));

  const versaoVisivel = (m) => {
    if (ehTextura(m)) return m && m.res ? String(m.res) : '';
    const v = m && m.versao ? String(m.versao) : '';
    if (!v) return '';
    if (['1.8', '1.8.8', '1.8.9'].includes(v)) return '';
    return v.length > 26 ? v.slice(0, 24) + '…' : v;
  };

  // ------------------------------------------------------------------ toasts
  function toast(texto, tipo = 'ok') {
    if (!toasts) return;
    const div = document.createElement('div');
    div.className = 'toast' + (tipo === 'erro' ? ' erro' : '');
    const icone = tipo === 'erro' ? 'i-alert' : 'i-check';
    div.innerHTML = `<svg class="ic"><use href="#${icone}"/></svg><span>${esc(texto)}</span>`;
    toasts.appendChild(div);
    setTimeout(() => { div.classList.add('sai'); setTimeout(() => div.remove(), 300); }, 3600);
  }

  async function copiarTexto(texto) {
    try {
      if (navigator.clipboard && window.isSecureContext) {
        await navigator.clipboard.writeText(texto);
        return true;
      }
    } catch (_) { /* tenta fallback */ }
    try {
      const ta = document.createElement('textarea');
      ta.value = texto;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed'; ta.style.top = '-1000px'; ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      const ok = document.execCommand('copy');
      ta.remove();
      return ok;
    } catch (_) { return false; }
  }

  // ------------------------------------------------------------------ números / textos iniciais
  function preencherEstatisticas() {
    const total = MODS.length;
    const diretos = listaDiretos().length;
    const manuais = total - diretos;
    const texturas = listaTexturas().length;
    const mods = total - texturas;
    const texturasDiretas = listaDiretos().filter(ehTextura).length;
    const modsRecomendados = listaModsRecomendados().length;
    const alternativas = listaAlternativas().length;
    const modsManuais = listaManuais().filter((m) => !ehTextura(m) && !ehAlternativa(m)).length;
    const set = (id, valor) => { const el = document.getElementById(id); if (el) el.textContent = valor; };
    set('statTotal', total); set('statDiretos', diretos); set('statCategorias', CATS.length);
    set('statModsHero', mods); set('statTexturasHero', texturas);
    set('instDiretos', diretos); set('instMods', modsRecomendados); set('instTexturas', 1);
    set('passoMods', modsRecomendados); set('passoTexturas', 1);
    set('modalDiretos', diretos); set('modalMods', modsRecomendados); set('modalTexturas', 1); set('modalManuais', manuais);
    set('modalListaDiretos', diretos); set('modalListaManuais', manuais);
    set('analiseMods', mods); set('analiseTexturas', texturas); set('analiseModsDiretos', modsRecomendados); set('analiseTexturasDiretas', texturasDiretas);
    set('analiseAlternativas', alternativas); set('analiseModsManuais', modsManuais);
    set('rodapeGerado', `Catálogo atualizado em ${fmtData(META.geradoEm)}`);
    set('modalData', fmtData(META.geradoEm));
    set('ano', new Date().getFullYear());
  }

  // ------------------------------------------------------------------ categorias
  function renderCategorias() {
    const wrap = $('#categoriasGrid');
    if (!wrap) return;
    wrap.innerHTML = CATS.map((c) => {
      const qtd = MODS.filter((m) => m.cat === c.id).length;
      const icone = ICONE_CAT[c.id] || 'i-package';
      return `
        <button class="cat-card" type="button" data-cat="${esc(c.id)}" style="--cor:${esc(c.cor)}">
          <span class="cat-topo">
            <span class="cat-icone"><svg class="ic"><use href="#${icone}"/></svg></span>
            <span class="cat-qtd">${qtd} ${c.id === 'texturas' ? 'pacotes' : 'mods'}</span>
          </span>
          <h3>${esc(c.nome)}</h3>
          <p>${esc(c.descricao)}</p>
        </button>`;
    }).join('');

    wrap.addEventListener('click', (e) => {
      const card = e.target.closest('[data-cat]');
      if (!card) return;
      estado.cat = card.dataset.cat;
      estado.busca = '';
      inputBusca.value = '';
      sincronizar();
      const alvo = document.getElementById('mods');
      if (alvo) alvo.scrollIntoView({ behavior: 'smooth', block: 'start' });
    });
  }

  function renderPills() {
    if (!pillsWrap) return;
    const total = MODS.length;
    const itens = [{ id: 'todos', nome: 'Todos', cor: '', qtd: total }].concat(
      CATS.map((c) => ({ id: c.id, nome: c.nome, cor: c.cor, qtd: MODS.filter((m) => m.cat === c.id).length })),
    );
    pillsWrap.innerHTML = itens.map((c) => `
      <button class="pill" type="button" role="tab" data-cat="${esc(c.id)}"
        aria-selected="${estado.cat === c.id}" style="${c.cor ? `--cor:${esc(c.cor)}` : ''}">
        ${esc(c.nome)}<small>${c.qtd}</small>
      </button>`).join('');
  }

  // ------------------------------------------------------------------ filtro / ordenação
  function filtrar() {
    const termos = normalizar(estado.busca).split(/\s+/).filter(Boolean);
    let lista = MODS.filter((m) => {
      if (estado.cat !== 'todos' && m.cat !== estado.cat) return false;
      if (estado.soDireto && !temDownloadDireto(m)) return false;
      if (!termos.length) return true;
      const alvo = normalizar([
        m.nome, m.desc, (m.tags || []).join(' '), m.fonteNome, m.id, m.nota, m.compat, m.autor,
      ].join(' '));
      return termos.every((t) => alvo.includes(t));
    });

    if (estado.ordem === 'az') {
      lista = lista.slice().sort((a, b) => a.nome.localeCompare(b.nome, 'pt-BR'));
    } else if (estado.ordem === 'za') {
      lista = lista.slice().sort((a, b) => b.nome.localeCompare(a.nome, 'pt-BR'));
    } else if (estado.ordem === 'categoria') {
      const ordemCat = (id) => { const i = CATS.findIndex((c) => c.id === id); return i < 0 ? 99 : i; };
      lista = lista.slice().sort((a, b) => ordemCat(a.cat) - ordemCat(b.cat) || a.nome.localeCompare(b.nome, 'pt-BR'));
    }
    return lista;
  }

  // ------------------------------------------------------------------ card
  function cartao(mod, indice) {
    const cat = catPorId[mod.cat] || { nome: mod.cat || 'Mod', cor: '#b6f34a' };
    const cor = cat.cor || '#b6f34a';
    const direto = temDownloadDireto(mod);
    const letra = esc((mod.nome || '?').trim().charAt(0).toUpperCase());
    const badges = [`<span class="badge badge-cat">${esc(cat.nome)}</span>`];
    if (mod.papel === 'alternativa') badges.push('<span class="badge badge-alt">Alternativa</span>');
    if (mod.papel === 'dependencia') badges.push('<span class="badge badge-dep">Dependência</span>');
    if (mod.papel === 'opcional') badges.push('<span class="badge badge-opc">Opcional</span>');
    badges.push(direto
      ? '<span class="badge badge-direto">Download direto</span>'
      : '<span class="badge badge-pagina">Abre página para baixar</span>');

    const tagsLista = (mod.tags || []).slice();
    if (mod.autor) tagsLista.unshift(`por ${mod.autor}`);
    const tags = tagsLista.map((t) => `<span class="tag">${esc(t)}</span>`).join('');

    let notas = '';
    if (Array.isArray(mod.deps) && mod.deps.length) {
      const deps = mod.deps.map((id) => {
        const d = modPorId[id];
        const nome = d ? d.nome : id;
        return `<button type="button" data-buscar="${esc(nome)}">${esc(nome)}</button>`;
      }).join(', ');
      notas += `<div class="mod-nota dep"><svg class="ic"><use href="#i-layers"/></svg><span>Requer: ${deps}.</span></div>`;
    }
    if (mod.nota) {
      notas += `<div class="mod-nota"><svg class="ic"><use href="#i-info"/></svg><span>${esc(mod.nota)}</span></div>`;
    }

    const compat = mod.compat === '1.8.x'
      ? '<span style="color:#fcd34d">1.8.x (compatível)</span>'
      : '1.8.9';
    const versao = versaoVisivel(mod);
    const fonteLinha = `${compat}${versao ? ' · ' + esc(versao) : ''}`;

    const acoes = direto
      ? `<button class="btn btn-primario" type="button" data-baixar="${esc(mod.id)}" title="Baixar ${esc(mod.arquivo || mod.nome)}">
           <svg class="ic"><use href="#i-download"/></svg> Baixar
         </button>
         <a class="btn btn-secundario btn-icone" href="${esc(mod.url)}" target="_blank" rel="noopener noreferrer"
            title="Abrir página (${esc(mod.fonteNome || 'fonte')})" aria-label="Abrir página de ${esc(mod.nome)}">
           <svg class="ic"><use href="#i-external"/></svg>
         </a>`
      : `<a class="btn btn-primario" href="${esc(mod.url)}" target="_blank" rel="noopener noreferrer">
           <svg class="ic"><use href="#i-external"/></svg> Abrir página
         </a>`;

    const icone = mod.icon
      ? `<img src="${esc(mod.icon)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" data-letra="${letra}">`
      : letra;

    const tituloArquivo = mod.arquivo ? `Arquivo: ${mod.arquivo}` : (mod.url || '');

    return `
      <article class="mod-card" style="--cor:${esc(cor)}" data-id="${esc(mod.id)}" title="${esc(tituloArquivo)}">
        <div class="mod-topo">
          <div class="mod-icone" aria-hidden="true">${icone}</div>
          <div class="mod-titulo">
            <h3 class="mod-nome">${esc(mod.nome)}</h3>
            <div class="mod-badges">${badges.join('')}</div>
          </div>
        </div>
        <p class="mod-desc">${esc(mod.desc)}</p>
        ${tags ? `<div class="mod-tags">${tags}</div>` : ''}
        ${notas}
        <div class="mod-rodape">
          <div class="mod-fonte">
            <b>${esc(mod.fonteNome || 'Oficial')}</b>
            <span>${fonteLinha}</span>
          </div>
          <div class="mod-acoes">${acoes}</div>
        </div>
      </article>`;
  }

  function renderGrade() {
    const lista = filtrar();
    if (grade) {
      grade.innerHTML = lista.map((m, i) => cartao(m, i)).join('');
      $$('.mod-card', grade).forEach((card, i) => {
        card.style.animationDelay = `${Math.min(i, 14) * 26}ms`;
      });
      grade.hidden = lista.length === 0;
    }
    if (vazio) vazio.hidden = lista.length !== 0;

    if (contagem) {
      const filtrosAtivos = estado.busca || estado.cat !== 'todos' || estado.soDireto;
      contagem.innerHTML = `Mostrando <b>${lista.length}</b> de <b>${MODS.length}</b> itens` +
        (filtrosAtivos ? ' com os filtros atuais' : ' — todos os mods e texturas do pacote');
    }

    const temFiltro = Boolean(estado.busca || estado.cat !== 'todos' || estado.soDireto || estado.ordem !== 'destaque');
    if (btnLimpar) btnLimpar.hidden = !temFiltro;
    if (limparBusca) limparBusca.hidden = !estado.busca;

    if (pillsWrap) {
      $$('.pill', pillsWrap).forEach((p) => p.setAttribute('aria-selected', String(p.dataset.cat === estado.cat)));
    }
    if (checkDireto) checkDireto.checked = estado.soDireto;
    if (selectOrdem) selectOrdem.value = estado.ordem;
  }

  function sincronizar() {
    if (inputBusca && inputBusca.value !== estado.busca) inputBusca.value = estado.busca;
    renderGrade();
  }

  function limparTudo() {
    estado.busca = ''; estado.cat = 'todos'; estado.ordem = 'destaque'; estado.soDireto = false;
    sincronizar();
  }

  // ------------------------------------------------------------------ downloads
  const cacheModrinth = new Map();

  function dispararDownload(url, arquivo) {
    const a = document.createElement('a');
    a.href = url;
    if (arquivo) a.download = arquivo;
    a.rel = 'noopener';
    a.style.display = 'none';
    document.body.appendChild(a);
    a.click();
    setTimeout(() => a.remove(), 1500);
  }

  async function dispararDownloadTextura(url, arquivo) {
    // O atributo download é ignorado em URLs de outra origem; baixamos como blob para manter o nome limpo.
    try {
      const resp = await fetch(url);
      if (!resp.ok) throw new Error('HTTP ' + resp.status);
      const blob = await resp.blob();
      const objUrl = URL.createObjectURL(blob);
      dispararDownload(objUrl, arquivo);
      setTimeout(() => URL.revokeObjectURL(objUrl), 15000);
    } catch (_) {
      dispararDownload(url, arquivo);
    }
  }

  async function resolverModrinth(mod) {
    const textura = ehTextura(mod);
    const chave = (textura ? 'rp:' : 'mod:') + mod.slug;
    if (cacheModrinth.has(chave)) return cacheModrinth.get(chave);
    const gv = encodeURIComponent(JSON.stringify(['1.8.9']));
    const ld = encodeURIComponent(JSON.stringify([textura ? 'minecraft' : 'forge']));
    const resp = await fetch(
      `https://api.modrinth.com/v2/project/${encodeURIComponent(mod.slug)}/version?game_versions=${gv}&loaders=${ld}`,
      { headers: { Accept: 'application/json' } },
    );
    if (!resp.ok) throw new Error('Modrinth HTTP ' + resp.status);
    const versoes = await resp.json();
    if (!Array.isArray(versoes) || !versoes.length) throw new Error('sem versão 1.8.9');
    versoes.sort((a, b) => String(b.date_published || '').localeCompare(String(a.date_published || '')));
    const v = versoes[0];
    const arquivos = Array.isArray(v.files) ? v.files : [];
    const arq = arquivos.find((f) => f.primary) || arquivos[0];
    if (!arq || !arq.url) throw new Error('arquivo não encontrado');
    const res = {
      url: arq.url,
      arquivo: (textura && mod.arquivo) ? mod.arquivo : arq.filename,
      versao: v.version_number || '',
    };
    cacheModrinth.set(chave, res);
    return res;
  }

  async function baixarMod(id, botao) {
    const mod = modPorId[id];
    if (!mod) return;

    if (botao) botao.classList.add('carregando');
    try {
      if (mod.fonte === 'modrinth' && mod.slug) {
        try {
          const r = await resolverModrinth(mod);
          if (ehTextura(mod)) await dispararDownloadTextura(r.url, r.arquivo);
          else dispararDownload(r.url, r.arquivo);
          toast(`Baixando ${mod.nome}${(!ehTextura(mod) && r.versao) ? ' v' + r.versao : ''}…`);
        } catch (erro) {
          if (mod.downloadUrl) {
            dispararDownload(mod.downloadUrl, mod.arquivo);
            toast(`Baixando ${mod.nome} (versão verificada)…`);
          } else {
            throw erro;
          }
        }
      } else if (mod.downloadUrl) {
        dispararDownload(mod.downloadUrl, mod.arquivo);
        toast(`Baixando ${mod.nome}…`);
      } else if (mod.url) {
        window.open(mod.url, '_blank', 'noopener');
        toast('Abrindo a página oficial…');
      }
    } catch (erro) {
      console.warn('Falha no download:', erro);
      toast(`Não deu para baixar ${mod.nome}. Abrindo a página oficial…`, 'erro');
      if (mod.url) window.open(mod.url, '_blank', 'noopener');
    } finally {
      if (botao) setTimeout(() => botao.classList.remove('carregando'), 700);
    }
  }

  // ------------------------------------------------------------------ instalador .ps1
  const ps = (s) => "'" + String(s == null ? '' : s).replace(/'/g, "''") + "'";

  function gerarPs1() {
    const auto = listaAutoInstalaveis();
    const modsRecomendados = auto.filter((m) => !ehTextura(m));
    const texturasDiretas = auto.filter(ehTextura);
    const texturaSorteada = texturasDiretas[Math.floor(Math.random() * texturasDiretas.length)];
    const manuais = listaManuais();
    const alternativas = listaAlternativas();
    const linhas = [];
    linhas.push('# ============================================================================');
    linhas.push(`# ${META.nome || 'NOVA'} ${META.versao || '1.8.9'} - instalador automatico de mods + 1 textura sorteada`);
    linhas.push(`# Gerado em ${fmtData(META.geradoEm)} pelo site ${META.nome || 'NOVA'} ${META.versao || '1.8.9'}`);
    linhas.push(`# ${modsRecomendados.length} mods recomendados vao para .minecraft\\mods | 1 textura sorteada (entre ${texturasDiretas.length}: 8x, 16x, 32x, 256x e ceu) vai para .minecraft\\resourcepacks`);
    linhas.push(`# Textura sorteada: ${texturaSorteada.nome} (${texturaSorteada.arquivo})`);
    linhas.push(`# ${manuais.length} itens (mods e texturas) abrem pagina para baixar (lista no final)`);
    linhas.push(`# ${alternativas.length} mods alternativos nao sao instalados automaticamente (lista no final)`);
    linhas.push('# Como usar: abra o Windows PowerShell e rode o comando abaixo (o arquivo fica em Downloads):');
    linhas.push('#   powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\\Downloads\\instalar-mods-nova-1.8.9.ps1"');
    linhas.push('# ============================================================================');
    linhas.push('');
    linhas.push("$ErrorActionPreference = 'Continue'");
    linhas.push("$ProgressPreference = 'SilentlyContinue'");
    linhas.push('try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}');
    linhas.push('');
    linhas.push("$destino = Join-Path $env:APPDATA '.minecraft\\mods'");
    linhas.push("$destinoRp = Join-Path $env:APPDATA '.minecraft\\resourcepacks'");
    linhas.push('if (-not (Test-Path -LiteralPath $destino)) { New-Item -ItemType Directory -Path $destino -Force | Out-Null }');
    linhas.push('if (-not (Test-Path -LiteralPath $destinoRp)) { New-Item -ItemType Directory -Path $destinoRp -Force | Out-Null }');
    linhas.push('');
    // WebClient: o Invoke-WebRequest -OutFile do PowerShell 5.1 falha com "[" e "]" no nome do arquivo.
    linhas.push('function Save-Arquivo([string]$url, [string]$caminho) {');
    linhas.push('  $wc = New-Object System.Net.WebClient');
    linhas.push("  $wc.Headers.Add('User-Agent', 'NOVA-189-Installer/1.0')");
    linhas.push('  try { $wc.DownloadFile($url, $caminho) } finally { $wc.Dispose() }');
    linhas.push('}');
    linhas.push('');
    linhas.push('Write-Host ""');
    linhas.push(`Write-Host "${(META.nome || 'NOVA')} ${META.versao || '1.8.9'} - instalador de mods + 1 textura sorteada" -ForegroundColor Green`);
    linhas.push('Write-Host "Mods:     $destino"');
    linhas.push('Write-Host "Texturas: $destinoRp"');
    linhas.push('Write-Host ' + ps('Textura sorteada: ' + texturaSorteada.nome) + ' -ForegroundColor Magenta');
    linhas.push('Write-Host ""');
    linhas.push('');
    linhas.push('$itens = @(');
    const itensPs = [];
    modsRecomendados.forEach((m) => {
      const url = m.downloadUrl || '';
      const arquivo = m.arquivo || (m.slug ? m.slug + '.jar' : m.id + '.jar');
      itensPs.push(`  @{ nome = ${ps(m.nome)}; arquivo = ${ps(arquivo)}; url = ${ps(url)}; pasta = 'mods' }`);
    });
    {
      const m = texturaSorteada;
      const url = m.downloadUrl || '';
      const arquivo = m.arquivo || (m.slug ? m.slug + '.zip' : m.id + '.zip');
      itensPs.push(`  @{ nome = ${ps(m.nome)}; arquivo = ${ps(arquivo)}; url = ${ps(url)}; pasta = 'resourcepacks' }`);
    }
    linhas.push(itensPs.join(',\r\n'));
    linhas.push(')');
    linhas.push('');
    linhas.push('$ok = 0; $pulados = 0; $falhas = @()');
    linhas.push('foreach ($item in $itens) {');
    linhas.push("  $pastaDestino = if ($item.pasta -eq 'resourcepacks') { $destinoRp } else { $destino }");
    linhas.push('  $caminho = Join-Path $pastaDestino $item.arquivo');
    linhas.push('  if (Test-Path -LiteralPath $caminho) {');
    linhas.push('    Write-Host ("[ja existe] " + $item.nome + " -> " + $item.arquivo) -ForegroundColor DarkGray');
    linhas.push('    $pulados++');
    linhas.push('    continue');
    linhas.push('  }');
    linhas.push('  try {');
    linhas.push('    Write-Host ("[baixando]  " + $item.nome + " ...") -ForegroundColor Cyan');
    linhas.push('    Save-Arquivo $item.url $caminho');
    linhas.push("    if ((Get-Item -LiteralPath $caminho).Length -lt 1000) { throw 'arquivo muito pequeno' }");
    linhas.push('    $ok++');
    linhas.push('  } catch {');
    linhas.push('    if (Test-Path -LiteralPath $caminho) { Remove-Item -LiteralPath $caminho -Force -ErrorAction SilentlyContinue }');
    linhas.push('    Write-Host ("[falhou]    " + $item.nome + " - " + $_.Exception.Message) -ForegroundColor Red');
    linhas.push('    $falhas += $item');
    linhas.push('  }');
    linhas.push('}');
    linhas.push('');
    linhas.push('Write-Host ""');
    linhas.push('Write-Host ("Concluido: " + $ok + " baixados, " + $pulados + " ja existiam, " + $falhas.Count + " falhas.") -ForegroundColor Green');
    linhas.push('if ($falhas.Count -gt 0) {');
    linhas.push('  Write-Host "Rode o script de novo para tentar baixar os que falharam." -ForegroundColor Yellow');
    linhas.push('  foreach ($f in $falhas) { Write-Host ("  - " + $f.nome + ": " + $f.url) }');
    linhas.push('}');
    linhas.push('');
    linhas.push('$manuais = @(');
    const manuaisPs = manuais.map((m) => `  @{ nome = ${ps(m.nome)}; url = ${ps(m.url || '')} }`);
    linhas.push(manuaisPs.join(',\r\n'));
    linhas.push(')');
    linhas.push('Write-Host ""');
    linhas.push('Write-Host "Baixe manualmente estes itens (mods e texturas; abrem a pagina indicada):" -ForegroundColor Yellow');
    linhas.push('foreach ($m in $manuais) { Write-Host ("  - " + $m.nome + ": " + $m.url) }');
    linhas.push('');
    linhas.push('$alternativas = @(');
    const alternativasPs = alternativas.map((m) => `  @{ nome = ${ps(m.nome)}; url = ${ps(m.url || '')} }`);
    linhas.push(alternativasPs.join(',\r\n'));
    linhas.push(')');
    linhas.push('Write-Host ""');
    linhas.push('Write-Host "Mods alternativos (nao instalados automaticamente; baixe um a um no site se quiser):" -ForegroundColor Yellow');
    linhas.push('foreach ($a in $alternativas) { Write-Host ("  - " + $a.nome + ": " + $a.url) }');
    linhas.push('');
    linhas.push('Write-Host ""');
    linhas.push('Write-Host "Pronto! Abra o perfil Forge 1.8.9 no launcher. Pressione Enter para sair."');
    linhas.push('[void](Read-Host)');
    linhas.push('');
    return { texto: '\uFEFF' + linhas.join('\r\n'), textura: texturaSorteada, mods: modsRecomendados.length };
  }

  function baixarInstalador() {
    const { texto, textura, mods } = gerarPs1();
    const blob = new Blob([texto], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    dispararDownload(url, 'instalar-mods-nova-1.8.9.ps1');
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    toast(`Instalador gerado: ${mods} mods recomendados + textura ${textura.nome} (sorteada)`);
  }

  const COMANDO_PS1 = 'powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\\Downloads\\instalar-mods-nova-1.8.9.ps1"';

  // ------------------------------------------------------------------ análise do PC (.ps1)
  const RESOLUCAO_RE = /(?<![0-9])(?:8|16|32|64|128|256|512)x(?![0-9a-z])/gi;

  const normalizarChave = (s) => normalizar(s)
    .replace(/\[[^\]]*\]/g, ' ')
    .replace(RESOLUCAO_RE, ' ')
    .replace(/[^a-z0-9]/g, '');

  const chaveDoArquivoDeMod = (m) => {
    if (!m || !m.arquivo) return '';
    let base = String(m.arquivo).replace(/\.(jar|zip)$/i, '');
    base = base.replace(/\[[^\]]*\]/g, ' ').replace(RESOLUCAO_RE, ' ');
    base = normalizar(base).replace(/^\d+(?:[._]\d+)+[._\-]*/, '');
    const tokens = base.match(/[a-z0-9]+/g) || [];
    let chave = '';
    for (const tk of tokens) {
      if (/^[a-z]+$/.test(tk)) chave += tk; else break;
    }
    return chave || normalizarChave(base);
  };

  // Chaves dos mods que abrem página (sem arquivo no catálogo) e apelidos de nomes alternativos.
  const CHAVES_MOD = {
    optifine: ['optifine'], fastcraft: ['fastcraft'], memoryfix: ['memoryfix'], hitdelayfix: ['hitdelayfix'],
    torohealth: ['torohealth'], pingtag: ['pingtag'], 'powns-coords-hud': ['powns'], oldanimationsmod: ['oldanimations'],
    nickhider: ['nickhider'], blockoverlay: ['blockoverlay'], notenoughitems: ['notenoughitems'], waila: ['waila'],
    betterdrop: ['betterdrop'], fastrecraft: ['fastrecraft'], 'fyus-waypoints': ['fyus'], 'sound-filters': ['soundfilters'],
    '5zig': ['5zig'], fastchat: ['fastchat'],
  };
  const CHAVES_EXTRAS = {
    statsify: ['statsify'], texfix: ['texfix'], voxelmap: ['voxelmap'],
    minecraftcapes: ['minecraftcapes'], ctjs: ['chattriggers'], tcpnodelaymod: ['tcpnodelay'],
    'autogg-reimagined': ['autogg'],
  };
  const CHAVES_OVERRIDE = {
    'schematica-reloaded': ['schematicamc', 'schematicareloaded'],
  };

  const chavesDoMod = (m) => {
    if (CHAVES_MOD[m.id]) return CHAVES_MOD[m.id].slice();
    if (CHAVES_OVERRIDE[m.id]) return CHAVES_OVERRIDE[m.id].slice();
    const lista = [];
    const base = chaveDoArquivoDeMod(m);
    if (base) lista.push(base);
    (CHAVES_EXTRAS[m.id] || []).forEach((k) => { if (!lista.includes(k)) lista.push(k); });
    return lista;
  };

  const chaveDaTextura = (t) => {
    const nome = t.arquivo || (t.nome + '.zip');
    return normalizarChave(String(nome).replace(/\.(zip|jar)$/i, ''));
  };

  const ordemCategoria = (id) => { const i = CATS.findIndex((c) => c.id === id); return i < 0 ? 99 : i; };

  function gerarAnalisePs1() {
    const mods = MODS.filter((m) => !ehTextura(m)).slice()
      .sort((a, b) => ordemCategoria(a.cat) - ordemCategoria(b.cat));
    const texturas = listaTexturas();
    const modsRecomendados = mods.filter((m) => temDownloadDireto(m) && !ehAlternativa(m));
    const alternativas = mods.filter(ehAlternativa);
    const linhas = [];
    linhas.push('# ============================================================================');
    linhas.push(`# ${META.nome || 'NOVA'} ${META.versao || '1.8.9'} - analisador do PC e instalador dos mods recomendados`);
    linhas.push(`# Gerado em ${fmtData(META.geradoEm)} pelo site ${META.nome || 'NOVA'} ${META.versao || '1.8.9'}`);
    linhas.push(`# Le o PC localmente e mostra os nomes dos ${mods.length} mods do site (instalados x faltando).`);
    linhas.push(`# Se voce responder S, baixa os mods recomendados que faltam (${modsRecomendados.length} com download direto) + 1 textura aleatoria.`);
    linhas.push(`# Os ${alternativas.length} mods alternativos nao sao instalados automaticamente.`);
    linhas.push('# Nada e enviado para a internet; a rede so e usada se voce responder S.');
    linhas.push('# Como usar: abra o Windows PowerShell e rode o comando abaixo (o arquivo fica em Downloads):');
    linhas.push('#   powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\\Downloads\\analisar-pc-nova-1.8.9.ps1"');
    linhas.push('# ============================================================================');
    linhas.push('');

    const linhasMods = mods.map((m) => {
      const direto = temDownloadDireto(m);
      const url = direto ? (m.downloadUrl || '') : (m.url || '');
      const arquivo = direto ? (m.arquivo || (m.slug ? m.slug + '.jar' : m.id + '.jar')) : '';
      const chaves = chavesDoMod(m);
      const deps = Array.isArray(m.deps) ? m.deps : [];
      return `  @{ id = ${ps(m.id)}; nome = ${ps(m.nome)}; cat = ${ps(m.cat)}; papel = ${ps(m.papel || 'principal')}; direto = ${direto ? '$true' : '$false'}; chaves = @(${chaves.map(ps).join(', ')}); arquivo = ${ps(arquivo)}; url = ${ps(url)}; deps = @(${deps.map(ps).join(', ')}) }`;
    });
    const linhasTex = texturas.map((t) => {
      const direto = temDownloadDireto(t);
      const url = direto ? (t.downloadUrl || '') : (t.url || '');
      const arquivo = direto ? (t.arquivo || (t.slug ? t.slug + '.zip' : t.id + '.zip')) : '';
      return `  @{ nome = ${ps(t.nome)}; chaves = @(${ps(chaveDaTextura(t))}); direto = ${direto ? '$true' : '$false'}; arquivo = ${ps(arquivo)}; url = ${ps(url)}; fonte = ${ps(t.fonteNome || '')}; res = ${ps(t.res || '')} }`;
    });

    const corpo = String.raw`$ErrorActionPreference = 'Continue'
$ProgressPreference = 'SilentlyContinue'
try { [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12 } catch {}

$mcDir = Join-Path $env:APPDATA '.minecraft'
$modsDir = Join-Path $mcDir 'mods'
$rpDir = Join-Path $mcDir 'resourcepacks'

$nomesCat = @{
  desempenho = 'Desempenho'
  pvp = 'PvP & HUD'
  hypixel = 'Bedwars & Skywars'
  survival = 'Survival & QoL'
  visual = 'Visual & Audio'
}

function Write-Titulo([string]$texto) {
  Write-Host ""
  Write-Host ("=" * 64) -ForegroundColor DarkGray
  Write-Host ("  " + $texto) -ForegroundColor Cyan
  Write-Host ("=" * 64) -ForegroundColor DarkGray
}

function Write-Secao([string]$texto) {
  Write-Host ""
  Write-Host ("[" + $texto + "]") -ForegroundColor Green
}

function Save-Arquivo([string]$url, [string]$caminho) {
  $wc = New-Object System.Net.WebClient
  $wc.Headers.Add('User-Agent', 'NOVA-189-Analise/1.0')
  try { $wc.DownloadFile($url, $caminho) } finally { $wc.Dispose() }
}

function Get-CimSeguro([string]$classe) {
  try { return @(Get-CimInstance -ClassName $classe -ErrorAction Stop) } catch { }
  try { return @(Get-WmiObject -Class $classe -ErrorAction Stop) } catch { }
  return @()
}

$script:Sep = [string][char]0x00A7

function Get-Chave([string]$texto) {
  if ([string]::IsNullOrWhiteSpace($texto)) { return '' }
  $t = $texto.ToLowerInvariant()
  $t = [regex]::Replace($t, [regex]::Escape($script:Sep) + '.', ' ')
  $t = [regex]::Replace($t, '^\d+(?:[._]\d+)+[._\-]*', '')
  $t = [regex]::Replace($t, '\[[^\]]*\]', ' ')
  $t = [regex]::Replace($t, '(?<![0-9])(?:8|16|32|64|128|256|512)x(?![0-9a-z])', ' ')
  $t = [regex]::Replace($t, '[^a-z0-9]', '')
  return $t
}

function Find-Match($itens, [string]$arquivo) {
  $n = Get-Chave ([System.IO.Path]::GetFileNameWithoutExtension($arquivo))
  if (-not $n) { return $null }
  $melhor = $null
  $melhorScore = 0
  foreach ($item in $itens) {
    foreach ($k in @($item.chaves)) {
      $k = [string]$k
      if (-not $k) { continue }
      $score = 0
      if ($n -eq $k) { $score = 1000 + $k.Length }
      elseif ($k.Length -ge 3 -and $n.StartsWith($k)) { $score = 200 + $k.Length }
      elseif ($k.Length -ge 8 -and $k.StartsWith($n)) { $score = 100 + $n.Length }
      if ($score -gt $melhorScore) { $melhorScore = $score; $melhor = $item }
    }
  }
  return $melhor
}

Write-Titulo "NOVA 1.8.9 - ANALISE DO SEU PC"

Write-Secao "1/4 Computador"
$os = @(Get-CimSeguro 'Win32_OperatingSystem') | Select-Object -First 1
$cpu = @(Get-CimSeguro 'Win32_Processor') | Select-Object -First 1
$gpus = @(Get-CimSeguro 'Win32_VideoController')

$sistema = 'Windows'
$ramGB = 0
if ($os) {
  $sistema = ([string]$os.Caption).Trim()
  if ($os.OSArchitecture) { $sistema = $sistema + ' (' + [string]$os.OSArchitecture + ')' }
  try { $ramGB = [math]::Round(([double]$os.TotalVisibleMemorySize / 1048576), 1) } catch { $ramGB = 0 }
}
Write-Host ("  Sistema:  " + $sistema)
if ($ramGB -gt 0) { Write-Host ("  RAM:      " + $ramGB + " GB") } else { Write-Host "  RAM:      nao foi possivel ler" }
if ($cpu -and $cpu.Name) { Write-Host ("  CPU:      " + ([string]$cpu.Name).Trim()) } else { Write-Host "  CPU:      nao foi possivel ler" }
$nomesGpu = @()
foreach ($g in $gpus) { if ($g.Name) { $nomesGpu += ([string]$g.Name).Trim() } }
if ($nomesGpu.Count -gt 0) { Write-Host ("  GPU:      " + ($nomesGpu -join ', ')) } else { Write-Host "  GPU:      nao foi possivel ler" }

$javaExe = $null
$cmdJava = Get-Command java -ErrorAction SilentlyContinue
if ($cmdJava) { $javaExe = $cmdJava.Source }
if (-not $javaExe) {
  $bases = @()
  if ($env:ProgramFiles) { $bases += (Join-Path $env:ProgramFiles 'Java') }
  $pf86 = [Environment]::GetEnvironmentVariable('ProgramFiles(x86)')
  if ($pf86) { $bases += (Join-Path $pf86 'Java') }
  foreach ($base in $bases) {
    if (-not (Test-Path -LiteralPath $base)) { continue }
    $cands = @(Get-ChildItem -LiteralPath $base -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '^(jre|jdk)1\.8' } | Sort-Object Name -Descending)
    foreach ($c in $cands) {
      $p = Join-Path $c.FullName 'bin\java.exe'
      if (Test-Path -LiteralPath $p) { $javaExe = $p; break }
    }
    if ($javaExe) { break }
  }
}
$javaInfo = ''
$javaOk = $false
if ($javaExe) {
  try {
    $saidaJava = @(& $javaExe -version 2>&1 | ForEach-Object { $_.ToString() })
    if ($saidaJava.Count -gt 0) { $javaInfo = ([string]$saidaJava[0]).Trim() }
    if ($javaInfo -match '1\.8\.') { $javaOk = $true }
  } catch { }
}
if ($javaInfo) {
  $javaTag = ' (recomendado: Java 8)'
  if ($javaOk) { $javaTag = ' (Java 8 - ok)' }
  Write-Host ("  Java:     " + $javaInfo + $javaTag)
} else {
  Write-Host "  Java:     nao encontrado no PATH (instale o Java 8)" -ForegroundColor Yellow
}

Write-Secao "2/4 Minecraft"
$mcExiste = Test-Path -LiteralPath $mcDir
if ($mcExiste) { Write-Host ("  Pasta:    " + $mcDir + " (encontrada)") } else { Write-Host ("  Pasta:    " + $mcDir + " (nao encontrada)") -ForegroundColor Yellow }

$forge = @()
$versionsDir = Join-Path $mcDir 'versions'
if (Test-Path -LiteralPath $versionsDir) {
  $forge = @(Get-ChildItem -LiteralPath $versionsDir -Directory -ErrorAction SilentlyContinue | Where-Object { $_.Name -match '1\.8\.9' -and $_.Name -match 'forge' } | Sort-Object Name)
}
if ($forge.Count -gt 0) {
  $nomesForge = @($forge | ForEach-Object { $_.Name }) -join ', '
  Write-Host ("  Forge:    " + $nomesForge + " (encontrado)") -ForegroundColor Green
} else {
  Write-Host "  Forge:    1.8.9 nao encontrado em .minecraft\versions (instale o Forge 1.8.9)" -ForegroundColor Yellow
}

$arquivosMods = @()
if (Test-Path -LiteralPath $modsDir) {
  $arquivosMods = @(Get-ChildItem -LiteralPath $modsDir -Filter '*.jar' -File -ErrorAction SilentlyContinue | Sort-Object Name)
}
$arquivosRp = @()
if (Test-Path -LiteralPath $rpDir) {
  $arquivosRp = @(Get-ChildItem -LiteralPath $rpDir -Filter '*.zip' -File -ErrorAction SilentlyContinue | Sort-Object Name)
}
Write-Host ("  Arquivos: " + $arquivosMods.Count + " mod(s) .jar em mods | " + $arquivosRp.Count + " textura(s) .zip em resourcepacks")

$instalados = @{}
$outrosMods = @()
foreach ($arq in $arquivosMods) {
  $achado = Find-Match $mods $arq.Name
  if ($achado -and -not $instalados.ContainsKey($achado.nome)) { $instalados[$achado.nome] = $arq.Name } else { $outrosMods += $arq.Name }
}
$texInstaladas = @{}
foreach ($arq in $arquivosRp) {
  $achado = Find-Match $texturas $arq.Name
  if ($achado -and -not $texInstaladas.ContainsKey($achado.nome)) { $texInstaladas[$achado.nome] = $arq.Name }
}

Write-Secao "3/4 Dependencias e dicas"
$problemasDep = 0
foreach ($m in $mods) {
  if (-not $instalados.ContainsKey($m.nome)) { continue }
  foreach ($d in @($m.deps)) {
    $dep = $null
    foreach ($x in $mods) { if ($x.id -eq $d) { $dep = $x; break } }
    if ($dep -and -not $instalados.ContainsKey($dep.nome)) {
      Write-Host ("  [!] " + $m.nome + " precisa de " + $dep.nome + ", que nao esta instalado.") -ForegroundColor Yellow
      $problemasDep++
    }
  }
}
if ($problemasDep -eq 0) { Write-Host "  Dependencias: ok" -ForegroundColor Green }
if ($ramGB -gt 0 -and $ramGB -lt 8) {
  Write-Host ("  Dica: " + $ramGB + " GB de RAM - prefira texturas 8x e aloque 1 a 2 GB para o Minecraft.") -ForegroundColor Cyan
} elseif ($ramGB -ge 16) {
  Write-Host "  Dica: RAM otima - pode usar texturas 16x e 32x e alocar 3 a 4 GB para o Minecraft." -ForegroundColor Cyan
} elseif ($ramGB -ge 8) {
  Write-Host "  Dica: RAM boa para 16x - aloque 2 a 3 GB para o Minecraft; 32x funciona, mas pesa mais." -ForegroundColor Cyan
}
if (-not $javaOk) { Write-Host "  Dica: instale o Java 8 para o Forge 1.8.9 funcionar." -ForegroundColor Yellow }
if ($forge.Count -eq 0) { Write-Host "  Dica: instale o Forge 1.8.9: https://files.minecraftforge.net/net/minecraftforge/forge/index_1.8.9.html" -ForegroundColor Yellow }

Write-Secao "4/4 Mods recomendados pelo site NOVA 1.8.9"
$faltam = @($mods | Where-Object { -not $instalados.ContainsKey($_.nome) })
$faltamRecomendados = @($faltam | Where-Object { $_.papel -ne 'alternativa' })
$faltamAuto = @($faltamRecomendados | Where-Object { $_.direto })
$faltamManuais = @($faltamRecomendados | Where-Object { -not $_.direto })
$faltamAlternativas = @($faltam | Where-Object { $_.papel -eq 'alternativa' })
$jaTenho = $mods.Count - $faltam.Count

Write-Host ""
Write-Host ("  Ja instalados no seu PC (" + $jaTenho + " de " + $mods.Count + "):") -ForegroundColor Green
if ($jaTenho -eq 0) { Write-Host "    (nenhum mod do site instalado ainda)" -ForegroundColor DarkGray }
foreach ($m in $mods) {
  if ($instalados.ContainsKey($m.nome)) { Write-Host ("    [OK] " + $m.nome) -ForegroundColor Green }
}

Write-Host ""
Write-Host ("  Faltando entre os recomendados (" + $faltamRecomendados.Count + " de " + $mods.Count + "):") -ForegroundColor Yellow
$catAtual = ''
foreach ($m in $faltamRecomendados) {
  if ($m.cat -ne $catAtual) {
    $catAtual = $m.cat
    $rotulo = $catAtual
    if ($nomesCat.ContainsKey($catAtual)) { $rotulo = $nomesCat[$catAtual] }
    Write-Host ("    " + $rotulo + ":") -ForegroundColor Cyan
  }
  $tag = 'abre pagina para baixar'
  if ($m.direto) { $tag = 'download direto' }
  if ($m.papel -eq 'dependencia') { $tag = 'dependencia, ' + $tag }
  if ($m.papel -eq 'opcional') { $tag = 'opcional, ' + $tag }
  Write-Host ("      - " + $m.nome + " (" + $tag + ")")
}

if ($faltamAlternativas.Count -gt 0) {
  Write-Host ""
  Write-Host ("  Alternativas que faltam (" + $faltamAlternativas.Count + " de " + $mods.Count + ") - nao sao instaladas automaticamente:") -ForegroundColor Yellow
  $catAtual = ''
  foreach ($m in $faltamAlternativas) {
    if ($m.cat -ne $catAtual) {
      $catAtual = $m.cat
      $rotulo = $catAtual
      if ($nomesCat.ContainsKey($catAtual)) { $rotulo = $nomesCat[$catAtual] }
      Write-Host ("    " + $rotulo + ":") -ForegroundColor Cyan
    }
    $tag = 'abre pagina para baixar'
    if ($m.direto) { $tag = 'download direto' }
    Write-Host ("      - " + $m.nome + " (alternativa, " + $tag + ")")
  }
}

Write-Host ""
Write-Host ("  Texturas instaladas (" + $texInstaladas.Count + " de " + $texturas.Count + "):") -ForegroundColor Green
if ($texInstaladas.Count -eq 0) { Write-Host "    (nenhuma textura do site instalada ainda)" -ForegroundColor DarkGray }
foreach ($t in $texturas) {
  if ($texInstaladas.ContainsKey($t.nome)) { Write-Host ("    [OK] " + $t.nome) -ForegroundColor Green }
}
$texFaltam = $texturas.Count - $texInstaladas.Count
$texManuaisPack = @($texturas | Where-Object { (-not $_.direto) -and $_.fonte -eq 'PacksMC' }).Count
if ($texFaltam -gt 0) { Write-Host ("    Faltam " + $texFaltam + " texturas do site (voce pode baixar 1 textura aleatoria no final; as " + $texManuaisPack + " texturas manuais do PacksMC abrem a pagina do pacote).") -ForegroundColor DarkGray }

Write-Titulo "RESULTADO DA ANALISE"
Write-Host ("  Voce ja tem " + $jaTenho + " dos " + $mods.Count + " mods do site.") -ForegroundColor Green
Write-Host ("  Faltam " + $faltamRecomendados.Count + " mods recomendados: " + $faltamAuto.Count + " com download direto e " + $faltamManuais.Count + " que abrem pagina para baixar.")
if ($faltamAlternativas.Count -gt 0) {
  Write-Host ("  Alternativas que faltam: " + $faltamAlternativas.Count + " (nao sao instaladas automaticamente).") -ForegroundColor DarkGray
}
if ($outrosMods.Count -gt 0) {
  Write-Host ("  Outros .jar na pasta mods (fora do site ou versao repetida): " + $outrosMods.Count) -ForegroundColor DarkGray
  $limite = [Math]::Min($outrosMods.Count, 8)
  for ($i = 0; $i -lt $limite; $i++) { Write-Host ("    - " + $outrosMods[$i]) -ForegroundColor DarkGray }
  if ($outrosMods.Count -gt $limite) { Write-Host "    ..." -ForegroundColor DarkGray }
}

if ($faltamAuto.Count -gt 0) {
  $pergunta = "Deseja instalar agora os " + $faltamAuto.Count + " mods recomendados que faltam + 1 textura aleatoria? (S/N)"
} else {
  $pergunta = "Voce ja tem todos os mods recomendados com download direto. Deseja baixar 1 textura aleatoria para usar? (S/N)"
}
Write-Host ""
Write-Host ($pergunta + " ") -NoNewline -ForegroundColor Cyan
$resposta = ''
try { $resposta = [string](Read-Host) } catch { $resposta = 'N' }

if ($resposta -match '^(?i:s|sim|y|yes)') {
  Write-Host ""
  Write-Host "Instalando os mods recomendados que faltam e 1 textura aleatoria..." -ForegroundColor Cyan
  foreach ($dir in @($mcDir, $modsDir, $rpDir)) {
    if (-not (Test-Path -LiteralPath $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
  }
  $ok = 0; $pulados = 0; $falhas = @()
  foreach ($m in $faltamAuto) {
    $caminho = Join-Path $modsDir $m.arquivo
    if (Test-Path -LiteralPath $caminho) {
      Write-Host ("[ja existe] " + $m.nome + " -> " + $m.arquivo) -ForegroundColor DarkGray
      $pulados++
      continue
    }
    try {
      Write-Host ("[baixando]  " + $m.nome + " ...") -ForegroundColor Cyan
      Save-Arquivo $m.url $caminho
      if ((Get-Item -LiteralPath $caminho).Length -lt 1000) { throw 'arquivo muito pequeno' }
      $ok++
    } catch {
      if (Test-Path -LiteralPath $caminho) { Remove-Item -LiteralPath $caminho -Force -ErrorAction SilentlyContinue }
      Write-Host ("[falhou]    " + $m.nome + " - " + $_.Exception.Message) -ForegroundColor Red
      $falhas += $m
    }
  }
  $texDisponiveis = @($texturas | Where-Object { $_.direto -and -not $texInstaladas.ContainsKey($_.nome) })
  if ($texDisponiveis.Count -eq 0) { $texDisponiveis = @($texturas | Where-Object { $_.direto }) }
  $texSorteada = $texDisponiveis | Get-Random
  if ($texSorteada) {
    $caminhoTex = Join-Path $rpDir $texSorteada.arquivo
    if (Test-Path -LiteralPath $caminhoTex) {
      Write-Host ("[ja existe] textura " + $texSorteada.nome + " -> " + $texSorteada.arquivo) -ForegroundColor DarkGray
      $pulados++
    } else {
      try {
        Write-Host ("[textura]   " + $texSorteada.nome + " (" + $texSorteada.res + ") ...") -ForegroundColor Magenta
        Save-Arquivo $texSorteada.url $caminhoTex
        if ((Get-Item -LiteralPath $caminhoTex).Length -lt 1000) { throw 'arquivo muito pequeno' }
        $ok++
        Write-Host ("[ok] Textura sorteada para voce: " + $texSorteada.nome + " -> " + $caminhoTex) -ForegroundColor Green
      } catch {
        if (Test-Path -LiteralPath $caminhoTex) { Remove-Item -LiteralPath $caminhoTex -Force -ErrorAction SilentlyContinue }
        Write-Host ("[falhou]    textura " + $texSorteada.nome + " - " + $_.Exception.Message) -ForegroundColor Red
        $falhas += $texSorteada
      }
    }
  }
  Write-Host ""
  Write-Host ("Concluido: " + $ok + " baixados, " + $pulados + " ja existiam, " + $falhas.Count + " falhas.") -ForegroundColor Green
  if ($falhas.Count -gt 0) { Write-Host "Rode o analisador de novo para tentar baixar os que falharam." -ForegroundColor Yellow }
  if ($texSorteada) { Write-Host ("Ative a textura " + $texSorteada.nome + " em Opcoes > Pacotes de recursos no jogo.") -ForegroundColor Green }
} else {
  Write-Host ""
  Write-Host "Tudo bem! Nenhum arquivo foi baixado." -ForegroundColor DarkGray
}

if ($faltamManuais.Count -gt 0) {
  Write-Host ""
  Write-Host "Mods recomendados que abrem pagina para baixar manualmente:" -ForegroundColor Yellow
  foreach ($m in $faltamManuais) { Write-Host ("  - " + $m.nome + ": " + $m.url) }
}
if ($faltamAlternativas.Count -gt 0) {
  Write-Host ""
  Write-Host "Alternativas que faltam (nao sao instaladas automaticamente; baixe pelo site se quiser):" -ForegroundColor Yellow
  foreach ($m in $faltamAlternativas) {
    $tag = 'abre pagina para baixar'
    if ($m.direto) { $tag = 'download direto' }
    Write-Host ("  - " + $m.nome + " (alternativa, " + $tag + "): " + $m.url)
  }
}
$texManuais = @($texturas | Where-Object { (-not $_.direto) -and (-not $texInstaladas.ContainsKey($_.nome)) })
if ($texManuais.Count -gt 0) {
  Write-Host ""
  Write-Host "Texturas que abrem pagina para baixar manualmente:" -ForegroundColor Yellow
  foreach ($t in $texManuais) { Write-Host ("  - " + $t.nome + " (" + $t.res + "): " + $t.url) }
}
Write-Host ""
Write-Host "Pronto! Abra o perfil Forge 1.8.9 no launcher. Pressione Enter para sair."
try { [void](Read-Host) } catch { }`;

    linhas.push('$mods = @(');
    linhas.push(linhasMods.join(',\r\n'));
    linhas.push(')');
    linhas.push('');
    linhas.push('$texturas = @(');
    linhas.push(linhasTex.join(',\r\n'));
    linhas.push(')');
    linhas.push('');
    linhas.push(corpo);
    return '\uFEFF' + linhas.join('\r\n').replace(/\r?\n/g, '\r\n');
  }

  function baixarAnalisador() {
    const texto = gerarAnalisePs1();
    const blob = new Blob([texto], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    dispararDownload(url, 'analisar-pc-nova-1.8.9.ps1');
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    toast('Analisador gerado: analisar-pc-nova-1.8.9.ps1');
  }

  const COMANDO_ANALISE_PS1 = 'powershell -NoProfile -ExecutionPolicy Bypass -File "$env:USERPROFILE\\Downloads\\analisar-pc-nova-1.8.9.ps1"';

  // ------------------------------------------------------------------ modal
  function abrirModal() {
    if (!modal) return;
    const manuais = listaManuais();
    const lista = $('#modalListaUrls');
    if (lista) {
      lista.innerHTML = manuais.map((m) => `
        <li><span>${esc(m.nome)}</span><a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer">abrir página ↗</a></li>
      `).join('');
    }
    const listaTex = $('#modalListaTexturas');
    if (listaTex) {
      const texturas = listaTexturas().filter(temDownloadDireto);
      listaTex.innerHTML = texturas.map((m) => `
        <li><span>${esc(m.nome)}</span><a href="${esc(m.url)}" target="_blank" rel="noopener noreferrer">${esc(m.fonteNome || 'Modrinth')} ↗</a></li>
      `).join('');
      listaTex.hidden = texturas.length === 0;
    }
    if (typeof modal.showModal === 'function') {
      if (!modal.open) modal.showModal();
    } else {
      modal.setAttribute('open', '');
    }
  }

  function fecharModal() {
    if (!modal) return;
    if (typeof modal.close === 'function' && modal.open) modal.close();
    else modal.removeAttribute('open');
  }

  // ------------------------------------------------------------------ eventos
  function ligarEventos() {
    // busca
    if (inputBusca) {
      inputBusca.addEventListener('input', () => {
        estado.busca = inputBusca.value;
        renderGrade();
      });
    }
    if (limparBusca) {
      limparBusca.addEventListener('click', () => {
        estado.busca = '';
        inputBusca.value = '';
        inputBusca.focus();
        renderGrade();
      });
    }

    // pills
    if (pillsWrap) {
      pillsWrap.addEventListener('click', (e) => {
        const pill = e.target.closest('.pill');
        if (!pill) return;
        estado.cat = pill.dataset.cat || 'todos';
        renderGrade();
      });
    }

    if (checkDireto) {
      checkDireto.addEventListener('change', () => {
        estado.soDireto = checkDireto.checked;
        renderGrade();
      });
    }
    if (selectOrdem) {
      selectOrdem.addEventListener('change', () => {
        estado.ordem = selectOrdem.value;
        renderGrade();
      });
    }
    if (btnLimpar) btnLimpar.addEventListener('click', limparTudo);
    const btnLimparVazio = $('#limparFiltrosVazio');
    if (btnLimparVazio) btnLimparVazio.addEventListener('click', limparTudo);

    // grid: baixar, buscar dependência, fallback de ícone
    if (grade) {
      grade.addEventListener('click', (e) => {
        const btn = e.target.closest('[data-baixar]');
        if (btn) { baixarMod(btn.dataset.baixar, btn); return; }
        const dep = e.target.closest('[data-buscar]');
        if (dep) {
          estado.busca = dep.dataset.buscar || '';
          estado.cat = 'todos';
          estado.soDireto = false;
          inputBusca.value = estado.busca;
          sincronizar();
          const alvo = document.getElementById('mods');
          if (alvo) alvo.scrollIntoView({ behavior: 'smooth', block: 'start' });
        }
      });
      // erro de carregamento de imagem não borbulha: usa captura
      grade.addEventListener('error', (e) => {
        const img = e.target;
        if (img && img.tagName === 'IMG' && img.dataset.letra) {
          img.parentElement.textContent = img.dataset.letra;
        }
      }, true);
    }

    // modal
    $$('[data-abrir-todos]').forEach((b) => b.addEventListener('click', abrirModal));
    $$('[data-fechar-modal]').forEach((b) => b.addEventListener('click', fecharModal));
    if (modal) {
      modal.addEventListener('click', (e) => { if (e.target === modal) fecharModal(); });
    }
    const btnPs1 = $('#btnBaixarPs1');
    if (btnPs1) btnPs1.addEventListener('click', baixarInstalador);
    const btnCmd = $('#btnCopiarComando');
    if (btnCmd) {
      btnCmd.addEventListener('click', async () => {
        const ok = await copiarTexto(COMANDO_PS1);
        toast(ok ? 'Comando copiado!' : 'Não deu para copiar. Selecione o comando manualmente.', ok ? 'ok' : 'erro');
      });
    }

    // análise do PC
    $$('[data-baixar-analise]').forEach((b) => b.addEventListener('click', baixarAnalisador));
    const btnCmdAnalise = $('#btnCopiarComandoAnalise');
    if (btnCmdAnalise) {
      btnCmdAnalise.addEventListener('click', async () => {
        const ok = await copiarTexto(COMANDO_ANALISE_PS1);
        toast(ok ? 'Comando da análise copiado!' : 'Não deu para copiar. Selecione o comando manualmente.', ok ? 'ok' : 'erro');
      });
    }

    // copiar caminho / textos
    $$('[data-copiar]').forEach((b) => {
      b.addEventListener('click', async () => {
        const ok = await copiarTexto(b.dataset.copiar || '');
        const span = b.querySelector('span');
        const anterior = span ? span.textContent : '';
        if (span) span.textContent = ok ? 'Copiado!' : 'Falhou';
        b.classList.toggle('copiado', ok);
        setTimeout(() => { if (span) span.textContent = anterior; b.classList.remove('copiado'); }, 1600);
      });
    });

    // menu mobile
    const navToggle = $('#navToggle');
    const nav = $('#nav');
    if (navToggle && nav) {
      const fecharNav = () => { nav.classList.remove('aberto'); navToggle.setAttribute('aria-expanded', 'false'); };
      navToggle.addEventListener('click', () => {
        const aberto = nav.classList.toggle('aberto');
        navToggle.setAttribute('aria-expanded', String(aberto));
      });
      nav.addEventListener('click', (e) => { if (e.target.closest('a, button')) fecharNav(); });
      document.addEventListener('keydown', (e) => { if (e.key === 'Escape') fecharNav(); });
      document.addEventListener('click', (e) => {
        if (!nav.classList.contains('aberto')) return;
        if (e.target.closest('#nav') || e.target.closest('#navToggle')) return;
        fecharNav();
      });
    }

    // header ao rolar
    const topo = $('#topo');
    const aoRolar = () => { if (topo) topo.classList.toggle('rolado', window.scrollY > 12); };
    aoRolar();
    window.addEventListener('scroll', aoRolar, { passive: true });
  }

  // ------------------------------------------------------------------ revelar ao rolar
  function ligarRevelar() {
    const alvos = $$('.revelar');
    if (!alvos.length) return;
    if (!('IntersectionObserver' in window) || window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
      alvos.forEach((el) => el.classList.add('visivel'));
      return;
    }
    const obs = new IntersectionObserver((entradas) => {
      entradas.forEach((entrada) => {
        if (entrada.isIntersecting) {
          entrada.target.classList.add('visivel');
          obs.unobserve(entrada.target);
        }
      });
    }, { rootMargin: '0px 0px -8% 0px', threshold: 0.06 });
    alvos.forEach((el) => obs.observe(el));
  }

  // ------------------------------------------------------------------ init
  function iniciar() {
    preencherEstatisticas();
    renderCategorias();
    renderPills();
    renderGrade();
    ligarEventos();
    ligarRevelar();
  }

  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', iniciar);
  else iniciar();
})();
