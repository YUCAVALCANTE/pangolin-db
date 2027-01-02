"""Pangolin.db: peças para escrever o conteúdo das missões em Python (PT e EN lado a lado).
Os arquivos ato1.py … ato4.py usam estas funções; gerar_conteudo.py junta tudo em conteudo/jogo.json.

O código das consultas é escrito uma vez, com nomes em português, dentro de cod(...). A versão em inglês sai do glossário
(ferramentas/glossario.txt), palavra por palavra (banca vira stall). Comentários e frases vão entre «português|inglês».
Nenhuma resposta de banco é digitada: o jogo roda a consulta na hora, e aqui o mesmo motor (js/motor, pelo Node) confere que cada
solução passa, que cada código inicial falha e que cada número pedido é o que o motor mede, nos dois idiomas."""
import atexit, json, re, subprocess
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parent

GLOSS = dict(x.split("=") for x in (AQUI / "glossario.txt").read_text(encoding="utf-8").split())
IGUAIS = set((AQUI / "nomes_bancos.txt").read_text(encoding="utf-8").split())
_ID = re.compile(r"\\(?:x[0-9a-f]{2}|[nt])|(?:(?<![\w\])$.])\.)?[A-Za-zÀ-ÿ_][A-Za-zÀ-ÿ_0-9]*(?:\.[A-Za-zÀ-ÿ_][A-Za-zÀ-ÿ_0-9]*)*")
FALTAM = set()
def _palavra(w):
    if w in GLOSS: return GLOSS[w]
    if w.lower() in GLOSS: g = GLOSS[w.lower()]; return g.upper() if w.isupper() and len(w) > 1 else g[0].upper() + g[1:]
    return None
def _nome(m, avisa=True):
    w = m.group(0)
    if w[0] == "\\": return w
    if w in GLOSS: return GLOSS[w]
    if w in IGUAIS: return w
    t = _palavra(w)
    if t: return t
    sai = []
    for p in re.split(r"([._]|\d+)", w):
        if not p or p in "._" or p.isdigit(): sai.append(p); continue
        t = p if p in IGUAIS and p not in GLOSS else _palavra(p)
        if t is None:
            if avisa and len(p) > 1: FALTAM.add(p)
            t = p
        sai.append(t)
    return "".join(sai)
def traduz(src, avisa=True):
    """Só o código; o que está em «pt|en» já vem escrito nos dois idiomas."""
    return "".join(p[1:-1].split("|")[1] if p.startswith("«") else _ID.sub(lambda m: _nome(m, avisa), p) for p in re.split(r"(«[^»]*»)", src))
def cod(src):
    if isinstance(src, dict): return src
    src = src.strip("\n")
    return {"pt": re.sub(r"«([^|»]*)\|[^»]*»", r"\1", src), "en": traduz(src)}
_UN = re.compile(r"(`[^`]*`)|(?<=\d) (?=(?:ms|KB|MB|GB|kg|%)(?![\w]))|(?<=\b[NWR]) (?==)|(?<=\b[NWR] =) (?=\d)")
def _junto(t):
    """O número não se separa da unidade no fim da linha (200 ms, W = 2), menos dentro de código."""
    return _UN.sub(lambda m: m.group(1) or "\u00a0", t)
def L(pt, en):
    """Texto nos dois idiomas. Dentro de `crases`, o código fica em português nos dois: o inglês é traduzido pelo glossário."""
    def troca(m): c = next(k for k in ("```", "``", "`") if m.group(0).startswith(k)); return c + traduz(m.group(0)[len(c):-len(c)]) + c
    pt, en = _junto(pt), _junto(en)
    return {"pt": re.sub(r"«([^|»]*)\|[^»]*»", r"\1", pt), "en": re.sub(r"```\n.+?\n```(?!`)|``.+?``(?!`)|`[^`]+`", troca, en, flags=re.S)}

# ---------- o motor do jogo, no Node ----------
_proc = None; PEDIDOS = []
def _pede(o):
    global _proc
    if _proc is None: _proc = subprocess.Popen(["node", str(AQUI / "motor_node.mjs")], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, encoding="utf-8"); atexit.register(_proc.kill)
    _proc.stdin.write(json.dumps(o, ensure_ascii=False) + "\n"); _proc.stdin.flush(); r = json.loads(_proc.stdout.readline()); assert "falhou" not in r, (o, r); return r
def roda(motor, codigo, antes="", erro=False):
    """Roda nos dois idiomas e devolve {pt, en}. Falha se o código der erro (ou se não der, com erro=True)."""
    c, a = cod(codigo), cod(antes); r = {}
    for l in ("pt", "en"):
        r[l] = _pede({"motor": motor, "antes": a[l], "codigo": c[l]}); assert not r[l]["antesErro"], (a[l], r[l]["antesErro"]); assert erro is None or motor == "kv" or r[l]["erro"] == erro, (c[l], r[l]["sai"][-1:])
    PEDIDOS.append((motor, a["pt"], c["pt"])); return r
_MED = {"lidas": lambda r: r["leit"]["docs"] if r["leit"]["tipo"] == "doc" else r["leit"]["lidas"] if r["leit"]["tipo"] == "col" else r["leit"]["nos"] if r["leit"]["tipo"] == "grafo" else r["leit"]["toques"], "chaves": lambda r: r["leit"]["chaves"], "total": lambda r: r["leit"]["total"], "devolvidos": lambda r: r["leit"].get("devolvidos", r["leit"].get("devolvidas")),
        "parts": lambda r: len(r["leit"]["parts"]), "placas": lambda r: len(r["leit"]["placas"]), "escritas": lambda r: r["esc"]}
def mede(motor, codigo, antes="", qual="lidas"):
    """O número que o medidor mostra: serve de resposta de um exercício de número."""
    r = roda(motor, codigo, antes); v = [_MED[qual](r[l]) for l in ("pt", "en")]; assert v[0] == v[1], (codigo, v); return v[0]

# ---------- contextos ----------
def codigo(arquivo, src): return {"tipo": "codigo", "arquivo": cod(arquivo), "codigo": cod(src)}
def texto(pt, en, titulo=None): return {"tipo": "saida", "texto": {"pt": pt, "en": en}, **({"titulo": titulo} if titulo else {})}
def rodado(motor, src, antes="", titulo=None, erro=False, so=False, medidor=True):
    """Código e resposta do motor, calculada na tela. so=True esconde o código (mostra só os dados)."""
    roda(motor, src, antes, erro); return {"tipo": "rodado", "motor": motor, "codigo": cod(src), **({"antes": cod(antes)} if antes else {}), **({"titulo": titulo} if titulo else {}), **({"so": True} if so else {}), **({} if medidor else {"semMedidor": True})}
def colecao(nome, antes, n=8, motor="doc"): return rodado(motor, f"db.{nome}.find().limit({n})" if motor == "doc" else f"SELECT * FROM {nome} LIMIT {n};", antes, so=True, titulo=cod(nome), medidor=False)
def desenho(antes, legenda=None): roda("grafo", "MATCH (n) RETURN count(n)", antes); return {"tipo": "grafo", "antes": cod(antes), **({"legenda": legenda} if legenda else {})}
def tabela(colunas, linhas, legenda=None): return {"tipo": "tabela", "colunas": colunas, "linhas": linhas, **({"legenda": legenda} if legenda else {})}
def nota(texto, titulo=None): return {"tipo": "nota", "texto": texto, **({"titulo": titulo} if titulo else {})}

# ---------- exercícios ----------
def _base(tipo, enunciado, explica, pistas, contexto=None, **extra):
    assert len(pistas) == 2, enunciado
    d = {"tipo": tipo, "enunciado": enunciado, "explica": explica, "pistas": pistas}
    if contexto: d["contexto"] = contexto if isinstance(contexto, list) else [contexto]
    d.update({k: v for k, v in extra.items() if v is not None})
    return d

_giro = [0]

def _girar(opcoes):
    """Põe a certa numa posição que gira (A, B, C, A...), mantendo a ordem das erradas.
    Sem isso, quem escreve tende a pôr a certa sempre no começo."""
    certa = next(o for o in opcoes if o[1])
    erradas = [o for o in opcoes if not o[1]]
    alvo = _giro[0] % len(opcoes)
    _giro[0] += 1
    return erradas[:alvo] + [certa] + erradas[alvo:]

def escolha(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    """opcoes = [(texto, certa, porque)]: exatamente uma certa; o porquê aparece quando a pessoa escolhe aquela ficha."""
    assert sum(1 for o in opcoes if o[1]) == 1, enunciado
    opcoes = _girar(opcoes)
    return _base("escolha", enunciado, explica, pistas, contexto, apoio=apoio,
                 opcoes=[{"texto": t, "certa": c, "porque": p} for t, c, p in opcoes])

def multipla(enunciado, opcoes, explica, pistas, contexto=None, apoio=None):
    opcoes = [(o[0], o[1]) for o in opcoes]
    """opcoes = [(texto, certa)]"""
    assert any(c for _, c in opcoes) and not all(c for _, c in opcoes), enunciado
    return _base("multipla", enunciado, explica, pistas, contexto, apoio=apoio, opcoes=[{"texto": t, "certa": c} for t, c in opcoes])

def classificar(enunciado, categorias, itens, explica, pistas, contexto=None, apoio=None):
    """categorias = [(id, nome)]; itens = [(texto, id)]"""
    ids = {c[0] for c in categorias}
    assert all(i[1] in ids for i in itens), enunciado
    return _base("classificar", enunciado, explica, pistas, contexto, apoio=apoio,
                 categorias=[{"id": i, "nome": n} for i, n in categorias], itens=[{"texto": t, "cat": c} for t, c in itens])

def ordenar(enunciado, itens, explica, pistas, contexto=None, apoio=None):
    """itens já na ordem certa; o jogo embaralha"""
    return _base("ordenar", enunciado, explica, pistas, contexto, apoio=apoio, itens=itens)

def numero(enunciado, resposta, explica, pistas, contexto=None, unidade=None, tolerancia=0.05, rotulo=None, dica_erro=None, apoio=None):
    return _base("numero", enunciado, explica, pistas, contexto, apoio=apoio, resposta=resposta, unidade=unidade, tolerancia=tolerancia,
                 rotulo=rotulo, dicaErro=dica_erro)


def cacar(enunciado, arquivo, src, alvos, explica, pistas, porques=None, contexto=None):
    """Marcar linhas do código. alvos = trechos (em português) que identificam cada linha certa; porques = {trecho: por que não é essa}."""
    c = cod(src); pt, en = c["pt"].split("\n"), c["en"].split("\n"); assert len(pt) == len(en)
    def onde(t):
        q = [i for i, l in enumerate(pt) if t in l]; assert len(q) == 1, (t, q); return q[0]
    return _base("cacar", enunciado, explica, pistas, contexto, arquivo=cod(arquivo), linhas=[a if a == b else {"pt": a, "en": b} for a, b in zip(pt, en)], alvos=sorted(onde(a) for a in alvos),
                 porques={str(onde(k)): v for k, v in (porques or {}).items()} or None)

# ---------- os exercícios próprios do jogo ----------
def com(ex, prova): ex["prova"] = prova; return ex   # o que aparece depois do acerto: a consulta rodada, com as pedras lidas
def montar(enunciado, titulo, pecas, explica, pistas, contexto=None, apoio=None):
    """Montar um documento com peças soltas. pecas = [(campo, valor em código, certa, porquê se sobrar)]"""
    return _base("montar", enunciado, explica, pistas, contexto, apoio=apoio, titulo=titulo, pecas=[{"c": cod(c), "v": cod(v), "certa": ok, **({"porque": p} if p else {})} for c, v, ok, p in pecas])
def marcar(enunciado, nome, colunas, linhas, modo, alvos, explica, pistas, porques=None, contexto=None, apoio=None):
    """modo: linha, coluna ou celula. alvos: número da linha (de 1), número da coluna (de 1) ou (linha, coluna)."""
    ch = lambda a: f"{a[0] - 1}-{a[1] - 1}" if modo == "celula" else str(a - 1)
    return _base("marcar", enunciado, explica, pistas, contexto, apoio=apoio, nome=cod(nome), colunas=[cod(c) if isinstance(c, str) else c for c in colunas], linhas=[[cod(v) if isinstance(v, str) else v for v in l] for l in linhas], modo=modo, alvos=[ch(a) for a in alvos], porques={ch(k): v for k, v in (porques or {}).items()} or None)
def esteira(enunciado, col, etapas, pede, explica, pistas, antes="", porques=None, contexto=None, apoio=None):
    """aggregate etapa por etapa. pede[i]: True para prever quantos documentos saem da etapa i (a 0 é a coleção)."""
    assert len(pede) == len(etapas) + 1 and any(pede); es = [cod(e) for e in etapas]; c = cod(col); a = cod(antes); n = {}
    for l in ("pt", "en"):
        n[l] = [(_pede({"motor": "doc", "antes": a[l], "codigo": f"db.{c[l]}.aggregate([{', '.join(e[l] for e in es[:i])}])"})["sai"][-1])["n"] for i in range(len(es) + 1)]
    assert n["pt"] == n["en"], n; PEDIDOS.append(("doc", a["pt"], f"db.{c['pt']}.aggregate([{', '.join(e['pt'] for e in es)}])"))
    return _base("esteira", enunciado, explica, pistas, contexto, apoio=apoio, col=c, etapas=es, pede=pede, n=n["pt"], antes=a, porques={str(k): v for k, v in (porques or {}).items()} or None)
def tracar(enunciado, antes, modo, alvos, explica, pistas, porques=None, contexto=None, apoio=None):
    """Tocar nos nós do grafo. modo: 'rota' (na ordem) ou 'grupo' (qualquer ordem). alvos: nomes em português."""
    roda("grafo", "MATCH (n) RETURN count(n)", antes)
    return _base("tracar", enunciado, explica, pistas, contexto, apoio=apoio, antes=cod(antes), modo=modo, alvos=[cod(x) for x in alvos], porques=[{"n": cod(k), "t": v} for k, v in (porques or {}).items()] or None)
def caso(nome, sonda=None, antes=None, olha="saida", op=None, x=None, solta=False, porque=None, todas=False, cada=False, sem=None): return {**({"sem": sem} if sem else {}), "nome": nome, "olha": olha, **({"todas": True} if todas else {}), **({"cada": True} if cada else {}), **({"sonda": cod(sonda)} if sonda else {}), **({"antes": cod(antes)} if antes is not None else {}), **({"op": op} if op else {}), **({"x": cod(x) if isinstance(x, str) else x} if x is not None else {}), **({"solta": True} if solta else {}), **({"porque": porque} if porque else {})}
def _so(c, l): return {k: (v[l] if isinstance(v, dict) and "pt" in v else v) for k, v in c.items() if k not in ("nome", "porque")}
def emB(enunciado, motor, inicial, casos, solucao, explica, pistas, antes="", mostra=None, contexto=None, apoio=None, arquivo=None):
    """A pessoa escreve a consulta de verdade. mostra = contextos exibidos acima do editor. O inicial precisa falhar e a solução passar."""
    i, s, a = cod(inicial), cod(solucao), cod(antes)
    for l in ("pt", "en"):
        cs = [_so(c, l) for c in casos]; p = {"motor": motor, "antes": a[l], "solucao": s[l], "casos": cs}
        r = _pede({**p, "codigo": s[l]}); assert not r["r"]["antesErro"] and all(c["ok"] for c in r["casos"]), ("a solução não passa", l, s[l], r["r"]["antesErro"], r["r"]["sai"][-1:], r["casos"])
        q = _pede({**p, "codigo": i[l]}); assert not all(c["ok"] for c in q["casos"]), ("o código inicial já passa", i[l])
    for c in casos: PEDIDOS.append((motor, c.get("antes", a)["pt"], s["pt"] + ("\n" + c["sonda"]["pt"] if "sonda" in c else "")))
    return _base("codigo", enunciado, explica, pistas, (contexto or []) + (mostra or []) if isinstance(contexto or [], list) else [contexto] + (mostra or []), apoio=apoio, motor=motor, arquivo=arquivo or {"doc": L("mongosh", "mongosh"), "kv": L("redis-cli", "redis-cli"), "col": L("cqlsh", "cqlsh"), "grafo": L("cypher-shell", "cypher-shell")}[motor], inicial=i, casos=casos, solucao=s, antes=a if antes else None)

def op(v, pt, en=None, c=None): return {"v": v, "t": L(pt, en or pt), **({"c": cod(c)} if c is not None else {})}
def param(id, rot, ops, ini=None, nota=None, curto=None):
    d = {"id": id, "rot": rot, "ops": ops}
    if ini is not None: d["ini"] = ini
    if nota: d["nota"] = nota
    if curto: d["curto"] = curto
    return d
def meta(texto, m, op, x, porque=None): return {"t": texto, "m": m, "op": op, "x": x, **({"porque": porque} if porque else {})}
def prever(q, ops, certa, fim): return {"q": q, "ops": ops, "certa": certa, "fim": fim}
def med(id, pt, en, casas=0, suf=""): return {"id": id, "rot": L(pt, en), "casas": casas, "suf": suf}
def _tr_id(i): return traduz("{" + i + "}", False)[1:-1]

def bancada(enunciado, campos, medidas, solucao, explica, pistas, sim=None, fixos=None, motor=None, src=None, antes="", mede=None, metas=None, cobrir=None, cobrirTx=None, prever=None, contexto=None, apoio=None):
    """sim: uma conta de js/motor/sims.js que recebe as escolhas. motor+src: código com {campo}; mede: {medida: lidas|escritas|placas|parts|total}. Tudo é calculado na tela."""
    import itertools
    assert metas or cobrir; assert not cobrir or cobrirTx; a = cod(antes); s = cod(src) if src else None
    if s: s = {"pt": s["pt"], "en": __import__("functools").reduce(lambda t, f: t.replace("{" + _tr_id(f["id"]) + "}", "{" + f["id"] + "}"), campos, s["en"])}
    def faz(vals):
        if sim: return _pede({"sim": sim, "v": {**(fixos or {}), **vals}})
        sai = []
        for l in ("pt", "en"):
            c = s[l]
            for f in campos: o = next(o for o in f["ops"] if o["v"] == vals[f["id"]]); v = o.get("c", o["t"]); c = c.replace("{" + f["id"] + "}", v[l].replace("`", ""))
            r = _pede({"motor": motor, "antes": a[l], "codigo": c}); assert not r["erro"] and not r["antesErro"], (c, r); sai.append({k: _MED[e](r) for k, e in mede.items()})
        assert sai[0] == sai[1], (vals, sai); return sai[0]
    todos = {ix: faz({c["id"]: c["ops"][i]["v"] for c, i in zip(campos, ix)}) for ix in itertools.product(*[range(len(c["ops"])) for c in campos])}
    for d in todos.values(): assert all(k["id"] in d for k in medidas), (medidas, d)
    vale = lambda u: all({">=": u[m["m"]] >= m["x"], "<=": u[m["m"]] <= m["x"], "==": u[m["m"]] == m["x"]}[m["op"]] for m in metas or [])
    if metas:
        u = todos[tuple(next(i for i, o in enumerate(c["ops"]) if o["v"] == solucao[c["id"]]) for c in campos)]; assert vale(u), (enunciado, u); bons = sum(vale(d) for d in todos.values()); assert bons < len(todos), ("toda escolha cumpre", enunciado)
        ini = [c.get("ini") for c in campos]
        if all(x is not None for x in ini): assert not vale(todos[tuple(next(i for i, o in enumerate(c["ops"]) if o["v"] == c["ini"]) for c in campos)]), ("já abre resolvida", enunciado)
    return _base("bancada", enunciado, explica, pistas, contexto, apoio=apoio, sim=sim, fixos=fixos, motor=motor, codigo=s, antes=a if antes else None, mede=mede, campos=campos, medidas=medidas, solucao=solucao, metas=metas or [], cobrir=cobrir, cobrirTx=cobrirTx, prever=prever)

def termo(t, d): return {"t": t, "d": d}

def missao(id, titulo, quem, abertura, ideia, termos, etapas, transf, regra, revisao, desafio=False):
    assert quem in ("pangolin", "suri", "teo", "rejunte")
    assert 2 <= len(etapas) <= 4 and all(r["tipo"] == "escolha" for r in revisao) and revisao, id
    d = {"id": id, "mundo": int(id[1:3]), "titulo": titulo, "quem": quem, "abertura": abertura, "ideia": ideia, "termos": termos,
         "etapas": etapas, "transf": transf, "regra": regra, "revisao": revisao}
    if desafio: d["desafio"] = True
    return d

# ---------- mundos e atos (a ordem e os atos vêm do GDD e de conteudo/site.json) ----------
ATOS = [
    {"nome": L("Peça", "Piece"), "frase": L("Documentos: guardar, consultar e dar forma.", "Documents: store, query and shape.")},
    {"nome": L("Padrão", "Layout"), "frase": L("Índices, chaves e colunas: achar depressa.", "Indexes, keys and columns: find things fast.")},
    {"nome": L("Desenho", "Drawing"), "frase": L("Caminhos entre coisas e coisas parecidas.", "Paths between things, and things alike.")},
    {"nome": L("Praça", "Plaza"), "frase": L("Copiar, dividir, falhar, recuperar e escolher.", "Copy, split, fail, recover and choose.")},
]
MUNDOS = [
    (1, "Pebble", L("Documento, tabela e JSON", "Documents, tables and JSON")),
    (2, "Tray", L("Criar, buscar, alterar e validar documentos", "Create, find, update and validate documents")),
    (3, "Pattern", L("Embutir ou referenciar", "Embed or reference")),
    (4, "Index", L("Índices e plano de execução", "Indexes and query plans")),
    (5, "Pocket", L("Chave-valor: prazo, contador, fila e sessão", "Key-value: expiry, counters, queues and sessions")),
    (6, "Shelves", L("Colunas largas e séries no tempo", "Wide columns and time series")),
    (7, "Paths", L("Grafos: relações e caminhos", "Graphs: relationships and paths")),
    (8, "Likeness", L("Busca por texto e por vetores", "Text and vector search")),
    (9, "Echo", L("Réplicas, atraso e quórum", "Replicas, lag and quorum")),
    (10, "Slabs", L("Partições e distribuição de carga", "Partitions and load distribution")),
    (11, "Crack", L("Cópia, migração, acesso e privacidade", "Backups, migration, access and privacy")),
    (12, "Plaza", L("Escolher e defender a camada de dados", "Choosing and defending the data layer")),
]

# a mesma ideia nos produtos de verdade, uma tabela por mundo (o GDD pede que cada mundo a mostre ao lado)
REAIS = {
 1: [("MongoDB", "Documento numa coleção, guardado em BSON, com até 16 MB.", "A document in a collection, stored as BSON, up to 16 MB."), ("PostgreSQL", "Documento numa coluna `jsonb`, ao lado das colunas comuns da tabela.", "A document in a `jsonb` column, next to the table's ordinary columns."), ("Firestore", "Documento numa coleção, com até 1 MiB. Ele pode ter subcoleções.", "A document in a collection, up to 1 MiB. It can have subcollections.")],
 2: [("MongoDB", "Regra `$jsonSchema` na coleção, com a opção de recusar ou só avisar.", "A `$jsonSchema` rule on the collection, which can refuse or just warn."), ("PostgreSQL", "Tipo da coluna, `NOT NULL` e `CHECK`, que também vale para `jsonb`.", "Column type, `NOT NULL` and `CHECK`, which also works on `jsonb`."), ("Firestore", "Não há esquema. A conferência fica nas regras de segurança e no programa.", "There's no schema. Checks live in the security rules and in the program.")],
 3: [("MongoDB", "Embutir, ou guardar o `_id` e juntar com `$lookup`.", "Embed, or store the `_id` and join with `$lookup`."), ("PostgreSQL", "Chave estrangeira e `JOIN`. O banco garante que o outro lado existe.", "Foreign key and `JOIN`. The database guarantees the other side exists."), ("DynamoDB", "Não há junção. Itens lidos juntos dividem a chave de partição, e cada um tem até 400 KB.", "No joins. Items read together share the partition key, and each holds up to 400 KB.")],
 4: [("MongoDB", "`explain('executionStats')` mostra documentos e chaves lidos.", "`explain('executionStats')` shows documents and keys read."), ("PostgreSQL", "`EXPLAIN ANALYZE` mostra o plano e as linhas. A ordem das colunas do índice também conta.", "`EXPLAIN ANALYZE` shows the plan and the rows. The order of the index columns matters too."), ("Firestore", "Na edição padrão, toda consulta precisa de índice. Faltou um composto, ela falha e diz qual criar.", "In the standard edition, every query needs an index. If a composite one is missing, it fails and says which to create.")],
 5: [("Redis e Valkey|Redis and Valkey", "Textos, hashes, listas e conjuntos, com prazo e comandos atômicos.", "Strings, hashes, lists and sets, with expiry and atomic commands."), ("Memcached", "Só valores com prazo. Desligou, perdeu: não foi feito para guardar. Sem listas.", "Just values with an expiry. Switched off, gone: it is not made for keeping. No lists."), ("DynamoDB", "Um campo marcado como TTL. O item vencido some depois, sem hora exata.", "A field marked as TTL. An expired item goes away later, at no exact time.")],
 6: [("Cassandra e ScyllaDB|Cassandra and ScyllaDB", "Chave de partição e colunas de ordenação, na mesma linguagem, o CQL.", "Partition key and clustering columns, in the same language, CQL."), ("DynamoDB", "Chave de partição e uma chave de ordenação.", "A partition key and one sort key."), ("Bigtable", "Uma chave de linha só. O tempo entra dentro dela, e as linhas ficam em ordem.", "A single row key. Time goes inside it, and rows are kept in order.")],
 7: [("Neo4j", "Cypher, que aceita boa parte do padrão GQL. `collect` e `reduce` são só do Cypher.", "Cypher, which accepts much of the GQL standard. `collect` and `reduce` are Cypher only."), ("Amazon Neptune", "openCypher e Gremlin no mesmo grafo.", "openCypher and Gremlin on the same graph."), ("PostgreSQL", "`WITH RECURSIVE` segue ligações de tamanho desconhecido, com mais escrita.", "`WITH RECURSIVE` follows links of unknown length, with more writing.")],
 8: [("MongoDB", "`$text` no próprio banco. `$vectorSearch` pede o serviço de busca, que vem no Atlas.", "`$text` in the database itself. `$vectorSearch` needs the search service, which comes with Atlas."), ("PostgreSQL", "Busca por texto com `tsvector`, e vetores com a extensão `pgvector`.", "Text search with `tsvector`, and vectors with the `pgvector` extension."), ("OpenSearch e Elasticsearch|OpenSearch and Elasticsearch", "Motores só de busca: texto, vetores e os dois juntos. Os dados moram em outro lugar.", "Search-only engines: text, vectors and both together. The data lives somewhere else.")],
 9: [("MongoDB", "Uma líder por conjunto de réplicas, com `w: 'majority'` na gravação.", "One leader per replica set, with `w: 'majority'` on writes."), ("Cassandra", "Sem líder. Cada consulta escolhe `ONE`, `QUORUM` ou `ALL`.", "No leader. Each query picks `ONE`, `QUORUM` or `ALL`."), ("DynamoDB", "A leitura comum pode vir atrasada; `ConsistentRead` pede a mais nova.", "An ordinary read may lag; `ConsistentRead` asks for the newest.")],
 10: [("MongoDB", "A chave de fragmentação, escolhida com `sh.shardCollection`.", "The shard key, chosen with `sh.shardCollection`."), ("Redis Cluster", "16.384 vagas divididas entre os servidores. `{ana}` na chave mantém duas chaves juntas.", "16,384 slots shared among the servers. `{ana}` in the key keeps two keys together."), ("DynamoDB", "Cada partição tem limite de leitura e de gravação. Chave quente também sofre ali.", "Each partition has a read and a write limit. Hot keys hurt there too.")],
 11: [("MongoDB", "`mongodump` ou foto do disco, diário de operações e contas com papéis.", "`mongodump` or a disk snapshot, the oplog and accounts with roles."), ("PostgreSQL", "`pg_dump`, cópia da base com o diário WAL e `GRANT` por tabela.", "`pg_dump`, a base backup with the WAL log and `GRANT` per table."), ("Redis", "Foto RDB, diário AOF e listas de acesso com `ACL`.", "RDB snapshot, AOF log and access lists with `ACL`.")],
 12: [("PostgreSQL", "Tabelas, `jsonb`, texto e vetores num banco só. Muita praça para por aqui.", "Tables, `jsonb`, text and vectors in one database. Many a plaza stops here."), ("MongoDB", "Documentos, agregação e divisão entre servidores, com transação quando o caso pede.", "Documents, aggregation and splitting across servers, with transactions when needed."), ("Dois bancos|Two databases", "Um principal e um para busca ou cache. O segundo precisa de alguém que o mantenha em dia.", "A main one plus one for search or cache. The second needs someone to keep it up to date.")],
}
REAIS = {n: [{"p": L(*(p.split("|") if "|" in p else (p, p))), "t": {"pt": a, "en": b}} for p, a, b in v] for n, v in REAIS.items()}
