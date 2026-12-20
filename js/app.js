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
  const listaDiretos = () => MODS.filter(temDownloadDireto);
  const listaManuais = () => MODS.filter((m) => !temDownloadDireto(m));
  const listaTexturas = () => MODS.filter(ehTextura);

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
    const modsDiretos = listaDiretos().filter((m) => !ehTextura(m)).length;
    const texturasDiretas = listaDiretos().filter(ehTextura).length;
    const set = (id, valor) => { const el = document.getElementById(id); if (el) el.textContent = valor; };
    set('statTotal', total); set('statDiretos', diretos); set('statCategorias', CATS.length);
    set('statModsHero', mods); set('statTexturasHero', texturas);
    set('instDiretos', diretos); set('instMods', modsDiretos); set('instTexturas', texturasDiretas);
    set('passoMods', modsDiretos); set('passoTexturas', texturasDiretas);
    set('modalDiretos', diretos); set('modalMods', modsDiretos); set('modalTexturas', texturasDiretas); set('modalManuais', manuais);
    set('modalListaDiretos', diretos); set('modalListaManuais', manuais);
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
    const diretos = listaDiretos();
    const modsDiretos = diretos.filter((m) => !ehTextura(m));
    const texturas = diretos.filter(ehTextura);
    const manuais = listaManuais();
    const linhas = [];
    linhas.push('# ============================================================================');
    linhas.push(`# ${META.nome || 'NOVA'} ${META.versao || '1.8.9'} - instalador automatico de mods e texturas`);
    linhas.push(`# Gerado em ${fmtData(META.geradoEm)} pelo site ${META.nome || 'NOVA'} ${META.versao || '1.8.9'}`);
    linhas.push(`# ${modsDiretos.length} mods vao para .minecraft\\mods | ${texturas.length} texturas (8x, 16x e 32x) vao para .minecraft\\resourcepacks`);
    linhas.push(`# ${manuais.length} itens (mods e texturas) abrem pagina para baixar (lista no final)`);
    linhas.push('# Como usar: clique com o botao direito neste arquivo > Executar com PowerShell');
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
    linhas.push('Write-Host ""');
    linhas.push(`Write-Host "${(META.nome || 'NOVA')} ${META.versao || '1.8.9'} - instalador de mods e texturas" -ForegroundColor Green`);
    linhas.push('Write-Host "Mods:     $destino"');
    linhas.push('Write-Host "Texturas: $destinoRp"');
    linhas.push('Write-Host ""');
    linhas.push('');
    linhas.push('$itens = @(');
    const itensPs = [];
    modsDiretos.forEach((m) => {
      const url = m.downloadUrl || '';
      const arquivo = m.arquivo || (m.slug ? m.slug + '.jar' : m.id + '.jar');
      itensPs.push(`  @{ nome = ${ps(m.nome)}; arquivo = ${ps(arquivo)}; url = ${ps(url)}; pasta = 'mods' }`);
    });
    texturas.forEach((m) => {
      const url = m.downloadUrl || '';
      const arquivo = m.arquivo || (m.slug ? m.slug + '.zip' : m.id + '.zip');
      itensPs.push(`  @{ nome = ${ps(m.nome)}; arquivo = ${ps(arquivo)}; url = ${ps(url)}; pasta = 'resourcepacks' }`);
    });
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
    linhas.push("    Invoke-WebRequest -Uri $item.url -OutFile $caminho -UseBasicParsing -Headers @{ 'User-Agent' = 'NOVA-189-Installer/1.0' }");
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
    linhas.push('Write-Host ""');
    linhas.push('Write-Host "Pronto! Abra o perfil Forge 1.8.9 no launcher. Pressione Enter para sair."');
    linhas.push('[void](Read-Host)');
    linhas.push('');
    return '\uFEFF' + linhas.join('\r\n');
  }

  function baixarInstalador() {
    const texto = gerarPs1();
    const blob = new Blob([texto], { type: 'text/plain;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    dispararDownload(url, 'instalar-mods-nova-1.8.9.ps1');
    setTimeout(() => URL.revokeObjectURL(url), 5000);
    toast('Instalador gerado: instalar-mods-nova-1.8.9.ps1');
  }

  const COMANDO_PS1 = 'powershell -ExecutionPolicy Bypass -File .\\instalar-mods-nova-1.8.9.ps1';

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
