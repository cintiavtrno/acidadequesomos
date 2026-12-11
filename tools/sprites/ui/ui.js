(function () {
  const $ = id => document.getElementById(id);
  // relógio: 07h às 20h, 1,3 min de jogo por segundo, como no jogo
  let min = 420; const INI = 420, FIM = 1200;
  const linha = $('rlinha');
  for (let h = 7; h <= 20; h++) {
    const x = (h * 60 - INI) / (FIM - INI) * 100;
    linha.insertAdjacentHTML('beforeend', `<i class="h" style="left:${x}%"></i>` + (h % 2 === 1 || h === 20 ? `<span style="left:${x}%">${String(h).padStart(2, '0')}h</span>` : ''));
    if (h < 20) linha.insertAdjacentHTML('beforeend', `<i class="q" style="left:${x + 100 / 26}%"></i>`);
  }
  let pausado = false;
  setInterval(() => {
    if (!pausado) min = Math.min(FIM, min + 1.3 * .25);
    const p = (min - INI) / (FIM - INI) * 100;
    $('ragora').style.left = p + '%'; $('rfeito').style.width = p + '%';
    $('hora').textContent = String(Math.floor(min / 60)).padStart(2, '0') + ':' + String(Math.floor(min % 60)).padStart(2, '0');
  }, 250);

  // anotações: dez lotes
  let notas = [];
  function lotes(novo) {
    $('qlotes').innerHTML = Array.from({ length: 10 }, (_, i) => `<i class="${i < notas.length ? 'ok' : ''}${novo && i === notas.length - 1 ? ' novo' : ''}"></i>`).join('');
    $('nlotes').textContent = notas.length;
  }
  lotes();

  // conversa de exemplo (texto provisório)
  const CONV = {
    texto: 'O moço da Prefeitura passou aqui ontem com uma prancheta. Mediu a fachada, contou as janelas e saiu sem levar nem um pão.',
    ops: [
      { l: 'Perguntar o que ele anotou', d: 'rende nota', r: 'Disse que era “levantamento”. Escreveu o número da casa e o nome da padaria, e perguntou se a gente é dona ou paga aluguel.', nota: { quem: 'Vó Áurea', t: 'o moço da Prefeitura mediu a fachada e perguntou se a casa é nossa ou alugada.' } },
      { l: 'Perguntar se ele vai voltar', d: '', r: 'Falou que volta quando sair o projeto. Seu Raimundo diz que já ouviu essa conversa em 1983.', nota: { quem: 'Vó Áurea', t: 'ele volta “quando sair o projeto”. Seu Raimundo ouviu a mesma coisa em 83.' } },
      { l: 'Ajudar no balcão', d: 'depois da fornada das 8h', tranca: true },
      { l: 'Até mais tarde, vó', d: '' },
    ],
  };
  let sel = 0, aberto = null;
  function fala() {
    aberto = 'fala'; pausado = true; sel = 0; $('fala').classList.add('on');
    $('ftexto').textContent = CONV.texto; ops();
  }
  function ops() {
    $('fops').innerHTML = CONV.ops.map((o, i) => `<li class="${i === sel ? 'sel' : ''}${o.tranca ? ' tranca' : ''}" data-i="${i}"><span class="n">${String(i + 1).padStart(2, '0')}</span><span class="l">${o.l}</span><span class="d">${o.d}</span></li>`).join('');
    $('fops').querySelectorAll('li').forEach(li => { li.onmouseenter = () => { sel = +li.dataset.i; ops(); }; li.onclick = () => { sel = +li.dataset.i; escolher(); }; });
  }
  function escolher() {
    const o = CONV.ops[sel]; if (o.tranca) return;
    if (!o.r) return fechar();
    $('ftexto').textContent = o.r;
    if (o.nota && !notas.includes(o.nota)) { notas.push(o.nota); lotes(true); }
  }
  // Pular
  const LOTES = [
    { b: 'Ir para o dia 2', s: 'A Lia dorme agora e a rua abre de manhã.' },
    { b: 'Ir para 1994', s: 'Pula os dias que faltam de 1991.' },
    { b: 'Continuar o dia', s: 'Volta para a padaria, no mesmo minuto.' },
  ];
  function tela() { aberto = 'tela'; pausado = true; sel = 2; $('tela').classList.add('on'); quadra(); }
  function quadra() {
    $('quadra').innerHTML = LOTES.map((o, i) => `<div class="lote${i === sel ? ' sel' : ''}" data-i="${i}"><span class="n">LOTE ${String(i + 1).padStart(2, '0')}</span><b>${o.b}</b><small>${o.s}</small></div>`).join('');
    $('quadra').querySelectorAll('.lote').forEach(d => { d.onmouseenter = () => { sel = +d.dataset.i; quadra(); }; d.onclick = fechar; });
  }
  function caderno() {
    aberto = 'cad'; pausado = true; $('caderno').classList.add('on');
    $('cnotas').innerHTML = notas.length ? notas.map((n, i) => `<div class="nota${i === notas.length - 1 ? ' nova' : ''}"><span class="quem">${n.quem}:</span> ${n.t}<span class="quando">dia 1</span></div>`).join('')
      : '<div class="vazio">Ainda não anotei nada. Converso com a vó no balcão (T) e volto aqui.</div>';
  }
  function fechar() { ['fala', 'tela', 'caderno'].forEach(id => $(id).classList.remove('on')); aberto = null; pausado = false; }
  window.UI_ABERTA = () => !!aberto;

  addEventListener('keydown', e => {
    const k = e.key.toLowerCase();
    if (!aberto) {
      if (k === 't') { fala(); e.stopImmediatePropagation(); }
      else if (k === 'p') { tela(); e.stopImmediatePropagation(); }
      else if (k === 'b') { caderno(); e.stopImmediatePropagation(); }
      return;
    }
    e.stopImmediatePropagation(); e.preventDefault();
    if (k === 'escape' || (aberto === 'cad' && k === 'b')) return fechar();
    if (aberto === 'fala') {
      if (k === 'arrowdown' || k === 's') { sel = (sel + 1) % CONV.ops.length; ops(); }
      else if (k === 'arrowup' || k === 'w') { sel = (sel + CONV.ops.length - 1) % CONV.ops.length; ops(); }
      else if (k === 'e' || k === 'enter' || k === ' ') escolher();
    } else if (aberto === 'tela') {
      if (k === 'arrowright' || k === 'd') { sel = (sel + 1) % 3; quadra(); }
      else if (k === 'arrowleft' || k === 'a') { sel = (sel + 2) % 3; quadra(); }
      else if (k === 'e' || k === 'enter' || k === ' ') fechar();
    }
  }, true);
  window.UI_TESTE = { fala, tela, caderno, fechar, escolher };
})();
