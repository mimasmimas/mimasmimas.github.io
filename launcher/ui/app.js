/* ==========================================================================
   Nova Launcher — NOVA 1.8.9 (lógica da interface)
   Conversa com o backend Python através de window.pywebview.api.*
   ========================================================================== */
(() => {
  'use strict';

  // ------------------------------------------------------------------ utilitários
  const $ = (sel, raiz = document) => raiz.querySelector(sel);
  const $$ = (sel, raiz = document) => Array.from(raiz.querySelectorAll(sel));

  const esc = (v) => String(v ?? '')
    .replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;').replace(/'/g, '&#39;');

  const normalizar = (s) => String(s || '')
    .normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

  const fmtNum = (n) => {
    try { return new Intl.NumberFormat('pt-BR').format(Number(n) || 0); } catch (_) { return String(n || 0); }
  };

  const fmtBytes = (n) => {
    n = Number(n) || 0;
    if (n < 1024) return `${n} B`;
    if (n < 1024 * 1024) return `${(n / 1024).toFixed(1).replace('.', ',')} KB`;
    return `${(n / 1024 / 1024).toFixed(1).replace('.', ',')} MB`;
  };

  const ICONE_CAT = {
    desempenho: 'i-bolt', pvp: 'i-target', hypixel: 'i-swords',
    survival: 'i-pickaxe', visual: 'i-sparkles', texturas: 'i-palette',
  };

  const estado = {
    app: null, meta: null, itens: [], mods: [], texturas: [], cats: [], catPorId: {}, porId: {},
    instancias: [], selecionadaId: null, analise: null, hardware: null, config: null,
    tela: 'inicio',
    loja: { busca: '', cat: 'todos', ordem: 'destaque', soDireto: false },
    download: null, pollTimer: null, fimTratado: null, pollando: false,
    modalResolver: null, arrancado: false,
  };

  // ------------------------------------------------------------------ API
  const temApi = () => !!(window.pywebview && window.pywebview.api);

  async function chamar(metodo, ...args) {
    if (!temApi() || typeof window.pywebview.api[metodo] !== 'function') {
      throw new Error('API do Nova Launcher indisponível.');
    }
    return await window.pywebview.api[metodo](...args);
  }

  // ------------------------------------------------------------------ catálogo
  const ehTextura = (item) => Boolean(item && (item.tipo === 'textura' || item.cat === 'texturas'));
  const temDownloadDireto = (item) => Boolean(item && (item.downloadUrl || item.fonte === 'modrinth'));
  const ehAlternativa = (item) => Boolean(item && item.papel === 'alternativa');

  const versaoVisivel = (item) => {
    if (ehTextura(item)) return item && item.res ? String(item.res) : '';
    return item && item.versao ? String(item.versao) : '';
  };

  function iconeSrc(item) {
    if (ehTextura(item)) {
      if (item.projectId) return `img/texturas/${item.projectId}.webp`;
      const base = String(item.icon || '').split('/').pop();
      return base ? `img/texturas/${base}` : '';
    }
    return item.icon || '';
  }

  function estaInstalado(item) {
    const a = estado.analise;
    if (!a || !item) return false;
    return ehTextura(item) ? Boolean(a.texturas_instaladas[item.id]) : Boolean(a.mods_instalados[item.id]);
  }

  function instSelecionada() {
    return estado.instancias.find((i) => i.id === estado.selecionadaId) || null;
  }

  function nomeInst() {
    const inst = instSelecionada();
    return inst ? inst.nome : 'nenhuma instância selecionada';
  }

  // ------------------------------------------------------------------ estado
  function aplicarEstado(dados, opcoes = {}) {
    if (!dados) return;
    if (dados.app) estado.app = dados.app;
    if (dados.hardware !== undefined) estado.hardware = dados.hardware;
    if (dados.instancias) estado.instancias = dados.instancias;
    if (dados.selecionada_id !== undefined) estado.selecionadaId = dados.selecionada_id;
    if (dados.analise !== undefined) estado.analise = dados.analise;
    if (dados.config !== undefined) estado.config = dados.config;
    if (dados.catalogo && opcoes.catalogo !== false) {
      const cat = dados.catalogo;
      estado.meta = cat.meta || {};
      estado.itens = cat.mods || [];
      estado.cats = estado.meta.categorias || [];
      estado.catPorId = Object.fromEntries(estado.cats.map((c) => [c.id, c]));
      estado.porId = Object.fromEntries(estado.itens.map((i) => [i.id, i]));
      estado.mods = estado.itens.filter((i) => !ehTextura(i));
      estado.texturas = estado.itens.filter(ehTextura);
    }
  }

  // ------------------------------------------------------------------ toasts / modal
  function toast(texto, tipo = 'info') {
    const wrap = $('#toasts');
    if (!wrap) return;
    const div = document.createElement('div');
    div.className = `toast ${tipo}`;
    const icone = tipo === 'erro' ? 'i-alert' : tipo === 'ok' ? 'i-check-circle' : 'i-info';
    div.innerHTML = `<svg class="ic"><use href="#${icone}"/></svg><span></span>`;
    $('span', div).textContent = texto;
    wrap.appendChild(div);
    while (wrap.children.length > 4) wrap.removeChild(wrap.firstElementChild);
    const ttl = tipo === 'erro' ? 6500 : 4200;
    setTimeout(() => {
      div.classList.add('saindo');
      setTimeout(() => div.remove(), 300);
    }, ttl);
  }

  function confirmar({ titulo, texto, ok = 'Continuar', cancelar = 'Cancelar', perigo = false }) {
    return new Promise((resolve) => {
      const modal = $('#modal');
      $('#modalTitulo').textContent = titulo;
      $('#modalTexto').textContent = texto;
      $('#modalSim').textContent = ok;
      $('#modalNao').textContent = cancelar;
      $('#modalIcone').style.color = perigo ? 'var(--amarelo)' : 'var(--lime)';
      estado.modalResolver = resolve;
      modal.hidden = false;
      setTimeout(() => { try { $('#modalSim').focus(); } catch (_) {} }, 30);
    });
  }

  function fecharModal(resposta) {
    const modal = $('#modal');
    if (!modal || modal.hidden) return;
    modal.hidden = true;
    const r = estado.modalResolver;
    estado.modalResolver = null;
    if (r) r(Boolean(resposta));
  }

  // ------------------------------------------------------------------ topo / navegação
  function renderTopo() {
    const inst = instSelecionada();
    const texto = $('#chipTexto');
    const ponto = $('#chipPonto');
    const chip = $('#chipInst');
    if (inst) {
      let detalhe;
      if (inst.tem_forge_189) {
        detalhe = (/forge/i.test(inst.nome) && /1\.8\.9/.test(inst.nome)) ? '' : 'Forge 1.8.9';
      } else if (inst.forge) {
        detalhe = `Forge ${inst.forge}`;
      } else if (inst.versao === 'desconhecida') {
        detalhe = 'versão ?';
      } else if (inst.nome === inst.versao) {
        detalhe = 'sem Forge';
      } else {
        detalhe = inst.versao;
      }
      texto.textContent = detalhe ? `${inst.nome} · ${detalhe}` : inst.nome;
      ponto.className = 'chip-ponto ' + (inst.tem_forge_189 ? 'forge' : 'alerta');
      chip.title = `${inst.nome} — ${inst.game_dir} (clique para trocar de instância)`;
    } else {
      texto.textContent = 'Nenhuma instância';
      ponto.className = 'chip-ponto';
      chip.title = 'Nenhuma instância selecionada';
    }
  }

  function irPara(tela) {
    const validas = ['inicio', 'analise', 'loja'];
    if (!validas.includes(tela)) tela = 'inicio';
    estado.tela = tela;
    $$('.tela').forEach((s) => s.classList.toggle('ativa', s.id === `tela-${tela}`));
    $$('.aba').forEach((b) => {
      const ativa = b.dataset.tela === tela;
      b.classList.toggle('ativa', ativa);
      b.setAttribute('aria-current', ativa ? 'page' : 'false');
    });
    const cont = $('.conteudo');
    if (cont) cont.scrollTop = 0;
  }

  // ------------------------------------------------------------------ hardware (tiles)
  function tilesHardware(hw) {
    if (!hw) return '';
    const rec = hw.recomendacao || {};
    const java = hw.java || {};
    const tiles = [
      { ic: 'i-window', c: '#38bdf8', rot: 'Sistema', val: hw.sistema || '—', extra: '' },
      {
        ic: 'i-memory', c: '#b6f34a', rot: 'Memória RAM', val: hw.ram_texto || '—',
        extra: rec.res ? `Texturas recomendadas: <b>${esc(rec.res)}</b>` : '',
      },
      {
        ic: 'i-cpu', c: '#a78bfa', rot: 'Processador', val: hw.cpu || '—',
        extra: hw.cpu_nucleos ? `${esc(hw.cpu_nucleos)} núcleos${hw.cpu_threads ? ` · ${esc(hw.cpu_threads)} threads` : ''}` : '',
      },
      { ic: 'i-monitor', c: '#fb7185', rot: 'Placa de vídeo', val: hw.gpu || '—', extra: '' },
      {
        ic: 'i-coffee', c: '#fbbf24', rot: 'Java', val: java.encontrado ? (java.texto || 'Encontrado') : 'Não encontrado',
        extra: java.encontrado
          ? (java.eh_java8 ? 'Java 8 — ideal para 1.8.9' : 'Não é Java 8 — o Forge 1.8.9 pede Java 8')
          : 'Instale o Java 8 para jogar com Forge 1.8.9',
      },
    ];
    return tiles.map((t) => `
      <div class="pc-tile">
        <div class="pc-icone" style="--c:${t.c}"><svg class="ic"><use href="#${t.ic}"/></svg></div>
        <div class="pc-info">
          <div class="pc-rotulo">${t.rot}</div>
          <div class="pc-valor" title="${esc(t.val)}">${esc(t.val)}</div>
          ${t.extra ? `<div class="pc-extra">${t.extra}</div>` : ''}
        </div>
      </div>`).join('');
  }

  // ------------------------------------------------------------------ tela INÍCIO
  function cartaoInstancia(inst) {
    const sel = inst.id === estado.selecionadaId;
    const badges = [];
    if (inst.tem_forge_189) {
      badges.push(`<span class="badge badge-forge"><svg class="ic"><use href="#i-check"/></svg> Forge 1.8.9${inst.forge ? ` · ${esc(inst.forge)}` : ''}</span>`);
    } else if (inst.versao === '1.8.9') {
      badges.push('<span class="badge badge-semperigo">1.8.9 sem Forge</span>');
    } else {
      badges.push(`<span class="badge badge-versao">${inst.versao === 'desconhecida' ? 'Versão desconhecida' : esc(inst.versao)}</span>`);
    }
    if (inst.forge && !inst.tem_forge_189) badges.push(`<span class="badge badge-outra">Forge ${esc(inst.forge)}</span>`);
    if (inst.origem) badges.push(`<span class="badge badge-origem">${esc(inst.origem)}</span>`);

    const pastas = [];
    if (inst.mods_existe) {
      pastas.push(`<span class="pasta-chip ok" title="${esc(inst.mods_dir)}"><svg class="ic"><use href="#i-check"/></svg>mods <b>${esc(inst.mods_contagem)} jar${inst.mods_contagem === 1 ? '' : 's'}</b></span>`);
    } else {
      pastas.push(`<span class="pasta-chip nao" title="${esc(inst.mods_dir)}"><svg class="ic"><use href="#i-folder"/></svg>mods será criada</span>`);
    }
    if (inst.rp_existe) {
      pastas.push(`<span class="pasta-chip ok" title="${esc(inst.resourcepacks_dir)}"><svg class="ic"><use href="#i-check"/></svg>resourcepacks <b>${esc(inst.texturas_contagem)} zip${inst.texturas_contagem === 1 ? '' : 's'}</b></span>`);
    } else {
      pastas.push(`<span class="pasta-chip nao" title="${esc(inst.resourcepacks_dir)}"><svg class="ic"><use href="#i-folder"/></svg>resourcepacks será criada</span>`);
    }

    const aviso = inst.avisos && inst.avisos.length
      ? `<div class="inst-aviso"><svg class="ic"><use href="#i-info"/></svg><span>${esc(inst.avisos[0])}</span></div>`
      : '';
    const classes = ['inst-card', sel ? 'selecionada' : '', inst.tem_forge_189 ? 'forge' : 'sem-forge'].filter(Boolean).join(' ');

    return `
      <button class="${classes}" type="button" data-acao="selecionar" data-id="${esc(inst.id)}" aria-pressed="${sel}" title="Selecionar instância ${esc(inst.nome)}">
        <div class="inst-linha1">
          <span class="inst-nome">${esc(inst.nome)}</span>
          <span class="inst-check"><svg class="ic"><use href="#i-check"/></svg></span>
        </div>
        <div class="inst-badges">${badges.join('')}</div>
        <div class="inst-caminho"><svg class="ic"><use href="#i-folder"/></svg><span title="${esc(inst.game_dir)}">${esc(inst.game_dir)}</span></div>
        <div class="inst-pastas">${pastas.join('')}</div>
        ${aviso}
      </button>`;
  }

  function renderInicio() {
    const hw = estado.hardware;
    $('#resumoPc').innerHTML = tilesHardware(hw);

    const insts = estado.instancias;
    $('#contaInst').textContent = String(insts.length);
    $('#instGrade').innerHTML = insts.map(cartaoInstancia).join('');
    $('#instVazio').hidden = insts.length !== 0;

    const avisoForge = $('#avisoForge');
    const temForge = insts.some((i) => i.tem_forge_189);
    if (insts.length && !temForge) {
      avisoForge.innerHTML = `
        <div class="aviso alerta">
          <svg class="ic"><use href="#i-alert"/></svg>
          <div class="aviso-corpo">
            <b>Nenhuma instância Forge 1.8.9 encontrada.</b>
            Encontramos ${insts.length} instância${insts.length === 1 ? '' : 's'}, mas nenhuma com Forge 1.8.9. Você pode selecionar uma delas para baixar os arquivos, porém os mods só funcionam com o Forge 1.8.9 instalado.
            <div class="aviso-acoes">
              <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-forge"><svg class="ic"><use href="#i-external"/></svg> Abrir página do Forge 1.8.9</button>
              <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-minecraft"><svg class="ic"><use href="#i-window"/></svg> Abrir Minecraft</button>
            </div>
          </div>
        </div>`;
    } else {
      avisoForge.innerHTML = '';
    }

    const extras = (estado.config && estado.config.pastas_extras) || [];
    const extrasWrap = $('#extrasWrap');
    extrasWrap.hidden = extras.length === 0;
    $('#extrasLista').innerHTML = extras.map((e) => {
      const caminho = typeof e === 'string' ? e : (e && e.caminho) || '';
      return `<span class="extra-chip" title="${esc(caminho)}">
        <span style="max-width:420px;overflow:hidden;text-overflow:ellipsis;white-space:nowrap">${esc(caminho)}</span>
        <button type="button" data-acao="remover-extra" data-caminho="${esc(caminho)}" aria-label="Remover pasta ${esc(caminho)}" title="Remover da lista"><svg class="ic"><use href="#i-x"/></svg></button>
      </span>`;
    }).join('');
  }

  // ------------------------------------------------------------------ tela ANÁLISE
  function chipMod(mod, ok) {
    const alt = !ok && ehAlternativa(mod) ? ' <small>(alternativo)</small>' : '';
    return `<span class="chip-nome ${ok ? 'ok' : ''}" title="${esc(mod.nome)}"><svg class="ic"><use href="#${ok ? 'i-check' : 'i-package'}"/></svg>${esc(mod.nome)}${alt}</span>`;
  }

  function renderAnalise() {
    const a = estado.analise;
    const vazia = $('#analiseVazia');
    const conteudo = $('#analiseConteudo');
    const btnRec = $('#btnInstalarRec');
    const txtRec = $('#txtInstalarRec');

    if (!a) {
      vazia.hidden = false;
      conteudo.hidden = true;
      btnRec.disabled = true;
      txtRec.textContent = 'Instalar recomendados';
      $('#analiseSub').textContent = 'Veja o que já está instalado, o que falta e o que o seu PC aguenta.';
      return;
    }

    vazia.hidden = true;
    conteudo.hidden = false;

    const inst = a.instancia;
    const hw = a.hardware || estado.hardware || {};
    const r = a.resumo;
    const temPacote = r.mods_faltando_diretos > 0 || r.texturas_faltando_diretas > 0;
    btnRec.disabled = !temPacote;
    txtRec.textContent = temPacote
      ? `Instalar recomendados (${r.mods_faltando_diretos} mod${r.mods_faltando_diretos === 1 ? '' : 's'} + 1 textura)`
      : 'Pacote já instalado';

    $('#analiseSub').innerHTML = `Análise de <b>${esc(inst.nome)}</b> — ${r.mods_instalados} de ${r.mods_total} mods e ${r.texturas_instaladas} de ${r.texturas_total} texturas do pacote já estão nesta instância.`;

    // Instância atual
    const badges = [];
    if (inst.tem_forge_189) badges.push(`<span class="badge badge-forge"><svg class="ic"><use href="#i-check"/></svg> Forge 1.8.9${inst.forge ? ` · ${esc(inst.forge)}` : ''}</span>`);
    else if (inst.versao === '1.8.9') badges.push('<span class="badge badge-semperigo">1.8.9 sem Forge</span>');
    else badges.push(`<span class="badge badge-versao">${inst.versao === 'desconhecida' ? 'Versão desconhecida' : esc(inst.versao)}</span>`);
    if (inst.origem) badges.push(`<span class="badge badge-origem">${esc(inst.origem)}</span>`);
    badges.push(`<span class="badge badge-versao">${inst.mods_existe ? 'mods ✓' : 'mods será criada'} · ${inst.rp_existe ? 'resourcepacks ✓' : 'resourcepacks será criada'}</span>`);

    $('#instAtual').className = `inst-atual ${inst.tem_forge_189 ? 'forge' : 'sem-forge'}`;
    $('#instAtual').innerHTML = `
      <div class="inst-atual-esq">
        <div class="inst-atual-icone"><svg class="ic"><use href="#${inst.tem_forge_189 ? 'i-check-circle' : 'i-alert'}"/></svg></div>
        <div class="inst-atual-info">
          <div class="inst-atual-nome">${esc(inst.nome)} ${badges.join('')}</div>
          <div class="inst-atual-caminho"><svg class="ic"><use href="#i-folder"/></svg><span title="${esc(inst.game_dir)}">${esc(inst.game_dir)}</span></div>
        </div>
      </div>
      <div class="inst-atual-dir">
        <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-pasta" data-qual="instancia" title="Abrir a pasta da instância"><svg class="ic"><use href="#i-folder-open"/></svg> Instância</button>
        <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-pasta" data-qual="mods" title="${esc(a.pastas.mods_dir)}"><svg class="ic"><use href="#i-folder"/></svg> mods</button>
        <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-pasta" data-qual="resourcepacks" title="${esc(a.pastas.resourcepacks_dir)}"><svg class="ic"><use href="#i-folder"/></svg> resourcepacks</button>
      </div>`;

    // Barras de progresso
    const pctMods = r.mods_total ? Math.round((r.mods_instalados / r.mods_total) * 100) : 0;
    const pctTex = r.texturas_total ? Math.round((r.texturas_instaladas / r.texturas_total) * 100) : 0;
    const altFaltam = Number(r.mods_faltando_alternativos) || 0;
    const detMods = (r.mods_faltando === 0
      ? '<span class="ok">Todos os mods recomendados estão instalados.</span>'
      : `Faltam <b>${r.mods_faltando}</b> recomendados: <b>${r.mods_faltando_diretos}</b> com download direto e <b>${r.mods_faltando_manuais}</b> que abrem a página oficial.`)
      + (altFaltam > 0 ? ` Mais <b>${altFaltam}</b> alternativos (não são instalados automaticamente).` : '');
    $('#progressos').innerHTML = `
      <div class="prog-card" style="--c:#b6f34a">
        <div class="prog-topo">
          <div class="prog-titulo"><svg class="ic"><use href="#i-package"/></svg> Mods do pacote</div>
          <div class="prog-num">${r.mods_instalados}<small> / ${r.mods_total}</small></div>
        </div>
        <div class="prog-barra"><i style="width:${pctMods}%"></i></div>
        <div class="prog-det">${detMods}</div>
      </div>
      <div class="prog-card" style="--c:#fb923c">
        <div class="prog-topo">
          <div class="prog-titulo"><svg class="ic"><use href="#i-palette"/></svg> Texturas PvP</div>
          <div class="prog-num">${r.texturas_instaladas}<small> / ${r.texturas_total}</small></div>
        </div>
        <div class="prog-barra"><i style="width:${pctTex}%"></i></div>
        <div class="prog-det">${r.texturas_faltando === 0
          ? '<span class="ok">Todas as texturas do pacote estão instaladas.</span>'
          : `Faltam <b>${r.texturas_faltando}</b>: <b>${r.texturas_faltando_diretas}</b> com download direto e <b>${r.texturas_faltando_manuais}</b> que abrem a página oficial.`}</div>
      </div>`;

    // Alertas (Forge ausente / dependências)
    const alertas = [];
    if (!inst.tem_forge_189) {
      const motivo = inst.versao === '1.8.9'
        ? 'O Minecraft 1.8.9 está instalado, mas o Forge 1.8.9 não foi detectado nesta instância.'
        : inst.versao === 'desconhecida'
          ? 'Não foi possível identificar a versão desta instância.'
          : `Esta instância é ${esc(inst.versao)}, não Forge 1.8.9.`;
      alertas.push(`
        <div class="aviso alerta">
          <svg class="ic"><use href="#i-alert"/></svg>
          <div class="aviso-corpo">
            <b>Esta instância não é Forge 1.8.9.</b> ${motivo} O pacote NOVA é feito para Forge 1.8.9 — instale o Forge antes de jogar com mods.
            <div class="aviso-acoes">
              <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-forge"><svg class="ic"><use href="#i-external"/></svg> Abrir página do Forge 1.8.9</button>
              <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-minecraft"><svg class="ic"><use href="#i-window"/></svg> Abrir Minecraft</button>
              <button class="btn btn-secundario btn-sm" type="button" data-tela="inicio"><svg class="ic"><use href="#i-home"/></svg> Trocar instância</button>
            </div>
          </div>
        </div>`);
    }
    if (a.deps_faltando && a.deps_faltando.length) {
      const linhas = a.deps_faltando.map((d) => {
        const dep = estado.porId[d.dep_id];
        const direto = dep && temDownloadDireto(dep);
        return `<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;margin-top:6px">
          <span><b>${esc(d.nome)}</b> precisa de <b>${esc(d.dep_nome)}</b>.</span>
          ${direto ? `<button class="btn btn-primario btn-sm" type="button" data-acao="baixar" data-id="${esc(d.dep_id)}"><svg class="ic"><use href="#i-download"/></svg> Baixar ${esc(d.dep_nome)}</button>` : ''}
        </div>`;
      }).join('');
      alertas.push(`
        <div class="aviso alerta">
          <svg class="ic"><use href="#i-layers"/></svg>
          <div class="aviso-corpo"><b>Dependências faltando (${a.deps_faltando.length}):</b>${linhas}</div>
        </div>`);
    }
    $('#alertasAnalise').innerHTML = alertas.join('');

    // Texturas recomendadas
    const recs = (a.texturas_recomendadas || []).map((id) => estado.porId[id]).filter(Boolean);
    const recCorpo = recs.length
      ? recs.map((t) => {
          const cat = estado.catPorId[t.cat] || { cor: '#fb923c' };
          const img = iconeSrc(t);
          const letra = esc((t.nome || '?').trim().charAt(0).toUpperCase());
          const instalada = estaInstalado(t);
          const acao = instalada
            ? '<span class="btn-instalado"><svg class="ic"><use href="#i-check"/></svg> Instalado</span>'
            : (temDownloadDireto(t)
              ? `<button class="btn btn-primario btn-sm" type="button" data-acao="baixar" data-id="${esc(t.id)}"><svg class="ic"><use href="#i-download"/></svg> Baixar</button>`
              : `<button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-url" data-url="${esc(t.url)}"><svg class="ic"><use href="#i-external"/></svg> Abrir página</button>`);
          return `<div class="rec-card" style="--cor:${esc(cat.cor)}">
            <div class="rec-icone">${letra}${img ? `<img src="${esc(img)}" alt="" loading="lazy" onerror="this.style.display='none'">` : ''}</div>
            <div class="rec-info">
              <div class="rec-nome" title="${esc(t.nome)}">${esc(t.nome)}</div>
              <div class="rec-sub">${esc(t.res || '')} · ${fmtNum(t.downloads)} downloads · ${esc(t.fonteNome || '')}</div>
            </div>
            ${acao}
          </div>`;
        }).join('')
      : '<p class="rec-vazio">Nenhuma textura com download direto disponível para a resolução recomendada.</p>';

    $('#blocoRecomendadas').innerHTML = `
      <h2><svg class="ic"><use href="#i-palette"/></svg> Texturas recomendadas para o seu PC</h2>
      <p class="bloco-sub">Escolhidas entre as texturas com download direto, de acordo com a RAM e a resolução recomendada (${esc((hw.recomendacao && hw.recomendacao.res) || '16x')}).</p>
      <div class="rec-lista">${recCorpo}</div>`;

    // Dicas
    const dicas = (a.dicas || []).map((d) => `<li><svg class="ic"><use href="#i-info"/></svg><span>${esc(d)}</span></li>`).join('');
    $('#blocoDicas').innerHTML = `
      <h2><svg class="ic"><use href="#i-shield-check"/></svg> Dicas para o seu PC</h2>
      ${dicas ? `<ul class="dicas-lista">${dicas}</ul>` : '<p class="rec-vazio">Tudo certo para jogar com Forge 1.8.9.</p>'}`;

    // Hardware
    $('#blocoHardware').innerHTML = `
      <h2><svg class="ic"><use href="#i-cpu"/></svg> Hardware e recomendação</h2>
      <div class="resumo-pc" style="margin-top:13px">${tilesHardware(hw)}</div>`;

    // Instalados / faltando / outros
    const instaladosMods = estado.mods.filter((m) => a.mods_instalados[m.id]);
    const instaladasTex = estado.texturas.filter((t) => a.texturas_instaladas[t.id]);
    const faltamMods = estado.mods.filter((m) => !a.mods_instalados[m.id]);
    const faltamRecomendados = faltamMods.filter((m) => !ehAlternativa(m));
    const faltamAlternativos = faltamMods.filter(ehAlternativa);
    const faltamTex = estado.texturas.filter((t) => !a.texturas_instaladas[t.id]);
    const outros = a.outros_jars || [];

    const chipsInstalados = [
      ...instaladosMods.map((m) => `<span class="chip-nome ok" title="${esc(a.mods_instalados[m.id])}"><svg class="ic"><use href="#i-check"/></svg>${esc(m.nome)}</span>`),
      ...instaladasTex.map((t) => `<span class="chip-nome ok" title="${esc(a.texturas_instaladas[t.id])}"><svg class="ic"><use href="#i-check"/></svg>${esc(t.nome)}</span>`),
    ].join('');

    const chipsFaltam = [
      ...faltamRecomendados.map((m) => chipMod(m, false)),
      ...faltamAlternativos.map((m) => chipMod(m, false)),
      ...faltamTex.map((t) => chipMod(t, false)),
    ].join('');

    $('#blocoInstalados').innerHTML = `
      <h2><svg class="ic"><use href="#i-layers"/></svg> O que já está na instância</h2>
      <details class="detalhes">
        <summary><svg class="ic"><use href="#i-chevron-down"/></svg> Mods e texturas do pacote instalados <small>${instaladosMods.length + instaladasTex.length} de ${r.mods_total + r.texturas_total}</small></summary>
        <div class="detalhes-corpo">${chipsInstalados ? `<div class="lista-chips">${chipsInstalados}</div>` : '<p class="rec-vazio" style="margin-top:0">Nenhum mod ou textura do pacote instalado ainda.</p>'}</div>
      </details>
      <details class="detalhes">
        <summary><svg class="ic"><use href="#i-chevron-down"/></svg> Ainda faltam <small>${faltamRecomendados.length} recomendados · ${faltamAlternativos.length} alternativos · ${faltamTex.length} texturas</small></summary>
        <div class="detalhes-corpo">${chipsFaltam ? `<div class="lista-chips">${chipsFaltam}</div>` : '<p class="rec-vazio" style="margin-top:0">Nada faltando — pacote completo!</p>'}</div>
      </details>
      ${outros.length ? `
      <details class="detalhes">
        <summary><svg class="ic"><use href="#i-chevron-down"/></svg> Outros arquivos na pasta mods <small>${outros.length}</small></summary>
        <div class="detalhes-corpo"><div class="lista-chips">${outros.map((n) => `<span class="chip-nome outro" title="${esc(n)}">${esc(n)}</span>`).join('')}</div></div>
      </details>` : ''}`;
  }

  // ------------------------------------------------------------------ tela LOJA
  function renderLojaCabecalho() {
    const inst = instSelecionada();
    const a = estado.analise;
    const r = a ? a.resumo : null;

    $('#lojaInstNome').textContent = inst ? inst.nome : 'nenhuma instância selecionada';

    const btn = $('#btnPacoteLoja');
    const txt = $('#txtPacoteLoja');
    if (!inst) {
      btn.disabled = true;
      txt.textContent = 'Instalar recomendados';
    } else if (r) {
      const partes = [];
      if (r.mods_faltando_diretos > 0) partes.push(`${r.mods_faltando_diretos} mod${r.mods_faltando_diretos === 1 ? '' : 's'}`);
      if (r.texturas_faltando_diretas > 0) partes.push('1 textura');
      btn.disabled = partes.length === 0;
      txt.textContent = partes.length ? `Instalar recomendados (${partes.join(' + ')})` : 'Pacote já instalado';
    } else {
      btn.disabled = false;
      txt.textContent = 'Instalar recomendados';
    }

    const aviso = $('#avisoLoja');
    if (!inst) {
      aviso.hidden = false;
      aviso.innerHTML = `
        <div class="aviso alerta" style="margin-top:0">
          <svg class="ic"><use href="#i-alert"/></svg>
          <div class="aviso-corpo">
            <b>Nenhuma instância selecionada.</b> Escolha a instância no <b>Início</b> para baixar direto nas pastas <code>mods</code> e <code>resourcepacks</code>. Você ainda pode abrir as páginas oficiais de cada item.
            <div class="aviso-acoes"><button class="btn btn-secundario btn-sm" type="button" data-tela="inicio"><svg class="ic"><use href="#i-home"/></svg> Escolher instância</button></div>
          </div>
        </div>`;
    } else if (!inst.tem_forge_189) {
      aviso.hidden = false;
      const motivo = inst.versao === 'desconhecida' ? 'não teve a versão identificada' : `é ${esc(inst.versao)}`;
      aviso.innerHTML = `
        <div class="aviso alerta" style="margin-top:0">
          <svg class="ic"><use href="#i-alert"/></svg>
          <div class="aviso-corpo">
            <b>Instância sem Forge 1.8.9.</b> "${esc(inst.nome)}" ${motivo} e não tem Forge 1.8.9 detectado. Você pode baixar, mas os mods só funcionam com Forge 1.8.9 instalado.
            <div class="aviso-acoes">
              <button class="btn btn-secundario btn-sm" type="button" data-acao="abrir-forge"><svg class="ic"><use href="#i-external"/></svg> Abrir página do Forge 1.8.9</button>
              <button class="btn btn-secundario btn-sm" type="button" data-tela="inicio"><svg class="ic"><use href="#i-home"/></svg> Trocar instância</button>
            </div>
          </div>
        </div>`;
    } else {
      aviso.hidden = true;
      aviso.innerHTML = '';
    }
  }

  function renderPills() {
    const counts = {
      todos: estado.itens.length,
      mods: estado.mods.length,
      texturas: estado.texturas.length,
    };
    const extras = [];
    estado.cats.filter((c) => c.id !== 'texturas').forEach((c) => {
      counts[c.id] = estado.mods.filter((m) => m.cat === c.id).length;
      extras.push({ id: c.id, nome: c.nome });
    });
    const pills = [
      { id: 'todos', nome: 'Todos' },
      { id: 'mods', nome: 'Mods' },
      { id: 'texturas', nome: 'Texturas' },
      ...extras,
    ];
    $('#pills').innerHTML = pills.map((p) => `
      <button class="pill" type="button" role="tab" data-acao="pill" data-cat="${esc(p.id)}" aria-selected="${estado.loja.cat === p.id}">${esc(p.nome)}<small>${counts[p.id] || 0}</small></button>`).join('');
  }

  function cartaoLoja(item, indice) {
    const cat = estado.catPorId[item.cat] || { nome: item.cat || 'Mod', cor: '#b6f34a' };
    const cor = cat.cor || '#b6f34a';
    const direto = temDownloadDireto(item);
    const instalado = estaInstalado(item);
    const nome = item.nome || item.id;
    const letra = esc(nome.trim().charAt(0).toUpperCase());
    const src = iconeSrc(item);
    const img = src ? `<img src="${esc(src)}" alt="" loading="lazy" decoding="async" referrerpolicy="no-referrer" onerror="this.style.display='none'">` : '';

    const badges = [`<span class="badge badge-cat">${esc(cat.nome)}</span>`];
    if (item.papel === 'alternativa') badges.push('<span class="badge badge-alt">Alternativa</span>');
    if (item.papel === 'dependencia') badges.push('<span class="badge badge-dep">Dependência</span>');
    if (item.papel === 'opcional') badges.push('<span class="badge badge-opc">Opcional</span>');
    if (instalado) badges.push('<span class="badge badge-inst"><svg class="ic"><use href="#i-check"/></svg> Instalado</span>');
    badges.push(direto
      ? '<span class="badge badge-direto">Download direto</span>'
      : '<span class="badge badge-pagina">Abre página para baixar</span>');

    const tagsLista = (item.tags || []).slice(0, 5);
    if (item.autor) tagsLista.unshift(`por ${item.autor}`);
    const tags = tagsLista.map((t) => `<span class="tag">${esc(t)}</span>`).join('');

    let notas = '';
    if (Array.isArray(item.deps) && item.deps.length) {
      const deps = item.deps.map((id) => (estado.porId[id] && estado.porId[id].nome) || id).map(esc).join(', ');
      notas += `<div class="mod-nota dep"><svg class="ic"><use href="#i-layers"/></svg><span>Requer: ${deps}.</span></div>`;
    }
    if (item.nota) {
      notas += `<div class="mod-nota"><svg class="ic"><use href="#i-info"/></svg><span>${esc(item.nota)}</span></div>`;
    }

    const compat = item.compat === '1.8.x' ? '1.8.x (compatível)' : (item.compat || '1.8.9');
    const versao = versaoVisivel(item);
    const fonteLinha = `${esc(compat)}${versao ? ' · ' + esc(versao) : ''}`;
    const fonteNome = item.fonteNome || 'Oficial';
    const tituloPagina = `Abrir página (${fonteNome})`;
    const botaoExterno = item.url
      ? `<button class="btn btn-secundario btn-icone" type="button" data-acao="abrir-url" data-url="${esc(item.url)}" title="${esc(tituloPagina)}" aria-label="Abrir página de ${esc(nome)}"><svg class="ic"><use href="#i-external"/></svg></button>`
      : '';

    let acoes;
    if (instalado) {
      acoes = `<span class="btn-instalado"><svg class="ic"><use href="#i-check"/></svg> Instalado</span>${botaoExterno}`;
    } else if (direto) {
      acoes = `<button class="btn btn-primario" type="button" data-acao="baixar" data-id="${esc(item.id)}" title="Baixar ${esc(item.arquivo || nome)}"><svg class="ic"><use href="#i-download"/></svg> Baixar</button>${botaoExterno}`;
    } else {
      acoes = `<button class="btn btn-secundario" type="button" data-acao="abrir-url" data-url="${esc(item.url)}" title="${esc(tituloPagina)}"><svg class="ic"><use href="#i-external"/></svg> Abrir página</button>`;
    }

    const tituloArquivo = item.arquivo ? `Arquivo: ${item.arquivo}` : (item.url || nome);
    return `
      <article class="mod-card${instalado ? ' instalado' : ''}" style="--cor:${esc(cor)};animation-delay:${Math.min(indice, 14) * 24}ms" data-id="${esc(item.id)}" title="${esc(tituloArquivo)}">
        <div class="mod-topo">
          <div class="mod-icone" aria-hidden="true">${letra}${img}</div>
          <div class="mod-titulo">
            <h3 class="mod-nome">${esc(nome)}</h3>
            <div class="mod-badges">${badges.join('')}</div>
          </div>
        </div>
        <p class="mod-desc">${esc(item.desc)}</p>
        ${tags ? `<div class="mod-tags">${tags}</div>` : ''}
        ${notas}
        <div class="mod-rodape">
          <div class="mod-fonte"><b>${esc(fonteNome)}</b><span>${fonteLinha}</span></div>
          <div class="mod-acoes">${acoes}</div>
        </div>
      </article>`;
  }

  function renderGradeLoja() {
    const inputBusca = $('#busca');
    const { busca, cat, ordem, soDireto } = estado.loja;
    if (inputBusca.value !== busca) inputBusca.value = busca;
    $('#limparBusca').hidden = !busca;
    $('#soDireto').checked = soDireto;
    $('#ordem').value = ordem;
    $$('.pill').forEach((p) => p.setAttribute('aria-selected', String(p.dataset.cat === cat)));

    const q = normalizar(busca).trim();
    const tokens = q.split(/\s+/).filter(Boolean);
    let lista = estado.itens.filter((item) => {
      const textura = ehTextura(item);
      if (cat === 'mods' && textura) return false;
      if (cat === 'texturas' && !textura) return false;
      if (cat !== 'todos' && cat !== 'mods' && cat !== 'texturas' && item.cat !== cat) return false;
      if (soDireto && !temDownloadDireto(item)) return false;
      if (tokens.length) {
        const alvo = normalizar([
          item.nome, item.desc, item.autor, item.versao, item.res, item.fonteNome,
          ...(item.tags || []),
        ].join(' '));
        if (!tokens.every((t) => alvo.includes(t))) return false;
      }
      return true;
    });

    if (ordem === 'az') {
      lista = lista.slice().sort((a, b) => String(a.nome || '').localeCompare(String(b.nome || ''), 'pt-BR', { sensitivity: 'base' }));
    } else if (ordem === 'categoria') {
      const ordemCat = (id) => { const i = estado.cats.findIndex((c) => c.id === id); return i < 0 ? 99 : i; };
      lista = lista.slice().sort((a, b) => ordemCat(a.cat) - ordemCat(b.cat) || String(a.nome || '').localeCompare(String(b.nome || ''), 'pt-BR', { sensitivity: 'base' }));
    } else if (ordem === 'downloads') {
      lista = lista.slice().sort((a, b) => (Number(b.downloads) || 0) - (Number(a.downloads) || 0) || String(a.nome || '').localeCompare(String(b.nome || ''), 'pt-BR', { sensitivity: 'base' }));
    }

    const grade = $('#grade');
    grade.innerHTML = lista.map(cartaoLoja).join('');
    grade.hidden = lista.length === 0;
    $('#lojaVazio').hidden = lista.length !== 0;

    const filtrosAtivos = Boolean(busca) || cat !== 'todos' || soDireto;
    $('#contagem').innerHTML = `Mostrando <b>${lista.length}</b> de <b>${estado.itens.length}</b> itens` +
      (filtrosAtivos ? ' com os filtros atuais' : ' — todos os mods e texturas do pacote NOVA');
  }

  function renderLoja() {
    renderLojaCabecalho();
    renderPills();
    renderGradeLoja();
  }

  function renderTudo() {
    renderTopo();
    renderInicio();
    renderAnalise();
    renderLoja();
  }

  // ------------------------------------------------------------------ ações
  async function selecionarInstancia(id) {
    if (!id) return;
    try {
      const r = await chamar('selecionar_instancia', id);
      if (!r || !r.ok) {
        toast((r && r.erro) || 'Não foi possível selecionar a instância.', 'erro');
        return;
      }
      const mudou = estado.selecionadaId !== r.selecionada_id;
      estado.selecionadaId = r.selecionada_id;
      estado.analise = r.analise;
      renderTudo();
      const inst = instSelecionada();
      if (inst && mudou) {
        toast(inst.tem_forge_189
          ? `Instância "${inst.nome}" selecionada (Forge 1.8.9).`
          : `Instância "${inst.nome}" selecionada.`, inst.tem_forge_189 ? 'ok' : 'info');
      }
    } catch (e) {
      toast('Erro ao selecionar a instância: ' + (e.message || e), 'erro');
    }
  }

  async function atualizarTudo(botao, mostrarToast = false) {
    if (botao) botao.classList.add('carregando');
    try {
      const r = await chamar('atualizar');
      if (!r || !r.ok) {
        toast((r && r.erro) || 'Falha ao procurar instâncias.', 'erro');
        return;
      }
      aplicarEstado(r);
      renderTudo();
      if (mostrarToast) {
        const total = estado.instancias.length;
        toast(`Pronto: ${total} instância${total === 1 ? '' : 's'} encontrada${total === 1 ? '' : 's'}.`, 'ok');
      }
    } catch (e) {
      toast('Erro ao atualizar: ' + (e.message || e), 'erro');
    } finally {
      if (botao) botao.classList.remove('carregando');
    }
  }

  async function escolherPasta(tipo) {
    try {
      const r = await chamar('escolher_pasta', tipo);
      if (!r || r.cancelado) return;
      if (!r.ok) {
        toast(r.erro || 'Não foi possível adicionar a pasta.', 'erro');
        return;
      }
      aplicarEstado(r);
      renderTudo();
      toast(r.adicionada ? `Pasta adicionada: ${r.adicionada}` : 'Pasta adicionada.', 'ok');
    } catch (e) {
      toast('Erro ao escolher a pasta: ' + (e.message || e), 'erro');
    }
  }

  async function removerPasta(caminho) {
    try {
      const r = await chamar('remover_pasta', caminho);
      if (!r || !r.ok) {
        toast((r && r.erro) || 'Não foi possível remover a pasta.', 'erro');
        return;
      }
      aplicarEstado(r);
      renderTudo();
      toast('Pasta removida da lista.', 'info');
    } catch (e) {
      toast('Erro ao remover a pasta: ' + (e.message || e), 'erro');
    }
  }

  async function reanalisar(botao) {
    if (botao) botao.classList.add('carregando');
    try {
      const r = await chamar('analisar', estado.selecionadaId);
      if (!r || !r.ok) {
        toast((r && r.erro) || 'Falha ao reanalisar a instância.', 'erro');
        return;
      }
      estado.analise = r.analise;
      renderTudo();
      toast('Análise atualizada.', 'ok');
    } catch (e) {
      toast('Erro ao reanalisar: ' + (e.message || e), 'erro');
    } finally {
      if (botao) botao.classList.remove('carregando');
    }
  }

  async function abrirPasta(qual) {
    try {
      const r = await chamar('abrir_pasta', qual);
      if (r && !r.ok) toast(r.erro || 'Não foi possível abrir a pasta.', 'erro');
    } catch (e) {
      toast('Erro ao abrir a pasta: ' + (e.message || e), 'erro');
    }
  }

  async function abrirUrl(url) {
    try {
      const r = await chamar('abrir_url', url);
      if (r && !r.ok) toast(r.erro || 'Não foi possível abrir o link.', 'erro');
    } catch (e) {
      toast('Erro ao abrir o link: ' + (e.message || e), 'erro');
    }
  }

  async function abrirAcao(metodo) {
    try {
      const r = await chamar(metodo);
      if (r && !r.ok) toast(r.erro || 'Não foi possível abrir.', 'erro');
    } catch (e) {
      toast('Erro: ' + (e.message || e), 'erro');
    }
  }

  // ------------------------------------------------------------------ downloads
  function renderDock(p) {
    const dock = $('#dock');
    dock.hidden = false;
    document.body.classList.add('tem-dock');
    const ativo = Boolean(p.ativo);
    const finalizado = Boolean(p.finalizado);
    const falhou = finalizado && (p.cancelado || p.falhas > 0);
    const sucesso = finalizado && !falhou;
    dock.classList.toggle('done', sucesso);
    dock.classList.toggle('falhou', Boolean(falhou));

    const total = Number(p.total) || 0;
    const concluidos = Number(p.concluidos) || 0;
    const fracaoAtual = ativo && p.bytes_total_atual > 0
      ? Math.min(1, (Number(p.bytes_atual) || 0) / Number(p.bytes_total_atual))
      : 0;
    const pct = finalizado ? 100 : (total ? Math.min(100, ((concluidos + fracaoAtual) / total) * 100) : 0);

    const titulo = $('#dockTitulo');
    if (ativo) {
      const indice = Math.min(concluidos + 1, total || 1);
      titulo.textContent = `Baixando ${indice} de ${total}: ${p.atual || '...'}`;
    } else {
      titulo.textContent = p.mensagem || (falhou ? 'Download encerrado.' : 'Download concluído.');
    }

    const itemAtual = ativo && Array.isArray(p.itens) ? p.itens.find((i) => i.status === 'baixando') : null;
    const detalhe = $('#dockDetalhe');
    if (ativo) {
      const partes = [];
      if (itemAtual && itemAtual.arquivo) partes.push(itemAtual.arquivo);
      if (p.bytes_atual || p.bytes_total_atual) {
        partes.push(`${fmtBytes(p.bytes_atual)}${p.bytes_total_atual ? ` de ${fmtBytes(p.bytes_total_atual)}` : ''}`);
      }
      detalhe.textContent = partes.join(' · ');
    } else {
      const falhos = (p.itens || []).filter((i) => i.status === 'falhou');
      detalhe.textContent = falhos.length
        ? `Falhas: ${falhos.slice(0, 3).map((i) => `${i.nome}${i.erro ? ` (${i.erro})` : ''}`).join(' · ')}${falhos.length > 3 ? ` · +${falhos.length - 3}` : ''}`
        : (p.cancelado ? 'Os arquivos já baixados foram mantidos.' : 'Os arquivos foram salvos nas pastas da instância selecionada.');
    }

    $('#dockContadores').innerHTML = `
      <span class="c-ok" title="Baixados">✓ ${Number(p.ok) || 0}</span>
      <span class="c-skip" title="Já existiam">já existiam ${Number(p.pulados) || 0}</span>
      <span class="c-fail" title="Falhas">falhas ${Number(p.falhas) || 0}</span>`;

    $('#dockBarra').style.width = `${pct.toFixed(1)}%`;
    $('#dockCancelar').hidden = !ativo;
    $('#dockFechar').hidden = ativo;
    const icone = $('#dockIcone use');
    if (icone) icone.setAttribute('href', ativo ? '#i-download' : (sucesso ? '#i-check-circle' : '#i-alert'));
  }

  function pararPolling() {
    if (estado.pollTimer) {
      clearInterval(estado.pollTimer);
      estado.pollTimer = null;
    }
  }

  function iniciarPolling() {
    pararPolling();
    estado.pollTimer = setInterval(pollProgresso, 400);
    pollProgresso();
  }

  async function pollProgresso() {
    if (estado.pollando) return;
    estado.pollando = true;
    try {
      const p = await chamar('progresso');
      if (!p) return;
      estado.download = p;
      renderDock(p);
      if (!p.ativo && p.finalizado) {
        pararPolling();
        await aoTerminarDownload(p);
      }
    } catch (_) {
      // erro transitório: tenta de novo no próximo ciclo
    } finally {
      estado.pollando = false;
    }
  }

  async function aoTerminarDownload(p) {
    if (estado.fimTratado === p.terminado_em) return;
    estado.fimTratado = p.terminado_em;
    try {
      const dados = await chamar('atualizar');
      if (dados && dados.ok) {
        aplicarEstado(dados);
        renderTudo();
      }
    } catch (_) {}
    if (p.cancelado) {
      toast('Download cancelado. Os arquivos já baixados foram mantidos.', 'info');
    } else if (p.falhas > 0) {
      toast(`Download concluído com ${p.falhas} falha${p.falhas === 1 ? '' : 's'}: ${p.ok} baixado${p.ok === 1 ? '' : 's'}, ${p.pulados} já existia${p.pulados === 1 ? '' : 'm'}.`, 'info');
    } else {
      toast(`Download concluído: ${p.ok} baixado${p.ok === 1 ? '' : 's'}, ${p.pulados} já existia${p.pulados === 1 ? '' : 'm'}.`, 'ok');
    }
  }

  function downloadAtivo() {
    return Boolean(estado.download && estado.download.ativo);
  }

  async function baixarIds(ids) {
    if (!estado.selecionadaId) {
      toast('Selecione uma instância na aba Início antes de baixar.', 'erro');
      irPara('inicio');
      return;
    }
    if (downloadAtivo()) {
      toast('Já existe um download em andamento — espere terminar ou cancele no painel de baixo.', 'info');
      return;
    }
    try {
      const r = await chamar('baixar', ids);
      if (!r || !r.ok) {
        toast((r && r.erro) || 'Não foi possível iniciar o download.', 'erro');
        return;
      }
      estado.fimTratado = null;
      const nomes = (r.itens || []).slice(0, 2).join(', ');
      toast(`Baixando ${r.total} ${r.total === 1 ? 'item' : 'itens'} para "${nomeInst()}": ${nomes}${r.total > 2 ? '...' : ''}`, 'info');
      iniciarPolling();
    } catch (e) {
      toast('Erro ao baixar: ' + (e.message || e), 'erro');
    }
  }

  async function instalarPacote() {
    if (!estado.selecionadaId) {
      toast('Selecione uma instância na aba Início antes de instalar o pacote.', 'erro');
      irPara('inicio');
      return;
    }
    if (downloadAtivo()) {
      toast('Já existe um download em andamento — espere terminar ou cancele no painel de baixo.', 'info');
      return;
    }
    const inst = instSelecionada();
    if (!inst) return;
    const a = estado.analise;
    if (a && a.resumo.mods_faltando_diretos === 0 && a.resumo.texturas_faltando_diretas === 0) {
      toast('Esta instância já tem todos os mods recomendados e texturas com download direto.', 'ok');
      return;
    }
    if (!inst.tem_forge_189) {
      const versao = inst.versao === 'desconhecida' ? 'não teve a versão identificada' : `é ${inst.versao}`;
      const ok = await confirmar({
        titulo: 'A instância selecionada não é Forge 1.8.9',
        texto: `"${inst.nome}" ${versao} e não tem Forge 1.8.9 detectado. Os mods do pacote NOVA só funcionam com Forge 1.8.9 — baixar em "${inst.game_dir}" pode não funcionar no jogo.`,
        ok: 'Baixar mesmo assim',
        cancelar: 'Cancelar',
        perigo: true,
      });
      if (!ok) return;
    }
    try {
      const r = await chamar('instalar_recomendados');
      if (!r || !r.ok) {
        toast((r && r.erro) || 'Não foi possível iniciar o pacote.', 'erro');
        return;
      }
      estado.fimTratado = null;
      const partes = [];
      if (r.mods) partes.push(`${r.mods} mods`);
      if (r.textura) partes.push(`1 textura (${r.textura})`);
      toast(`Baixando ${partes.join(' + ') || `${r.total} itens`} para "${nomeInst()}".`, 'info');
      iniciarPolling();
    } catch (e) {
      toast('Erro ao instalar o pacote: ' + (e.message || e), 'erro');
    }
  }

  async function cancelarDownload() {
    try {
      const r = await chamar('cancelar_download');
      if (r && r.ok) toast('Cancelando o download...', 'info');
      else if (r && r.erro) toast(r.erro, 'info');
    } catch (e) {
      toast('Erro ao cancelar: ' + (e.message || e), 'erro');
    }
  }

  // ------------------------------------------------------------------ eventos
  document.addEventListener('click', (ev) => {
    const alvo = ev.target.closest('[data-acao], [data-tela]');
    if (!alvo) return;
    const acao = alvo.dataset.acao;
    if (!acao && alvo.dataset.tela) {
      irPara(alvo.dataset.tela);
      return;
    }
    switch (acao) {
      case 'ir-inicio': irPara('inicio'); break;
      case 'selecionar': selecionarInstancia(alvo.dataset.id); break;
      case 'atualizar': atualizarTudo(alvo, true); break;
      case 'add-minecraft': escolherPasta('minecraft'); break;
      case 'add-instancia': escolherPasta('instancia'); break;
      case 'remover-extra': removerPasta(alvo.dataset.caminho); break;
      case 'reanalisar': reanalisar(alvo); break;
      case 'instalar-recomendados': instalarPacote(); break;
      case 'baixar': baixarIds([alvo.dataset.id]); break;
      case 'abrir-url': abrirUrl(alvo.dataset.url); break;
      case 'abrir-pasta': abrirPasta(alvo.dataset.qual); break;
      case 'abrir-site': abrirAcao('abrir_site'); break;
      case 'abrir-forge': abrirAcao('abrir_forge'); break;
      case 'abrir-minecraft': abrirAcao('abrir_minecraft'); break;
      case 'cancelar-download': cancelarDownload(); break;
      case 'fechar-dock':
        $('#dock').hidden = true;
        document.body.classList.remove('tem-dock');
        break;
      case 'pill':
        estado.loja.cat = alvo.dataset.cat || 'todos';
        renderGradeLoja();
        break;
      case 'limpar-busca':
        estado.loja.busca = '';
        renderGradeLoja();
        try { $('#busca').focus(); } catch (_) {}
        break;
      case 'limpar-filtros':
        estado.loja = { busca: '', cat: 'todos', ordem: 'destaque', soDireto: false };
        renderGradeLoja();
        break;
      case 'modal-sim': fecharModal(true); break;
      case 'modal-nao': fecharModal(false); break;
      default: break;
    }
  });

  function ligarFiltros() {
    $('#busca').addEventListener('input', (e) => {
      estado.loja.busca = e.target.value;
      renderGradeLoja();
    });
    $('#soDireto').addEventListener('change', (e) => {
      estado.loja.soDireto = e.target.checked;
      renderGradeLoja();
    });
    $('#ordem').addEventListener('change', (e) => {
      estado.loja.ordem = e.target.value;
      renderGradeLoja();
    });
    $('#modal').addEventListener('click', (e) => {
      if (e.target.id === 'modal') fecharModal(false);
    });
    document.addEventListener('keydown', (e) => {
      if (e.key === 'Escape' && !$('#modal').hidden) fecharModal(false);
    });
  }

  // ------------------------------------------------------------------ boot
  function esconderBoot() {
    const boot = $('#boot');
    if (!boot) return;
    boot.classList.add('saindo');
    setTimeout(() => { boot.hidden = true; }, 380);
  }

  function bootErro(e) {
    const boot = $('#boot');
    const msg = (e && e.message) ? e.message : String(e || 'erro desconhecido');
    boot.classList.add('erro');
    $('#bootTexto').textContent = `Não foi possível iniciar o Nova Launcher: ${msg} — feche e abra o NovaLauncher.exe novamente.`;
    window.__NOVA_INFO__ = { iniciado: false, erro: msg };
  }

  async function arrancar() {
    if (estado.arrancado) return;
    estado.arrancado = true;
    try {
      if (!temApi()) throw new Error('esta interface precisa ser aberta pelo NovaLauncher.exe');
      const dados = await chamar('iniciar');
      if (!dados || !dados.ok) throw new Error((dados && dados.erro) || 'falha ao iniciar');
      aplicarEstado(dados, { catalogo: true });
      ligarFiltros();
      renderTudo();
      irPara('inicio');
      esconderBoot();

      try {
        const p = await chamar('progresso');
        if (p && p.ativo) {
          estado.download = p;
          renderDock(p);
          iniciarPolling();
        }
      } catch (_) {}

      window.__NOVA_INFO__ = {
        iniciado: true,
        instancias: estado.instancias.length,
        selecionada: estado.selecionadaId,
        itens: estado.itens.length,
        mods: estado.mods.length,
        texturas: estado.texturas.length,
        tela: estado.tela,
      };
      window.__NOVA_PRONTO__ = true;
    } catch (e) {
      bootErro(e);
    }
  }

  // pywebview dispara "pywebviewready" quando window.pywebview.api está pronta.
  window.addEventListener('pywebviewready', arrancar);

  // Fallback apenas para testes da UI em navegador com um mock marcado com __mock.
  function tentarMock() {
    if (!estado.arrancado && window.pywebview && window.pywebview.__mock && window.pywebview.api) {
      arrancar();
    }
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', () => setTimeout(tentarMock, 30));
  } else {
    setTimeout(tentarMock, 30);
  }
})();
