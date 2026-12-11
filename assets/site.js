/* Comportamento de todas as páginas do site (11/12/2026). Tudo aqui é
   reforço: sem este arquivo o menu do computador, os links, as perguntas e o
   conteúdo das áreas continuam funcionando. */
(function () {
  "use strict";
  var menosMovimento = window.matchMedia("(prefers-reduced-motion: reduce)").matches;

  /* Topo: ganha fundo quando a página rola. */
  var topo = document.getElementById("site-header");
  if (topo) {
    var aoRolar = function () { topo.classList.toggle("scrolled", window.scrollY > 40); };
    document.addEventListener("scroll", aoRolar, { passive: true });
    aoRolar();
  }

  /* Menu recolhível (telas estreitas). */
  var botao = document.getElementById("menu-toggle");
  var menu = document.getElementById("mobile-menu");
  if (botao && menu) {
    var abrir = function (aberto) {
      menu.classList.toggle("open", aberto);
      topo.classList.toggle("menu-aberto", aberto);
      botao.setAttribute("aria-expanded", aberto ? "true" : "false");
    };
    botao.addEventListener("click", function () { abrir(!menu.classList.contains("open")); });
    menu.addEventListener("click", function (e) { if (e.target.closest("a")) abrir(false); });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && menu.classList.contains("open")) { abrir(false); botao.focus(); }
    });
  }

  /* Letreiro das áreas: botão de pausa (além de parar sozinho com o mouse em
     cima ou com o foco do teclado dentro dele). */
  var letreiro = document.querySelector(".marquee");
  var pausa = document.querySelector(".marquee-pausa");
  if (letreiro && pausa) {
    pausa.addEventListener("click", function () {
      var parado = letreiro.classList.toggle("parado");
      pausa.setAttribute("aria-pressed", parado ? "true" : "false");
      pausa.setAttribute("aria-label", parado ? "Continuar o letreiro das áreas" : "Pausar o letreiro das áreas");
    });
  }

  /* Abas da Atuação.
     A versão anterior trocava o botão na hora e o conteúdo só depois de um
     temporizador de animação: quem clicava via a aba "Previdenciário" marcada
     com o texto de "Trabalhista" embaixo, e um segundo clique durante a
     animação era ignorado. Agora botão e conteúdo trocam juntos, no mesmo
     instante; a animação é só um esmaecer do painel que entra. */
  var abas = [].slice.call(document.querySelectorAll(".tab-btn"));
  var paineis = [].slice.call(document.querySelectorAll(".tab-panel"));
  if (abas.length && paineis.length) {
    var nomes = abas.map(function (a) { return a.dataset.tab; });
    document.querySelector(".tab-panels").classList.add("com-abas");
    var mostrar = function (nome, opcoes) {
      opcoes = opcoes || {};
      if (nomes.indexOf(nome) < 0) return;
      abas.forEach(function (a) {
        var escolhida = a.dataset.tab === nome;
        a.setAttribute("aria-selected", escolhida ? "true" : "false");
        a.tabIndex = escolhida ? 0 : -1;
        a.classList.toggle("active", escolhida);
        if (escolhida && opcoes.rolar && a.scrollIntoView) a.scrollIntoView({ block: "nearest", inline: "center" });
      });
      paineis.forEach(function (p) {
        var escolhido = p.dataset.panel === nome;
        p.hidden = !escolhido;
        p.classList.toggle("entrando", escolhido && !opcoes.semAnimar);
      });
      if (opcoes.endereco !== false) history.replaceState(null, "", "#" + nome);
    };
    abas.forEach(function (a, i) {
      a.addEventListener("click", function () { mostrar(a.dataset.tab, { rolar: true }); });
      a.addEventListener("keydown", function (e) {
        var para = { ArrowRight: i + 1, ArrowLeft: i - 1, Home: 0, End: abas.length - 1 }[e.key];
        if (para === undefined) return;
        e.preventDefault();
        var alvo = abas[(para + abas.length) % abas.length];
        mostrar(alvo.dataset.tab, { rolar: true });
        alvo.focus();
      });
    });
    var doEndereco = function () { return location.hash.slice(1); };
    var veioPorLink = nomes.indexOf(doEndereco()) >= 0;
    mostrar(veioPorLink ? doEndereco() : nomes[0], { semAnimar: true, endereco: false, rolar: veioPorLink });
    if (veioPorLink) {
      // Quem chega por /atuacao.html#criminal cai nas abas, não no topo.
      var faixa = document.getElementById("areas");
      if (faixa) faixa.scrollIntoView();
    }
    window.addEventListener("hashchange", function () {
      if (nomes.indexOf(doEndereco()) >= 0) mostrar(doEndereco(), { endereco: false, rolar: true });
    });
  }

  /* Páginas de área: os três artigos mais recentes da área, vindos do sistema
     (/artigos/da-area/<area>.json). Se a busca falhar, fica o link "Ver todos
     os artigos", que já está na página. */
  var lista = document.querySelector("[data-artigos-da-area]");
  if (lista && window.fetch) {
    fetch("/artigos/da-area/" + encodeURIComponent(lista.dataset.artigosDaArea) + ".json")
      .then(function (r) { return r.ok ? r.json() : { artigos: [] }; })
      .then(function (dados) {
        (dados.artigos || []).slice(0, 3).forEach(function (artigo) {
          // Só endereço do próprio site: nada que venha de fora vira link.
          if (typeof artigo.url !== "string" || artigo.url.indexOf("/artigos/") !== 0) return;
          var item = document.createElement("li"), link = document.createElement("a");
          link.href = artigo.url;
          [["small", artigo.tema], ["b", artigo.titulo], ["span", artigo.resumo]].forEach(function (parte) {
            if (!parte[1]) return;
            var el = document.createElement(parte[0]);
            el.textContent = parte[1];
            link.appendChild(el);
          });
          item.appendChild(link);
          lista.appendChild(item);
        });
      })
      .catch(function () {});
  }

  /* Brilhos do fundo descem um pouco mais devagar que a página. */
  var brilhos = document.querySelectorAll(".glow");
  if (brilhos.length && !menosMovimento) {
    document.addEventListener("scroll", function () {
      var y = window.scrollY;
      brilhos.forEach(function (el, i) { el.style.transform = "translate3d(0," + (y * (0.06 + i * 0.03)) + "px,0)"; });
    }, { passive: true });
  }

  /* Passagem suave entre as páginas do site. */
  document.addEventListener("click", function (e) {
    if (menosMovimento || e.defaultPrevented || e.button || e.metaKey || e.ctrlKey || e.shiftKey || e.altKey) return;
    var a = e.target.closest && e.target.closest("a[href]");
    if (!a || a.target === "_blank" || a.hasAttribute("download")) return;
    var url;
    try { url = new URL(a.getAttribute("href"), location.href); } catch (erro) { return; }
    if (url.origin !== location.origin) return;
    if (url.pathname === location.pathname && url.hash) return;
    e.preventDefault();
    document.body.classList.add("page-leaving");
    setTimeout(function () { location.href = a.href; }, 240);
  });
  /* Voltando pelo botão do navegador, a página vem da memória ainda
     "saindo" (transparente): sem isto ela ficava em branco. */
  window.addEventListener("pageshow", function () { document.body.classList.remove("page-leaving"); });
})();
