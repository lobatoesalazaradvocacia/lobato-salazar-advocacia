# Lobato & Salazar Advocacia

Site institucional do escritório Lobato & Salazar Advocacia — São Luís/MA.
Publicado em https://lobatoesalazar.cloud/

- Trabalhista, Previdenciário, Cível, Família e Criminal (Júri e Lei de Drogas)
- Advogados: Miguel Victor Carvalho Lobato (OAB/MA 28.210) e Valdenice Farias de Sousa Salazar (OAB/MA 29.357)

## Como o site é feito

As páginas da raiz (`index.html`, `atuacao.html`, `equipe.html`,
`direito-*.html`, `404.html`) são **montadas**. Não edite essas páginas: a
próxima montagem apaga a mudança.

```
fonte/base.html             a moldura: cabeça da página, menu, rodapé, WhatsApp
fonte/areas.py              o texto das cinco áreas (abas, cartões e páginas de área)
fonte/inicio.html           o miolo do início
fonte/atuacao.html          o miolo da Atuação (as abas saem de areas.py)
fonte/area.html             o molde das páginas de área
fonte/equipe.html           o miolo da Equipe
fonte/nao-encontrada.html   a página de endereço que não existe
assets/site.css             o estilo de todas as páginas
assets/site.js              menu, abas, letreiro, passagem entre páginas
assets/whatsapp.js          a mensagem pronta do WhatsApp e a contagem do clique
montar.py                   junta tudo e escreve as páginas
```

Depois de mudar qualquer coisa em `fonte/` ou em `assets/`:

```bash
python3 montar.py
```

```bash
python3 montar.py --conferir
```

O primeiro escreve as páginas; o segundo só confere se as páginas da raiz
batem com a fonte. As páginas montadas vão junto no commit: a VPS não monta
nada, só baixa o `main` a cada 5 minutos.

Por que é assim (11/12/2026): eram três páginas soltas, cada uma com a sua
cópia do menu, do rodapé e do estilo. As cópias se afastaram — a Equipe ficou
sem "Escritório" no menu, cada rodapé tinha uma lista — e o texto de uma área
morava em dois lugares.

## O que não é deste repositório

`/artigos/` e a calculadora de rescisão são páginas do sistema
(`sistema-lobato-salazar`, pasta `apps/artigos/`), entregues neste mesmo
domínio. Elas têm a própria cópia do menu e do rodapé em
`apps/artigos/templates/artigos/publico_base.html`: mudou o menu aqui, mude lá.

## Regras do conteúdo (Provimento 205/2021 do CFOAB)

Informação em linguagem simples. Sem promessa de resultado, sem valor de
honorários, sem "especialista" (use "atuação em"), sem caso concreto de
cliente, sem depoimento que revele resultado, sem número que não se possa
provar. Nada de texto de rascunho no ar ("em breve", "foto a ser adicionada").

## Pendências que dependem do escritório

- **Valdenice**: foto (mesmo fundo e luz da do Miguel), frase de
  posicionamento, formação e áreas. Quando chegar: salvar a foto em
  `assets/team-valdenice.jpg`; em `fonte/equipe.html`, trocar
  `partner sem-foto` por `partner` e o brasão pela foto (como o bloco do
  Miguel); em `fonte/inicio.html`, trocar o monograma "VS" e o brasão pela foto.
- **Fotos do escritório** para a seção "O escritório" do início.
- **E-mail do domínio**: o site mostra o Gmail. Trocar só depois que uma caixa
  como `contato@lobatoesalazar.cloud` existir e estiver sendo lida.
