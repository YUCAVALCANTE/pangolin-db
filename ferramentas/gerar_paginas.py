"""Gera as páginas do Pangolin.db a partir do conteúdo: index.html (a casca do jogo), ementa/, aulas/ e 404.html.
As páginas estáticas trazem português e inglês (data-l); js/pagina.js mostra o idioma escolhido. Sem JavaScript, fica o português.
Uso: python3 ferramentas/gerar_paginas.py [--conferir]"""
import html, json, re, sys
from pathlib import Path
RAIZ = Path(__file__).resolve().parent.parent
C = json.loads((RAIZ / "conteudo/jogo.json").read_text(encoding="utf-8"))
S = json.loads((RAIZ / "conteudo/site.json").read_text(encoding="utf-8"))["mundos"]
V = 1  # versão do CSS: suba ao mudar css/
URL = "https://yucavalcante.com/pangolin-db/"
HORAS = 16
CSP = ("default-src 'self'; script-src 'self'; style-src 'self'; img-src 'self' data: https://*.goatcounter.com; font-src 'self'; "
       "connect-src 'self' https://mssudkzjvzbbdnlwnxso.supabase.co https://*.goatcounter.com; worker-src 'self'; object-src 'none'; base-uri 'self'; form-action 'none'")
e = lambda s: html.escape(str(s), quote=False)
def neg(s): return re.sub(r"``(.+?)``(?!`)|`(.+?)`", lambda m: f"<code>{(m.group(1) or m.group(2)).strip()}</code>", re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", e(s))).replace("R$ ", "R$\u00a0")
def rico(s):
    sai, lista, tag, cod = [], [], "ul", None
    for l in s.split("\n") + [""]:
        if l == "```" or cod is not None:
            if l != "```": cod.append(l)
            elif cod is None:
                cod = []
                if lista: sai.append(f"<{tag}>" + "".join(lista) + f"</{tag}>"); lista = []
            else: sai.append('<pre class="trecho" tabindex="0"><code>' + e("\n".join(cod)) + "</code></pre>"); cod = None
            continue
        m = re.match(r"(- |\d+\. )", l)
        if m: tag = "ul" if m.group(1) == "- " else "ol"; lista.append(f"<li>{neg(l[m.end():])}</li>"); continue
        if lista: sai.append(f"<{tag}>" + "".join(lista) + f"</{tag}>"); lista = []
        if l.strip(): sai.append(f"<p>{neg(l)}</p>")
    return "".join(sai)
def duas(tag, pt, en, cls="", f=neg):
    c = f' class="{cls}"' if cls else ""
    return f'<{tag}{c} data-l="pt">{f(pt)}</{tag}><{tag}{c} data-l="en" lang="en" hidden>{f(en)}</{tag}>'
def d(tag, o, cls="", f=neg):
    if isinstance(o, str): return f"<{tag}>{f(o)}</{tag}>"
    return duas(tag, o["pt"], o["en"], cls, f)
vai = lambda pt, en: f'<span data-l="pt">{neg(pt)}</span><span data-l="en" lang="en" hidden>{neg(en)}</span>'
QUEM = {"pangolin": ("Pangolin", "Pangolin"), "suri": ("Dona Suri", "Dona Suri"), "teo": ("Téo", "Téo"), "rejunte": ("Mestre Rejunte", "Mestre Rejunte")}
ATO = [(a["nome"]["pt"], a["nome"]["en"], a["frase"]["pt"], a["frase"]["en"]) for a in C["atos"]]
img = lambda r, nome, w, h, cls="", extra=' loading="lazy"': f'<img{f" class={chr(34)}{cls}{chr(34)}" if cls else ""} src="{r}img/{nome}" alt="" width="{w}" height="{h}"{extra}>'
PROV = {"@type": "Organization", "name": "Code Fauna", "url": "https://yucavalcante.com/code-fauna/"}

def cabeca(r, cam, titulo, desc, ld, tipo="website", jogo=False):
    assert len(titulo) <= 60 and len(desc) <= 155, (titulo, len(titulo), len(desc))
    u = URL + cam
    return f'''<!doctype html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{e(titulo)}</title>
<meta name="description" content="{html.escape(desc)}">
<meta name="theme-color" content="#f7f3ea">
<link rel="canonical" href="{u}">
<link rel="alternate" hreflang="pt-BR" href="{u}">
<link rel="icon" href="{r}img/favicon-32.png" type="image/png" sizes="32x32">
<link rel="apple-touch-icon" href="{r}img/apple-touch-icon.png">
<link rel="manifest" href="{r}manifest.webmanifest">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Code Fauna">
<meta property="og:title" content="{html.escape(titulo)}">
<meta property="og:description" content="{html.escape(desc)}">
<meta property="og:url" content="{u}">
<meta property="og:image" content="{URL}img/og.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="pt_BR">
<meta property="og:locale:alternate" content="en_US">
<meta name="twitter:card" content="summary_large_image">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<link rel="preload" href="{r}fontes/marcellus-latin-400-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{r}css/base.css?v={V}">
<link rel="stylesheet" href="{r}css/{"jogo" if jogo else "paginas"}.css?v={V}">
{"".join(f'<link rel="preload" href="img/{i}.webp" as="image">' for i in ("logo", "pangolin")) if jogo else ""}{f'<link rel="modulepreload" href="{r}js/jogo/app.js">' if jogo else f'<script src="{r}js/pagina.js" type="module"></script>'}
<script src="/code-fauna/js/medicao.js" defer></script>
</head>
'''
def topo(r, parte=1):
    return f'''<body>
<a class="pular" href="#conteudo">{vai("Pular para o conteúdo", "Skip to content")}</a>
<header class="topo"><div class="topo-in">
  <a class="voltar-cf" href="/code-fauna/" aria-label="Code Fauna"><span aria-hidden="true">‹</span><span class="vt">Code Fauna</span></a>
  <a class="marca" href="{r}">Pangolin.db</a>
  <div class="lang" role="group" aria-label="Idioma / Language"><button type="button" data-lang="pt" aria-pressed="true" aria-label="PT, português">PT</button><button type="button" data-lang="en" aria-pressed="false" aria-label="EN, English">EN</button></div>
</div></header>
<main id="conteudo" tabindex="-1" data-parte="{parte}">
'''
def pe(r):
    return f'''</main>
<footer class="rodape">
  <div class="faixa" aria-hidden="true"></div>
  <p>{vai("Pangolin.db faz parte da Code Fauna: jogos educacionais gratuitos e de código aberto, por Yury Cavalcante.", "Pangolin.db is part of Code Fauna: free, open source educational games by Yury Cavalcante.")}</p>
  <p class="links"><a href="{r}">{vai("Jogar", "Play")}</a><a href="{r}ementa/">{vai("Ementa", "Syllabus")}</a><a href="{r}aulas/">{vai("Aulas para ler", "Lessons to read")}</a><a href="/code-fauna/">{vai("Todos os jogos", "All games")}</a><a href="https://github.com/YUCAVALCANTE/pangolin-db">GitHub</a><a href="/code-fauna/privacidade/">{vai("Privacidade", "Privacy")}</a><a href="/code-fauna/termos/">{vai("Termos", "Terms")}</a></p>
</footer>
</body>
</html>
'''
def curso(u):
    return {"@context": "https://schema.org", "@type": "Course", "name": "Pangolin.db · Curso de bancos de dados NoSQL", "url": u, "image": URL + "img/og.jpg",
      "description": "Bancos de dados NoSQL na prática: documentos, índices, agregação, chave-valor, colunas largas, grafos, busca por texto e por vetores, réplicas, partições, cópia de segurança, acesso e LGPD, com as consultas rodando no navegador.",
      "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "educationalLevel": "Intermediário", "coursePrerequisites": "Ajuda saber um pouco de SQL: tabela, linha e consulta.",
      "teaches": ["NoSQL", "MongoDB", "Redis", "Apache Cassandra", "Neo4j", "modelagem de documentos", "índices", "agregação", "chave-valor", "colunas largas", "grafos", "busca vetorial", "replicação", "quórum", "particionamento", "cópia de segurança", "LGPD"],
      "provider": PROV, "author": {"@type": "Person", "name": "Yury Cavalcante", "url": "https://yucavalcante.com/"},
      "hasCourseInstance": {"@type": "CourseInstance", "courseMode": "Online", "courseWorkload": f"PT{HORAS}H"},
      "offers": {"@type": "Offer", "price": 0, "priceCurrency": "BRL", "category": "Free"},
      "syllabusSections": [{"@type": "Syllabus", "name": f"Mundo {m['numero']} · {S[m['numero'] - 1]['nome_pt']}", "description": m["tema"]["pt"]} for m in C["mundos"]]}
NM, NQ = len(C["mundos"]), len(C["ordem"])
saida = {}
# ---------- o jogo
lista = "\n".join(f'      <li><a href="aulas/{m["numero"]:02d}/">{e(S[m["numero"] - 1]["nome_pt"])}: {e(m["tema"]["pt"])}</a> ' + "; ".join(e(C["missoes"][i]["titulo"]["pt"]) for i in m["missoes"]) + "</li>" for m in C["mundos"])
saida["index.html"] = cabeca("", "", "Curso de NoSQL grátis em forma de jogo · Pangolin.db", "Aprenda NoSQL jogando: documentos, índices, chave-valor, colunas largas, grafos, vetores, réplicas e partições. Grátis, em português e inglês.", curso(URL), jogo=True) + f'''<body>
<a class="pular" href="#app">Pular para o conteúdo / Skip to content</a>
<header id="topo" class="topo"></header>
<main id="app" tabindex="-1">
  <div class="carregando">
    <h1>Pangolin.db: curso gratuito de bancos de dados NoSQL</h1>
    <p>O Mercado das Pedras cresceu demais para um só livro de registros. Com o Pangolin, um pangolim que monta mosaicos, você guarda dados em documentos, chaves, colunas e grafos, e aprende a escolher o banco certo para cada pergunta. São {NM} mundos, {NQ} missões, um projeto final e certificado gratuito, em português e inglês, sem instalar nada.</p>
    <p>Separando as pedras…</p>
    <ol>
{lista}
    </ol>
    <p><a href="ementa/">Ver a ementa completa</a></p>
  </div>
</main>
<noscript><p class="carregando">O jogo precisa de JavaScript. As <a href="aulas/">aulas para ler</a> funcionam sem ele.</p></noscript>
<script src="js/abrir.js"></script>
</body>
</html>
'''
# ---------- a ementa: o piso do mercado, com os doze mosaicos
def trecho(m):
    n = m["numero"]; w = S[n - 1]
    itens = "".join(f"<li>{d('span', C['missoes'][i]['titulo'])}</li>" for i in m["missoes"])
    return f'''<li class="trecho-em" id="mundo-{n}">
  <div class="te-arte">{img("../", f"cena-{n:02d}-pronto.webp", 1000, 720)}</div>
  <article><h3>{vai(f"{n:02d}. " + w["nome_pt"], f"{n:02d}. " + w["nome"])}</h3>
    {duas("p", m["tema"]["pt"], m["tema"]["en"], "te-tema")}
    <ul class="te-missoes">{itens}</ul>
    <p class="te-sabe"><b>{vai("Você sai sabendo", "You'll be able to")}</b> {d("span", m["sabe"])}</p>
    <a class="te-aula" href="../aulas/{n:02d}/">{vai(f"Ler a aula de {w['nome_pt']}", f"Read the {w['nome']} lesson")}</a>
  </article></li>'''
partes = ""
for a in range(1, len(ATO) + 1):
    ms = [m for m in C["mundos"] if m["ato"] == a]; x = ATO[a - 1]
    if not ms: continue  # rascunho
    partes += f'<section class="parte" data-parte="{a}" aria-labelledby="parte-{a}"><h2 id="parte-{a}">{vai(f"Parte {a}", f"Part {a}")} <b>{vai(x[0], x[1])}</b></h2>{duas("p", x[2], x[3], "parte-frase")}<ol start="{ms[0]["numero"]}">{"".join(trecho(m) for m in ms)}</ol></section>'
gente = [("pangolin", 1152, 704, "Pangolin", "Pangolin", "Pangolim e mosaicista. Antes de assentar uma pedra, pergunta quem vai procurar aquilo, e como.", "A pangolin and mosaic maker. Before setting a stone, he asks who will look for it, and how."),
 ("suri", 646, 798, "Dona Suri", "Dona Suri", "Musaranho, dona da maior banca. Quer tudo rápido, e sabe exatamente quais perguntas faz por dia.", "A shrew with the biggest stall. She wants everything fast, and knows exactly which questions she asks each day."),
 ("teo", 646, 798, "Téo", "Téo", "Calau entregador. Leva recados entre três cidades, e às vezes o recado chega atrasado.", "A hornbill who delivers. He carries messages between three towns, and sometimes the message arrives late."),
 ("rejunte", 684, 570, "Mestre Rejunte", "Mestre Rejunte", "Cágado e guardião do livro antigo. Defende a tabela, e muitas vezes tem razão.", "A terrapin, keeper of the old record book. He stands up for tables, and is often right.")]
cast = "".join(f'<li>{img("../", f"{g[0]}.webp", g[1], g[2])}<div><h3>{vai(g[3], g[4])}</h3>{duas("p", g[5], g[6])}</div></li>' for g in gente)
# quem vem do SQL: a mesma tarefa nas duas linguagens
EQUIV = [("Guardar um registro", "Store a record", "INSERT INTO pecas (nome, preco) VALUES ('vaso', 35)", "db.pecas.insertOne({ nome: 'vaso', preco: 35 })"),
 ("Filtrar", "Filter", "SELECT * FROM pecas WHERE preco < 40", "db.pecas.find({ preco: { $lt: 40 } })"),
 ("Escolher campos", "Choose fields", "SELECT nome, preco FROM pecas", "db.pecas.find({}, { nome: 1, preco: 1 })"),
 ("Ordenar e cortar", "Sort and cut", "ORDER BY preco DESC LIMIT 3", ".sort({ preco: -1 }).limit(3)"),
 ("Mudar um campo", "Change a field", "UPDATE pecas SET preco = 30 WHERE id = 7", "db.pecas.updateOne({ _id: 7 }, { $set: { preco: 30 } })"),
 ("Somar por grupo", "Add up by group", "SELECT banca, SUM(total) FROM pedidos GROUP BY banca", "db.pedidos.aggregate([{ $group: { _id: '$banca', total: { $sum: '$total' } } }])"),
 ("Filtrar depois da soma", "Filter after the sum", "HAVING SUM(total) > 80", "{ $match: { total: { $gt: 80 } } }"),
 ("Juntar", "Join", "LEFT JOIN clientes ON …", "{ $lookup: { from: 'clientes', … } }"),
 ("Criar índice", "Create an index", "CREATE INDEX ON pedidos (banca, dia)", "db.pedidos.createIndex({ banca: 1, dia: 1 })"),
 ("Ver o plano", "See the plan", "EXPLAIN SELECT …", ".explain('executionStats')")]
equiv = "".join(f"<tr><th scope='row'>{vai(a, b)}</th><td><code>{html.escape(c)}</code></td><td><code>{html.escape(x)}</code></td></tr>" for a, b, c, x in EQUIV)

perg = [("Preciso saber SQL?", "Do I need to know SQL?", 'Ajuda. Se você sabe o que é uma tabela, uma linha e uma consulta, pode começar. Se isso é novidade, o <a href="/mole-sql/">Mole.sql</a> ensina do zero.', 'It helps. If you know what a table, a row and a query are, you can start. If that is new, <a href="/mole-sql/">Mole.sql</a> teaches it from scratch.'),
 ("NoSQL é melhor que SQL?", "Is NoSQL better than SQL?", "Não. Cada um resolve um tipo de problema, e o curso tem missões em que a resposta certa é o banco relacional. O último mundo é sobre escolher e defender a escolha.", "No. Each solves a kind of problem, and the course has missions where the right answer is the relational database. The last world is about choosing and defending the choice."),
 ("Os bancos são de verdade?", "Are the databases real?", 'As consultas rodam no seu navegador, em motores pequenos que entendem a mesma escrita do MongoDB, do Redis, do Cassandra e do Neo4j. Cada consulta também rodou nos bancos de verdade, e as <a href="https://github.com/YUCAVALCANTE/pangolin-db/blob/main/docs/conferencia-bancos-reais.md">diferenças estão anotadas</a>.', 'The queries run in your browser, on small engines that understand the same syntax as MongoDB, Redis, Cassandra and Neo4j. Every query was also run on the real databases, and the <a href="https://github.com/YUCAVALCANTE/pangolin-db/blob/main/docs/conferencia-bancos-reais.md">differences are written down</a>.'),
 ("Preciso instalar ou pagar alguma coisa?", "Do I have to install or pay for anything?", "Não. Nada do que você escreve sai do aparelho. No projeto final você leva um arquivo pronto para rodar num MongoDB no seu computador, se quiser.", "No. Nothing you write leaves your device. The final project gives you a file ready to run on a MongoDB on your own computer, if you like."),
 ("Tem certificado?", "Is there a certificate?", f"Tem, gratuito, de {HORAS} horas, depois das {NQ} missões e do projeto final. É de conclusão de curso livre, e com a sua conta ganha um código de verificação.", f"Yes, a free {HORAS}-hour one, after the {NQ} missions and the final project. It certifies completion of an open course, and with your account it gets a verification code.")]
bruto = lambda s: s
LINHAS = [("a", "O banco está lento e precisa de um servidor maior.", "The database is slow and needs a bigger server.", "Um servidor maior lê os mesmos 1.200 pedidos, só que mais depressa. Amanhã serão 12 mil, e a demora volta.", "A bigger server reads the same 1,200 orders, only faster. Tomorrow there will be 12,000, and the wait comes back."),
 ("b", "Falta um índice por banca: o banco abriu todos os pedidos.", "There's no index by stall: the database opened every order.", "É isso! Com `createIndex({ banca: 1 })`, ele vai direto aos 34. No mundo 4 você vê as pedras lidas uma a uma e cria o índice.", "That's it! With `createIndex({ stall: 1 })`, it goes straight to the 34. In world 4 you see the stones read one by one and create the index."),
 ("c", "Documento é sempre mais lento que tabela.", "Documents are always slower than tables.", "Uma tabela sem índice também é lida inteira. O que muda a conta é o caminho até o dado, não o formato dele.", "A table with no index is read whole too. What changes the sum is the path to the data, not its shape.")]
linhas = "".join(f'<label><input type="radio" name="linha" value="{v}">{vai(p, i)}</label>' for v, p, i, _, _ in LINHAS)
porques = "".join(f'<p data-porque="{v}" data-l="pt" hidden>{neg(p)}</p><p data-porque="{v}" data-l="en" lang="en" hidden>{neg(i)}</p>' for v, _, _, p, i in LINHAS)
saida["ementa/index.html"] = cabeca("../", "ementa/", "Ementa: bancos de dados NoSQL · Pangolin.db", "Os 12 mundos do Pangolin.db: documentos, índices, chave-valor, colunas largas, grafos, vetores, réplicas, partições e LGPD.", curso(URL + "ementa/")) + topo("../") + f'''<section class="capa">
  <picture><source media="(max-width: 1100px)" srcset="../img/feira-cel.webp" width="1520" height="2034"><img class="capa-feira" src="../img/feira.webp" alt="" width="2750" height="1125"></picture>
  <div class="capa-tx">
    <h1>{img("../", "logo.webp", 1653, 353, "capa-logo", "")}<span class="visualmente-oculto">Pangolin.db: </span><span class="capa-h1">{vai("Bancos de dados NoSQL, na prática", "NoSQL databases, hands-on")}</span></h1>
    {duas("p", "Modele. Espalhe. Confie.", "Shape it. Spread it. Trust it.", "slogan")}
    {duas("p", "Em 12 mundos, você dá forma a documentos, lê só o que precisa, põe prazo no que envelhece, segue caminhos num grafo, espalha os dados por três cidades e defende a escolha do banco.", "Across 12 worlds, you shape documents, read only what you need, put a deadline on what goes stale, follow paths in a graph, spread the data over three towns and defend your choice of database.", "lead")}
    <p class="acoes"><a class="btn tinta" href="../">{vai("Começar a jogar", "Start playing")}</a><a class="btn vazado" href="#piso">{vai("Ver os 12 mundos", "See the 12 worlds")}</a></p>
  </div>
  {img("../", "pangolin-explica.webp", 1152, 704, "capa-bicho", "")}
</section>
<ul class="fatos"><li><b>{NQ}</b> {vai("missões", "missions")}</li><li><b>{HORAS} h</b> {vai("de curso", "of course")}</li><li><b>PT · EN</b> {vai("nos dois idiomas", "in both languages")}</li><li><b>R$ 0</b> {vai("com certificado", "certificate included")}</li></ul>
<section class="papel prova" aria-labelledby="prova-t">
  <h2 id="prova-t">{vai("Experimente: a consulta que leu demais", "Try it: the query that read too much")}</h2>
  {duas("p", "Dona Suri pediu os pedidos da banca 12. O banco devolveu **34** e, para isso, leu **1.200**. O que aconteceu?", "Dona Suri asked for stall 12's orders. The database returned **34** and read **1,200** to do it. What happened?")}
  <div data-prova><fieldset class="linhas"><legend class="visualmente-oculto">{vai("Escolha a explicação", "Choose the explanation")}</legend>{linhas}</fieldset><div class="porques" aria-live="polite">{duas("p", "Toque em uma resposta para ver o porquê.", "Tap an answer to see why.", "toque")}{porques}</div></div>
</section>
<div id="piso" class="livro-em">{partes}</div>
<section class="papel projeto-em"><div>
  <p class="kicker">{vai("Projeto final", "Final project")}</p><h2>{d("span", C["projeto"]["titulo"])}</h2>
  {duas("p", "A Praça do Rio abre em um mês, e ninguém desenhou os dados. São doze passos sem dica: perguntas, modelo, índice, distribuição, falha, exclusão de dados pessoais e a defesa da escolha.", "River Plaza opens in a month, and nobody has designed the data. Twelve steps with no hints: questions, model, index, distribution, failure, deleting personal data and defending the choice.")}
  {duas("p", "Com **75 pontos** e os passos essenciais certos, o certificado é seu.", "With **75 points** and the essential steps right, the certificate is yours.")}</div>
  {img("../", "selos/projeto.webp", 240, 240)}
</section>
<section class="turma" aria-labelledby="turma-t"><h2 id="turma-t">{vai("Quem trabalha no mercado com você", "Who works in the market with you")}</h2><ul>{cast}</ul></section>
<section class="papel equiv"><h2>{vai("Já conhece SQL?", "Already know SQL?")}</h2>{duas("p", "A mesma tarefa nas duas escritas. A diferença grande não está aqui: está em decidir o que mora junto no mesmo documento.", "The same task in both languages. The big difference isn't here: it's in deciding what lives together in the same document.")}<div class="tab-rolagem" tabindex="0" role="region" aria-label="SQL e MongoDB / SQL and MongoDB"><table class="tab-papel"><thead><tr><th scope="col">{vai("Tarefa", "Task")}</th><th scope="col">SQL</th><th scope="col">MongoDB</th></tr></thead><tbody>{equiv}</tbody></table></div></section>
<section class="papel perguntas"><h2>{vai("Perguntas antes de começar", "Questions before you start")}</h2>{"".join(f"<details><summary>{vai(q[0], q[1])}</summary>{duas('p', q[2], q[3], f=bruto)}</details>" for q in perg)}
  <p class="acoes"><a class="btn tinta grande" href="../">{vai("Começar pelo mundo 1", "Start with world 1")}</a></p></section>
''' + pe("../")

# ---------- aulas para ler
def pergunta(x):
    """A pergunta de revisão da missão, com as três respostas e a explicação fechada."""
    q = x["revisao"][0]
    return f'''<div class="aula-pergunta"><p class="ap-q">{d("span", q["enunciado"])}</p><ol type="A">{"".join(f"<li>{d('span', o['texto'])}</li>" for o in q["opcoes"])}</ol><details><summary>{vai("Pense antes de abrir a resposta", "Think before opening the answer")}</summary>{"".join(f"<p><strong>{'ABC'[k]}.</strong> {d('span', o['texto'])}</p>" for k, o in enumerate(q["opcoes"]) if o.get("certa"))}{d("div", q["explica"], "", rico)}</details></div>'''
def aula(m):
    n = m["numero"]; w = S[n - 1]; nome = w["nome_pt"]; corpo = ""
    for k, i in enumerate(m["missoes"], 1):
        x = C["missoes"][i]; q = x["quem"]
        termos = "".join(f'<dt>{d("span", t["t"])}</dt><dd>{d("span", t["d"])}</dd>' for t in x["termos"])
        corpo += f'''<section class="papel aula-parte" id="{i}">
  <p class="kicker">{vai(f"Parte {k} de {len(m['missoes'])}", f"Part {k} of {len(m['missoes'])}")}</p><h2>{d("span", x["titulo"])}</h2>
  <div class="fala"><img class="fala-ret" src="../../img/retrato-{q}.webp" alt="" width="200" height="200" loading="lazy"><div class="fala-papel"><p class="fala-quem">{vai(*QUEM[q])}</p>{d("div", x["abertura"], "", rico)}</div></div>
  {d("div", x["ideia"], "aula-ideia", rico)}
  {pergunta(x)}
  <div class="aula-termos"><h3>{vai("Palavras novas", "New words")}</h3><dl>{termos}</dl></div>
  <p class="aula-regra"><b>{vai("Para o caderno", "For the notebook")}</b> {d("span", x["regra"])}</p>
  <p><a class="btn vazado mini" href="../../#/missao/{i}">{vai("Praticar no jogo", "Practise in the game")}</a></p>
</section>'''
    ant = f'<a class="btn vazado" href="../{n-1:02d}/">{vai("‹ " + S[n-2]["nome_pt"], "‹ " + S[n-2]["nome"])}</a>' if n > 1 else ""
    prox = f'<a class="btn tinta" href="../{n+1:02d}/">{vai(S[n]["nome_pt"] + " ›", S[n]["nome"] + " ›")}</a>' if n < NM else f'<a class="btn tinta" href="../../">{vai("Começar a jogar", "Start playing")}</a>'
    u = f"aulas/{n:02d}/"
    ld = {"@context": "https://schema.org", "@type": "LearningResource", "name": f"{nome}: {m['tema']['pt']}", "url": URL + u, "inLanguage": ["pt-BR", "en"], "isAccessibleForFree": True, "learningResourceType": "Aula", "teaches": m["tema"]["pt"], "image": URL + "img/og.jpg",
          "isPartOf": {"@type": "Course", "name": "Pangolin.db · Curso de bancos de dados NoSQL", "url": URL, "description": "Curso gratuito de bancos de dados NoSQL.", "provider": PROV}, "provider": PROV}
    tit = f"{nome}: {m['tema']['pt'].rstrip('.')} · Pangolin.db"
    if len(tit) > 60: tit = f"{nome} · Bancos de dados NoSQL · Pangolin.db"
    desc = f"Aula grátis, {n} de 12: bancos de dados NoSQL. " + w["missao"]["pt"].replace("**", "")
    saida[u + "index.html"] = cabeca("../../", u, tit, desc[:155], ld, "article") + topo("../../", m["ato"]) + f'''<div class="pagina larga">
  <a class="voltar" href="../">{vai("‹ Todas as aulas", "‹ All lessons")}</a>
  <header class="aula-capa papel"><div><p class="kicker">{vai(f"Aula {n} de {NM}", f"Lesson {n} of {NM}")}</p><h1>{vai(nome, w["nome"])}</h1>{duas("p", m["tema"]["pt"], m["tema"]["en"], "lead")}{d("p", w["missao"])}</div>{img("../../", f"cena-{n:02d}-pronto.webp", 1000, 720, "", "")}</header>
{corpo}
  <p class="acoes aula-nav">{ant}{prox}</p>
</div>''' + pe("../../")
for m in C["mundos"]: aula(m)
indice = "".join(f'<li><a href="{m["numero"]:02d}/">{img("../", f"cena-{m['numero']:02d}-pronto.webp", 1000, 720)}<b>{m["numero"]}. {vai(S[m["numero"]-1]["nome_pt"], S[m["numero"]-1]["nome"])}</b>{duas("small", m["tema"]["pt"], m["tema"]["en"])}</a></li>' for m in C["mundos"])
saida["aulas/index.html"] = cabeca("../", "aulas/", "Aulas de NoSQL para ler · Pangolin.db", "As 12 aulas do Pangolin.db em texto: documentos, índices, chave-valor, colunas largas, grafos, vetores, réplicas e partições.",
    {"@context": "https://schema.org", "@type": "ItemList", "name": "Aulas do Pangolin.db", "itemListElement": [{"@type": "ListItem", "position": m["numero"], "name": S[m["numero"]-1]["nome_pt"], "url": f"{URL}aulas/{m['numero']:02d}/"} for m in C["mundos"]]}) + topo("../") + f'''<div class="pagina larga"><header class="papel"><h1>{vai("As aulas do mercado", "The market lessons")}</h1>{duas("p", "As mesmas lições do jogo, para ler com calma ou imprimir. A prática, com os quatro bancos e as simulações, fica no jogo.", "The same lessons as the game, to read at your own pace or print. The practice, with the four databases and the simulations, is in the game.", "lead")}<p class="acoes"><a class="btn tinta" href="../">{vai("Começar a jogar", "Start playing")}</a><a class="btn vazado" href="../ementa/">{vai("Ver a ementa", "See the syllabus")}</a></p></header>
<ol class="indice">{indice}</ol></div>''' + pe("../")
# ---------- 404 (caminhos absolutos: ela aparece em qualquer endereço)
B = "/pangolin-db/"
saida["404.html"] = cabeca(B, "404.html", "Página não encontrada · Pangolin.db", "Esta página não existe.", {"@context": "https://schema.org", "@type": "WebPage", "name": "404"}).replace('<link rel="canonical" href="' + URL + '404.html">', '<meta name="robots" content="noindex">') + topo(B) + f'''<div class="pagina"><section class="papel perdida">{img(B, "pangolin-preocupa.webp", 1152, 704, "", "")}<div><p class="kicker">404</p><h1>{vai("Esta pedra não está no mosaico", "This stone isn't in the mosaic")}</h1>{duas("p", "O endereço pode ter uma letra trocada. O Pangolin já olhou nas quatro partes.", "The address may have one letter swapped. Pangolin has checked all four parts.")}<p class="acoes"><a class="btn tinta" href="{B}">{vai("Voltar ao mercado", "Back to the market")}</a><a class="btn vazado" href="{B}aulas/">{vai("Ver as aulas", "See the lessons")}</a></p></div></section></div>''' + pe(B)

errado = []
for cam, txt in saida.items():
    f = RAIZ / cam
    if "--conferir" in sys.argv:
        if not f.exists() or f.read_text(encoding="utf-8") != txt: errado.append(cam)
    else:
        f.parent.mkdir(parents=True, exist_ok=True); f.write_text(txt, encoding="utf-8")
if errado: sys.exit("fora de dia (rode python3 ferramentas/gerar_paginas.py): " + ", ".join(errado))
print(f"{len(saida)} páginas " + ("em dia" if "--conferir" in sys.argv else "geradas"))
