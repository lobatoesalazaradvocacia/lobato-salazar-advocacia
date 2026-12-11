/* Mensagem pronta em todo botão de WhatsApp do site (dono, 20/11/2026: "em
   qualquer ponto que a pessoa clicar no WhatsApp, deixa uma mensagem [...] se
   ela tá em artigos trabalhistas, vai mais o cara trabalhista").

   Cada link já sai da página com a mensagem certa (o montar.py escreve), então
   funciona mesmo sem este arquivo. Aqui ficam duas coisas que só dá para saber
   na hora do clique: na página de Atuação, o botão geral leva a área da aba
   aberta; e o clique é contado no contador de visitas, com a área.
   As páginas de artigos e a calculadora (que são do sistema) montam a mensagem
   delas no servidor. */
(function () {
  var AREAS = {
    trabalhista: "Direito Trabalhista", previdenciario: "Direito Previdenciário", civel: "Direito Cível",
    familia: "Direito de Família", criminal: "Direito Criminal"
  };
  function areaDoLink(link) {
    // 1º a área escrita no próprio botão; 2º a aba aberta na Atuação; 3º a área da página.
    if (link.dataset.area) return link.dataset.area;
    var aba = document.querySelector('.tab-btn[aria-selected="true"]');
    if (aba) return aba.dataset.tab;
    return document.body.dataset.area || "";
  }
  document.addEventListener("click", function (evento) {
    var link = evento.target.closest && evento.target.closest('a[href*="wa.me/"]');
    if (!link) return;
    var area = areaDoLink(link);
    var url = new URL(link.href);
    url.searchParams.set("text", "Olá! Vi o site da Lobato & Salazar Advocacia e tenho interesse em "
      + (AREAS[area] ? "atendimento em " + AREAS[area] + "." : "um atendimento."));
    link.href = url.toString();
    // Conta o clique no contador de visitas (Umami, estatisticas.lobatoesalazar.cloud).
    // Se o contador não carregou (bloqueador de anúncio), o WhatsApp abre do mesmo jeito.
    try { if (window.umami && window.umami.track) window.umami.track("whatsapp", { area: area || "geral" }); } catch (e) {}
  }, true);
})();
