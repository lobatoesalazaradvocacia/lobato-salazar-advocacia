#!/usr/bin/env python3
"""Monta as páginas do site a partir da pasta fonte/.

Por que existe (11/12/2026): o site eram três páginas soltas, cada uma com a
sua cópia do menu, do rodapé e do estilo. As cópias se afastaram — a Equipe
perdeu "Escritório" no menu, cada rodapé tinha uma lista de links — e o texto
de uma área aparecia em mais de um lugar. Agora o menu, o rodapé e a moldura
ficam em fonte/base.html, o texto das áreas em fonte/areas.py, e este arquivo
escreve as páginas prontas na raiz, que é o que o servidor entrega.

    python3 montar.py             escreve as páginas
    python3 montar.py --conferir  não escreve; avisa se alguma página da raiz
                                  não bate com a fonte (alguém editou à mão)

Só Python puro, sem instalar nada. A VPS não roda isto: ela só baixa o que
está no main. Por isso as páginas montadas vão junto no commit.
"""
import hashlib
import html
import re
import sys
from pathlib import Path
from urllib.parse import quote

RAIZ = Path(__file__).resolve().parent
FONTE = RAIZ / "fonte"
sys.path.insert(0, str(FONTE))
from areas import AREAS  # noqa: E402

SITE = "https://lobatoesalazar.cloud"
WHATSAPP = "https://wa.me/5598985246601"

# O menu é um só, na ordem em que aparece no topo e no rodapé.
MENU = [
    ("atuacao", "Atuação", "/atuacao.html"),
    ("artigos", "Artigos", "/artigos/"),
    ("calculadora", "Calculadora", "/artigos/calculadora-de-rescisao/"),
    ("equipe", "Equipe", "/equipe.html"),
    ("escritorio", "Escritório", "/#escritorio"),
    ("contato", "Contato", "/#contato"),
]

ICONES = {
    "icone_instagram": '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><rect x="3" y="3" width="18" height="18" rx="5" stroke="currentColor" stroke-width="1.6"/><circle cx="12" cy="12" r="4.2" stroke="currentColor" stroke-width="1.6"/><circle cx="17.3" cy="6.7" r="1.1" fill="currentColor"/></svg>',
    "icone_whatsapp": '<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 3C9.1 3 3.5 8.6 3.5 15.5c0 2.4.7 4.7 1.9 6.6L3 29l7.1-2.3c1.8 1 3.8 1.5 5.9 1.5 6.9 0 12.5-5.6 12.5-12.5S22.9 3 16 3Z" fill="#12200E"/><path d="M22.3 18.6c-.3-.2-1.9-1-2.2-1.1-.3-.1-.5-.2-.7.1-.2.3-.8 1-1 1.2-.2.2-.4.2-.7.1-.3-.2-1.4-.5-2.6-1.6-1-.9-1.6-2-1.8-2.3-.2-.3 0-.5.1-.6.1-.1.3-.4.5-.5.1-.2.2-.3.3-.5.1-.2 0-.4 0-.5-.1-.2-.7-1.7-1-2.3-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.4s1.1 2.8 1.2 3c.1.2 2.2 3.4 5.3 4.7.7.3 1.3.5 1.8.6.7.2 1.4.2 1.9.1.6-.1 1.9-.8 2.1-1.5.3-.7.3-1.4.2-1.5-.1-.1-.3-.2-.6-.3Z" fill="#F5CEA7"/></svg>',
    "icone_whatsapp_liso": '<svg viewBox="0 0 32 32" fill="none" aria-hidden="true"><path d="M16 3C9.1 3 3.5 8.6 3.5 15.5c0 2.4.7 4.7 1.9 6.6L3 29l7.1-2.3c1.8 1 3.8 1.5 5.9 1.5 6.9 0 12.5-5.6 12.5-12.5S22.9 3 16 3Z" stroke="currentColor" stroke-width="2.2" stroke-linejoin="round"/></svg>',
    "icone_telefone": '<svg viewBox="0 0 24 24" fill="none" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2Z" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round"/></svg>',
}

AREA = {a["chave"]: a for a in AREAS}


def e(texto):
    """Texto → HTML seguro (o texto das áreas tem aspas e &)."""
    return html.escape(texto, quote=True)


def wa(area=""):
    """Link do WhatsApp já com a mensagem pronta (dono, 20/11/2026): quem
    atende fica sabendo a área antes de a pessoa escrever. A frase é a mesma
    que o assets/whatsapp.js e o sistema (apps/artigos/publico.py) usam."""
    frase = "Olá! Vi o site da Lobato & Salazar Advocacia e tenho interesse em "
    frase += f"atendimento em {AREA[area]['nome_completo']}." if area else "um atendimento."
    return f"{WHATSAPP}?text={quote(frase)}"


def destino_da_area(area):
    """Para onde o cartão e o letreiro levam: a página da área, se ela tem
    uma; senão, a aba dela na Atuação."""
    return "/" + area["pagina"]["arquivo"] if area.get("pagina") else f"/atuacao.html#{area['chave']}"


def menu(ativo, recuo):
    linhas = []
    for chave, nome, destino in MENU:
        marca = ' aria-current="page"' if chave == ativo else ""
        linhas.append(f'{recuo}<a href="{destino}"{marca}>{nome}</a>')
    return "\n".join(linhas)


def perguntas(area, recuo):
    return "\n".join(
        f'{recuo}<details class="faq-item">\n{recuo}  <summary>{e(p)}</summary>\n'
        f'{recuo}  <div class="answer">{e(r)}</div>\n{recuo}</details>'
        for p, r in area["perguntas"])


def letreiro():
    """As áreas duas vezes: a segunda cópia só existe para o letreiro girar
    sem emenda, por isso fica fora do teclado e do leitor de tela."""
    def volta(extra):
        return "".join(
            f'<a href="{destino_da_area(a)}"{extra}>'
            f'{"Criminal · Júri e Lei de Drogas" if a["chave"] == "criminal" else a["nome"]}</a>' for a in AREAS)
    return "      " + volta("") + "\n      " + volta(' tabindex="-1" aria-hidden="true"')


def cartoes_das_areas():
    """Cada cartão do início tem dois caminhos com nome próprio: saber mais
    da área e falar no WhatsApp já dizendo a área. ("Saiba mais" repetido
    cinco vezes, para cinco destinos, não diz nada a quem usa leitor de tela.)"""
    blocos = []
    for a in AREAS:
        blocos.append(f"""      <li><article class="area-chip">
        <span class="num" aria-hidden="true">{a['numero']}</span>
        <h3>{a['nome']}</h3>
        <p>{e(a['resumo'])}</p>
        <div class="acoes">
          <a class="link-ouro" href="{destino_da_area(a)}">Saiba mais <span class="so-leitor">sobre {a['nome_completo']}</span></a>
          <a class="link-ouro" href="{wa(a['chave'])}" data-area="{a['chave']}" target="_blank" rel="noopener">Falar com o advogado <span class="so-leitor">de {a['nome_completo']} pelo WhatsApp</span></a>
        </div>
      </article></li>""")
    return "\n".join(blocos)


def abas():
    return "\n".join(
        f'      <button class="tab-btn" type="button" role="tab" id="aba-{a["chave"]}" data-tab="{a["chave"]}" '
        f'aria-controls="{a["chave"]}" aria-selected="false">{a["nome"]}</button>' for a in AREAS)


def paineis():
    blocos = []
    for a in AREAS:
        topicos = "\n".join(f'        <div class="topic"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in a["topicos"])
        pagina = f'\n        <a class="link-ouro" href="{destino_da_area(a)}">Ver a página de {a["nome_completo"]}</a>' if a.get("pagina") else ""
        calculadora = """
      <div class="calc-cta">
        <div>
          <h3>Calculadora de rescisão</h3>
          <p>Saiu do emprego? Veja em um minuto uma estimativa do que a empresa deve pagar: saldo de salário, aviso prévio, 13º, férias e FGTS. Gratuito, sem cadastro.</p>
        </div>
        <a class="btn btn-gold" href="/artigos/calculadora-de-rescisao/">Calcular a rescisão</a>
      </div>""" if a.get("calculadora") else ""
        blocos.append(f"""    <div class="tab-panel" role="tabpanel" id="{a['chave']}" data-panel="{a['chave']}" aria-labelledby="aba-{a['chave']}">
      <div class="area-head"><span class="num" aria-hidden="true">{a['numero']}</span><h2>{a['nome']}</h2></div>
      <p class="area-intro">{e(a['intro'])}</p>
      <div class="area-acoes">
        <a class="btn btn-gold" href="{wa(a['chave'])}" data-area="{a['chave']}" target="_blank" rel="noopener">Falar sobre um caso de {a['nome_completo']}</a>{pagina}
        <a class="link-ouro" href="/artigos/?area={a['chave']}">Ler artigos de {a['nome_completo']}</a>
      </div>
      <div class="topic-grid">
{topicos}
      </div>{calculadora}
      <div class="faq">
        <h3 class="faq-label">Perguntas frequentes de {a['nome_completo']}</h3>
{perguntas(a, "        ")}
      </div>
    </div>""")
    return "\n\n".join(blocos)


def pagina_de_area(a):
    p = a["pagina"]
    alerta = ""
    if p.get("alerta"):
        titulo, texto = p["alerta"]
        alerta = f"""    <div class="alerta">
      <div><h2>{e(titulo)}</h2><p>{e(texto)}</p></div>
      <a class="btn btn-gold" href="tel:+5598985246601">Ligar: (98) 98524-6601</a>
    </div>"""
    calculadora = ('      <a class="btn btn-line" href="/artigos/calculadora-de-rescisao/">Calcular a rescisão</a>'
                   if a.get("calculadora") else "")
    return preencher((FONTE / "area.html").read_text(encoding="utf-8"), {
        "chave": a["chave"], "nome": a["nome"], "nome_completo": a["nome_completo"],
        "chamada": e(p["chamada"]), "wa_da_area": wa(a["chave"]), "alerta": alerta,
        "botao_da_calculadora": calculadora,
        "situacoes": "\n".join(f'      <div class="topic situacao"><h3>{e(t)}</h3><p>{e(d)}</p></div>' for t, d in p["situacoes"]),
        "trazer": "\n".join(f"          <li>{e(i)}</li>" for i in p["trazer"]),
        "esperar": "\n".join(f"          <li>{e(i)}</li>" for i in p["esperar"]),
        "nota": e(p["nota"]), "perguntas": perguntas(a, "      "),
    })


def preencher(modelo, valores):
    """Troca {{nome}} pelo valor. Marca desconhecida é erro: melhor parar aqui
    do que publicar uma página com "{{alguma_coisa}}" à mostra."""
    def troca(m):
        nome = m.group(1)
        if nome == "wa":
            return wa()
        if nome not in valores:
            raise SystemExit(f"montar.py: marca desconhecida {{{{{nome}}}}}")
        return valores[nome]
    return re.sub(r"\{\{([a-z_]+)\}\}", troca, modelo)


def versao():
    """Muda quando o estilo ou o script mudam, para o navegador de quem já
    visitou o site não ficar com o arquivo antigo guardado."""
    conteudo = b"".join((RAIZ / "assets" / n).read_bytes() for n in ("site.css", "site.js", "whatsapp.js"))
    return hashlib.sha256(conteudo).hexdigest()[:10]


def pagina(arquivo, corpo, titulo, descricao, ativo="", area="", titulo_curto="", indexar=True, verificacao=""):
    caminho = "/" if arquivo == "index.html" else "/" + arquivo
    indexacao = (f'<link rel="canonical" href="{SITE}{caminho}">' if indexar
                 else '<meta name="robots" content="noindex">')
    return arquivo, preencher((FONTE / "base.html").read_text(encoding="utf-8"), {
        "titulo": e(titulo), "titulo_curto": e(titulo_curto or titulo), "descricao": e(descricao),
        "caminho": caminho, "indexacao": indexacao, "verificacao": verificacao,
        "area_da_pagina": f' data-area="{area}"' if area else "",
        "menu": menu(ativo, "      "), "menu_do_rodape": menu("", "      "),
        "corpo": corpo.rstrip("\n"), "v": versao(), **ICONES,
    })


def paginas():
    fonte = lambda nome, **v: preencher((FONTE / nome).read_text(encoding="utf-8"), v)
    yield pagina(
        "index.html", fonte("inicio.html", letreiro=letreiro(), cartoes_das_areas=cartoes_das_areas()),
        "Lobato & Salazar Advocacia · São Luís, MA", titulo_curto="Lobato & Salazar Advocacia",
        descricao="Escritório de advocacia em São Luís, MA. Atuação completa em Direito Trabalhista, Previdenciário, Cível, Família e Criminal, sob a mesma equipe do início ao fim.",
        verificacao='<meta name="google-site-verification" content="XrxgIZiAqJov7oNxkRE3M0gB68zOzYeu-JdsK_SxGuY">')
    yield pagina(
        "atuacao.html", fonte("atuacao.html", abas=abas(), paineis=paineis()),
        "Áreas de Atuação · Lobato & Salazar Advocacia", ativo="atuacao",
        descricao="Áreas de atuação da Lobato & Salazar Advocacia em São Luís, MA: Trabalhista, Previdenciário, Cível, Família e Criminal, com perguntas frequentes de cada uma.")
    yield pagina(
        "equipe.html", fonte("equipe.html"), "Equipe · Lobato & Salazar Advocacia", ativo="equipe",
        descricao="Conheça os advogados da Lobato & Salazar Advocacia em São Luís, MA: formação, OAB e áreas de atuação de cada sócio.")
    for a in AREAS:
        if a.get("pagina"):
            yield pagina(a["pagina"]["arquivo"], pagina_de_area(a),
                         f"{a['nome_completo']} · Lobato & Salazar Advocacia", ativo="atuacao", area=a["chave"],
                         descricao=a["pagina"]["descricao"])
    yield pagina("404.html", fonte("nao-encontrada.html"), "Página não encontrada · Lobato & Salazar Advocacia",
                 descricao="O endereço não existe no site da Lobato & Salazar Advocacia.", indexar=False)


def mapa_do_site(arquivos):
    """Lista de páginas para o Google. Os artigos têm a lista deles, feita pelo
    sistema (/artigos/sitemap.xml)."""
    linhas = ['<?xml version="1.0" encoding="UTF-8"?>', '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
    for arquivo in arquivos:
        if arquivo == "404.html":
            continue
        caminho = "/" if arquivo == "index.html" else "/" + arquivo
        prioridade = "1.0" if arquivo == "index.html" else "0.9" if arquivo != "equipe.html" else "0.8"
        linhas += ["  <url>", f"    <loc>{SITE}{caminho}</loc>", "    <changefreq>monthly</changefreq>",
                   f"    <priority>{prioridade}</priority>", "  </url>"]
    linhas += ["  <url>", f"    <loc>{SITE}/artigos/</loc>", "    <changefreq>weekly</changefreq>",
               "    <priority>0.8</priority>", "  </url>", "</urlset>", ""]
    return "sitemap-paginas.xml", "\n".join(linhas)


def main():
    conferir = "--conferir" in sys.argv
    saidas = list(paginas())
    saidas.append(mapa_do_site([arquivo for arquivo, _ in saidas]))
    diferentes = []
    for arquivo, conteudo in saidas:
        destino = RAIZ / arquivo
        atual = destino.read_text(encoding="utf-8") if destino.exists() else None
        if atual != conteudo:
            diferentes.append(arquivo)
            if not conferir:
                destino.write_text(conteudo, encoding="utf-8")
    if conferir and diferentes:
        raise SystemExit("Não batem com a fonte (rode python3 montar.py): " + ", ".join(diferentes))
    print(("Tudo confere: " if conferir else "Montadas: ") + ", ".join(arquivo for arquivo, _ in saidas)
          + ("" if conferir or not diferentes else f"  (mudaram: {', '.join(diferentes)})"))


if __name__ == "__main__":
    main()
