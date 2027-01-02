"""Roda nos bancos de verdade todas as consultas das missões, compara com o motor do jogo e escreve docs/conferencia-bancos-reais.md.
Precisa de Docker e de: pip install cassandra-driver redis neo4j. Os quatro bancos (versões do documento):
  docker run -d --name pg-mongo --network host mongo:9 --port 27117        docker run -d --name pg-redis --network host redis:8 --port 7379
  docker run -d --name pg-cass --network host cassandra:5                  docker run -d --name pg-neo --network host -e NEO4J_AUTH=none neo4j:2026.11.0-community
Uso: python3 ferramentas/conferir_bancos.py"""
import json, re, subprocess, sys, datetime as dt
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
AQUI = Path(__file__).resolve().parent; RAIZ = AQUI.parent; sys.path.insert(0, str(AQUI)); sys.dont_write_bytecode = True
import conteudo
for a in ("ato1", "ato2", "ato3", "ato4", "projeto_final"): __import__(a)
PED = list(dict.fromkeys(conteudo.PEDIDOS)); MISSOES = len(PED)
# as receitas da oficina, nos dois idiomas, saem do próprio arquivo do jogo
OFI = json.loads(subprocess.run(["node", "-e", "const s=require('fs').readFileSync(process.argv[1],'utf8'),i=s.indexOf('const BANCOS = ['),f=s.indexOf('}];',i);console.log(JSON.stringify(eval(s.slice(i+15,f+2)).flatMap(b=>b.r.flatMap(r=>[0,1].map(k=>[b.id,b.antes[k],r[k]])))))", str(RAIZ / "js/jogo/oficina.js")], capture_output=True, text=True, check=True).stdout)
PED += [tuple(x) for x in OFI if tuple(x) not in PED]
JOGO = json.loads(subprocess.run(["node", str(AQUI / "jogo_node.mjs")], input=json.dumps(PED), capture_output=True, text=True, check=True).stdout)
igual = lambda v: json.dumps(v, ensure_ascii=False, sort_keys=True)
def num(v):
    """14 e 14.0 são o mesmo número; conta com vírgula vai até 9 casas."""
    if isinstance(v, str): return re.sub(r"(:\d\d)\.000Z$", r"\1Z", v)
    if isinstance(v, bool) or v is None: return v
    if isinstance(v, (int, float)): return int(v) if float(v).is_integer() else round(v, 9)
    if isinstance(v, (list, tuple)): return [num(x) for x in v]
    return ({"$oid": "gerado"} if "$oid" in v else {k: num(x) for k, x in v.items()}) if isinstance(v, dict) else v   # cada banco gera o seu _id
ordenado = lambda motor, c: bool(re.search(r"\$sort\b|\.sort\(" if motor == "doc" else r"ORDER BY" if motor == "grafo" else r"WHERE (?!.*\bIN\b)", c, re.S))

def mongo(js):
    # cada pedido num banco próprio; cada comando responde sozinho, e o primeiro erro para o pedido, como no jogo
    def comandos(c):
        ls, out = [l for l in c.split("\n") if not l.startswith("@clock")], []
        for l in ls:
            if re.match(r"(db\.|[A-Za-z]+\()", l): out.append(l)
            elif l.strip() and not l.strip().startswith("//"): out[-1] += "\n" + l
        return [x.rstrip().rstrip(";") for x in out]
    L = ["let R, S, D;", "const conta = p => p?.executionStats ?? p?.stages?.[0]?.$cursor?.executionStats;"]
    for i, j in enumerate(js):
        L += [f"db = db.getSiblingDB('pg_{i}'); db.dropDatabase(); R = []; S = null;", "try {"]
        for c in comandos(j["antes"]): L.append(f"  {c};")
        L.append("  try {")
        cs = comandos(j["codigo"])
        for k, c in enumerate(cs):
            lê = re.match(r"db\.\w+\.(find|aggregate)\(", c) and ".explain(" not in c and "toArray" not in c
            if lê and k == len(cs)-1 and "$out" not in c and "$merge" not in c and "$vectorSearch" not in c: L.append(f"  S = conta({c}.explain('executionStats'));")
            L.append(f"  D = {c}{'.toArray()' if lê else ''}; R.push(D);")
        L += ["  } catch (e) { R.push({ __erro: e.message, __nome: e.name }); }", "} catch (e) { R.push({ __preparo: e.message }); }", "print('@@' + EJSON.stringify({ R, S: S && [S.totalDocsExamined, S.totalKeysExamined] }, { relaxed: true }));", "db.dropDatabase();"]
    arq = "/tmp/pangolin-conferencia.js"; Path(arq).write_text("\n".join(L), encoding="utf-8"); subprocess.run(["docker", "cp", "-q", arq, "pg-mongo:/tmp/c.js"], check=True)
    p = subprocess.run(["docker", "exec", "pg-mongo", "mongosh", "--quiet", "--port", "27117", "/tmp/c.js"], capture_output=True, text=True); r = [json.loads(l[2:]) for l in p.stdout.split("\n") if l.startswith("@@")]
    assert len(r) == len(js), (len(r), len(js), p.stdout[-800:], p.stderr[-800:])
    v = subprocess.run(["docker", "exec", "pg-mongo", "mongosh", "--quiet", "--port", "27117", "--eval", "db.version()"], capture_output=True, text=True).stdout.strip(); return r, v
def compara_mongo(j, r):
    dif = []; R = r["R"]; sai = j["sai"]
    if "$vectorSearch" in j["codigo"] or "@clock" in j["codigo"]: return None   # o relógio do MongoDB não dá para adiantar
    if len(R) != len(sai): return [f"número de respostas: jogo {len(sai)}, banco {len(R)}: {igual(R[-1:])[:300]}"]
    for s, q in zip(sai, R):
        if isinstance(q, dict) and "__preparo" in q: return ["preparo falhou: " + q["__preparo"]]
        if s["t"] == "erro" or isinstance(q, dict) and "__erro" in q:
            m = q.get("__erro", "") if isinstance(q, dict) else ""
            if s["t"] != "erro" or s["msg"][:25] not in m: dif.append(f"erro: jogo {s.get('msg')!r}, banco {m!r}")
        elif s["t"] == "docs":
            a, b = num(s["docs"]), num(q if isinstance(q, list) else [q])
            if not ordenado("doc", j["codigo"]): a, b = sorted(a, key=igual), sorted(b, key=igual)
            if re.search(r"\$group", j["codigo"]) and "$limit" in j["codigo"] and not ordenado("doc", j["codigo"]): a, b = len(a), len(b)   # sem $sort, quais ficam é por conta do banco
            if igual(a) != igual(b): dif.append(f"documentos: jogo {igual(a)[:400]}\n      banco {igual(b)[:400]}")
        elif s["t"] == "valor" and igual(num(s["v"])) != igual(num(q)): dif.append(f"valor: jogo {igual(s['v'])[:300]}, banco {igual(q)[:300]}")
        elif s["t"] == "ok":
            a, b = num(s["v"]), num(q)
            for k in ("matchedCount", "modifiedCount", "deletedCount", "upsertedCount", "insertedCount"):
                if isinstance(a, dict) and isinstance(b, dict) and a.get(k, 0) != b.get(k, 0) and (k in a): dif.append(f"{k}: jogo {a.get(k)}, banco {b.get(k)}")
        elif s["t"] == "plano":
            e = q.get("executionStats") or next(x["$cursor"]["executionStats"] for x in q["stages"] if "$cursor" in x)
            for k in ("nReturned", "totalKeysExamined", "totalDocsExamined"):
                if s["v"]["executionStats"][k] != e[k]: dif.append(f"{k}: jogo {s['v']['executionStats'][k]}, banco {e[k]}")
    if r["S"] and j["leit"]:
        d, k = r["S"]
        if d != j["leit"]["docs"]: dif.append(f"medidor, documentos lidos: jogo {j['leit']['docs']}, banco {d}")
        if j["leit"]["chaves"] is not None and "$lookup" not in j["codigo"] and k != j["leit"]["chaves"]: dif.append(f"medidor, chaves do índice: jogo {j['leit']['chaves']}, banco {k}")
    return dif

def redis_(js):
    import redis; c = redis.Redis(port=7379, decode_responses=True, protocol=2); out = []
    import shlex
    def roda(src):
        r, quem = [], {}
        for l in src.split("\n"):
            l = l.strip()
            if not l or l.startswith("#"): continue
            p = re.match(r"^(\w+)> ", l); l = l[p.end():] if p else l; p = p[1] if p else ""   # "A> SET …": a conexão de cada pessoa
            m = re.match(r"@clock \+(\d+)", l)
            if m:
                for k in c.keys("*"):
                    t = c.ttl(k)
                    if t >= 0: c.delete(k) if t <= int(m[1]) else c.expire(k, t-int(m[1]))
                continue
            try: k = quem.get(p) or quem.setdefault(p, c.connection_pool.get_connection()); k.send_command(*shlex.split(l)); r.append(k.read_response())
            except redis.ResponseError as e: r.append({"e": str(e)})
        for k in quem.values(): k.disconnect(); c.connection_pool.release(k)
        return r
    for j in js: c.flushall(); roda(j["antes"]); out.append(roda(j["codigo"]))
    return out, c.info("server")["redis_version"]
def compara_redis(j, r):
    def solta(x):
        if isinstance(x, dict):
            k = next(iter(x)); v = x[k]
            return None if k == "nil" else {"e": v} if k == "e" else solta(v) if isinstance(v, (list, dict)) else v
        return [solta(y) for y in x] if isinstance(x, list) else x
    dif = []; js_ = [s for s in j["sai"] if s["t"] == "kv"]
    if len(js_) != len(r): return [f"número de respostas: jogo {len(js_)}, banco {len(r)}"]
    for s, q in zip(js_, r):
        a = solta(s["r"])
        if isinstance(a, dict) and isinstance(q, dict): a, q = a["e"].split()[0], q["e"].split()[0]
        if igual(a) != igual(q): dif.append(f"{s['cmd']}: jogo {igual(s['r'])}, banco {igual(q)}")
    return dif

def cassandra_(js):
    import logging; logging.disable(logging.CRITICAL)
    from cassandra.cluster import Cluster
    from cassandra.query import tuple_factory
    cl = Cluster(["127.0.0.1"]); s = cl.connect(); s.default_timeout = 60; s.row_factory = tuple_factory; v = s.execute("select release_version from system.local").one()[0]
    s.execute("CREATE KEYSPACE IF NOT EXISTS pg_conf WITH replication = {'class': 'SimpleStrategy', 'replication_factor': 1}"); out = []
    def limpa(x): return x.strftime("%Y-%m-%d %H:%M") if isinstance(x, dt.datetime) else str(x) if type(x).__name__ == "Date" else float(x) if type(x).__name__ == "Decimal" else x
    for i, j in enumerate(js):
        ks = f"pg_c{i}"; s.execute(f"DROP KEYSPACE IF EXISTS {ks}"); s.execute(f"CREATE KEYSPACE {ks} WITH replication = {{'class': 'SimpleStrategy', 'replication_factor': 1}} AND durable_writes = false"); s.set_keyspace(ks); r = []
        for parte in re.split(r"(?m)^(?=@linhas)", j["antes"]):
            if parte.startswith("@linhas"):
                linha, _, parte = parte.partition("\n"); fut = []
                for t, ls in json.loads(linha[8:]).items():
                    for l in ls: fut.append(s.execute_async(f"INSERT INTO {t} ({', '.join(l)}) VALUES ({', '.join(('%r' % (x[:10] if k in ('dia', 'day') else x)) if isinstance(x, str) else str(x) for k, x in l.items())})"))
                [f.result() for f in fut]
            for c in filter(str.strip, parte.split(";")): s.execute(c)
        for c in filter(str.strip, j["codigo"].split(";")):
            try: q = s.execute(c); r.append({"nomes": q.column_names, "linhas": [[limpa(x) for x in l] for l in q]}) if q.column_names else None
            except Exception as e: r.append({"erro": str(e)}); break
        out.append(r); s.execute(f"DROP KEYSPACE {ks}")
    cl.shutdown(); return out, v
def compara_cassandra(j, r):
    dif = []; a = [s for s in j["sai"] if s["t"] in ("linhas", "erro")]; r = [x for x in r if x]
    if len(a) != len(r): return [f"número de respostas: jogo {len(a)}, banco {len(r)}"]
    for s, q in zip(a, r):
        if s["t"] == "erro" or "erro" in q:
            if s["t"] != "erro" or s["msg"][:40] not in q.get("erro", ""): dif.append(f"erro: jogo {s.get('msg')!r}, banco {q.get('erro')!r}")
            continue
        x, y = num(s["linhas"]), num(q["linhas"])
        if not ordenado("col", j["codigo"]): x, y = sorted(x, key=igual), sorted(y, key=igual)
        if [n.replace(" ", "") for n in s["nomes"]] != [re.sub(r"^system_", "", n).replace(" ", "") for n in q["nomes"]] and "(" not in "".join(s["nomes"]): dif.append(f"colunas: jogo {s['nomes']}, banco {q['nomes']}")
        if igual(x) != igual(y): dif.append(f"linhas: jogo {igual(x)[:300]}\n      banco {igual(y)[:300]}")
    return dif

def neo4j_(js):
    from neo4j import GraphDatabase; from neo4j.graph import Node, Relationship
    limpa = lambda x: {"no": list(x.labels), "p": dict(x)} if isinstance(x, Node) else {"rel": x.type, "p": dict(x)} if isinstance(x, Relationship) else [limpa(y) for y in x] if isinstance(x, list) else x
    d = GraphDatabase.driver("bolt://127.0.0.1:7687"); out = []
    with d.session() as s:
        v = s.run("CALL dbms.components() YIELD versions RETURN versions[0]").single()[0]
        for j in js:
            s.run("MATCH (n) DETACH DELETE n").consume()
            for c in filter(str.strip, j["antes"].split(";")): s.run(c).consume()
            r = []
            for c in filter(str.strip, j["codigo"].split(";")):
                try: q = s.run(c); ks = q.keys(); ls = [[limpa(x) for x in l.values()] for l in q]; r.append({"nomes": list(ks), "linhas": ls}) if ks else None
                except Exception as e: r.append({"erro": str(e)}); break
            out.append(r)
    d.close(); return out, v
def compara_neo4j(j, r):
    dif = []; a = [s for s in j["sai"] if s["t"] in ("linhas", "erro")]; r = [x for x in r if x]
    if len(a) != len(r): return [f"número de respostas: jogo {len(a)}, banco {len(r)}"]
    for s, q in zip(a, r):
        if "erro" in q or s["t"] == "erro": dif.append(f"erro: jogo {s.get('msg')!r}, banco {q.get('erro')!r}"); continue
        x, y = num(s["linhas"]), num(q["linhas"])
        if "collect(" in j["codigo"] and not ordenado("grafo", j["codigo"]): x, y = ([[sorted(c, key=igual) if isinstance(c, list) else c for c in l] for l in t] for t in (x, y))   # a ordem de collect é por conta do banco
        if not ordenado("grafo", j["codigo"]): x, y = sorted(x, key=igual), sorted(y, key=igual)
        if s["nomes"] != q["nomes"]: dif.append(f"colunas: jogo {s['nomes']}, banco {q['nomes']}")
        if igual(x) != igual(y): dif.append(f"linhas: jogo {igual(x)[:300]}\n      banco {igual(y)[:300]}")
    return dif

BANCOS = {"doc": ("MongoDB", mongo, compara_mongo), "kv": ("Redis", redis_, compara_redis), "col": ("Cassandra", cassandra_, compara_cassandra), "grafo": ("Neo4j", neo4j_, compara_neo4j)}
def escreve(res):
    L = ["# Conferência nos bancos de verdade", "", f"O jogo roda as consultas em motores pequenos, escritos para o curso (`js/motor/`). Cada consulta das missões e cada receita da oficina também rodou no banco de verdade, com os mesmos dados, e as respostas foram comparadas. Última conferência: {dt.date.today():%d/%m/%Y}.", "",
         "| Banco | Versão | Execuções | Iguais | Sem como rodar |", "|---|---|---:|---:|---:|"]
    for m, (v, l) in res.items(): f = sum(d is None for _, d in l); L.append(f"| {BANCOS[m][0]} | {v} | {len(l)} | {len(l)-f} | {f} |")
    L += ["", "## O que é comparado", "", "- **MongoDB:** os documentos ou o valor devolvidos, quantos foram achados, mudados e apagados, a mensagem de erro e o medidor: `totalDocsExamined` e `totalKeysExamined` do `explain('executionStats')`.", "- **Redis:** a resposta de cada comando. `@clock +N`, que só existe no jogo, vira a redução do prazo das chaves em N segundos.", "- **Cassandra:** colunas, linhas, ordem dentro da partição e a recusa com `ALLOW FILTERING`.", "- **Neo4j:** colunas, linhas e ordem.", "",
          "## Diferenças conhecidas", "", "- **`$vectorSearch`** não existe no `mongod` sozinho: precisa do processo de busca `mongot` ou do Atlas. Essas consultas não rodaram no banco de verdade. No jogo, a busca é exata, com a nota de cosseno que a documentação descreve, `(1 + cosseno) / 2`.", "- **Índice com prazo:** a faxina do MongoDB segue o relógio da máquina e não dá para adiantar. As consultas com `@clock` ficaram de fora; no jogo, some quem passou do prazo em `expireAfterSeconds`.", "- **`$lookup`:** o medidor do jogo não soma as chaves lidas na coleção de fora; o MongoDB soma.", "- **Sem ordem pedida,** o jogo devolve sempre na mesma ordem. O MongoDB, o Neo4j e o Cassandra, entre partições, podem devolver em outra. A comparação ignora a ordem nesses casos, e as missões avisam.", "- **`_id` gerado:** cada banco cria o seu.", "- **Medidor do Cassandra e do Neo4j:** partições, linhas, nós e relações são contados pelo motor do jogo. O Cassandra mede isso com `TRACING ON` e o Neo4j com `PROFILE`, em outras unidades.", "- **Réplicas, partições entre servidores, quórum e cópia de segurança** (mundos 9 a 11) são simulações, com rede e falhas marcadas de antemão. Não são comparadas com um conjunto real de servidores.", "",
          "## Como repetir", "", "```", "pip install cassandra-driver redis neo4j", "docker run -d --name pg-mongo --network host mongo:9 --port 27117", "docker run -d --name pg-redis --network host redis:8 --port 7379", "docker run -d --name pg-cass --network host cassandra:5", "docker run -d --name pg-neo --network host -e NEO4J_AUTH=none neo4j:2026.11.0-community", "python3 ferramentas/conferir_bancos.py", "```", "", "Com alguma diferença, o programa mostra a consulta e as duas respostas, e este arquivo não é reescrito.", "", "## Consultas", ""]
    for m, (v, l) in res.items():
        L += [f"### {BANCOS[m][0]}", ""]
        for j, d in l: L += [("- igual: " if d is not None else "- não rodou: ") + "`` " + re.sub(r"\s+", " ", j["codigo"]).strip()[:230] + (" …" if len(re.sub(r"\s+", " ", j["codigo"]).strip()) > 230 else "") + " ``"]
        L.append("")
    (RAIZ / "docs/conferencia-bancos-reais.md").write_text("\n".join(L), encoding="utf-8")
if __name__ == "__main__":
    so = sys.argv[1:] or list(BANCOS); res = {}
    def um(m): nome, f, cmp = BANCOS[m]; js = [j for j in JOGO if j["motor"] == m]; r, v = f(js); return m, v, [(j, cmp(j, x)) for j, x in zip(js, r)]
    with ThreadPoolExecutor(4) as ex: res = {m: (v, l) for m, v, l in ex.map(um, so)}
    ruim = 0
    for m, (v, l) in res.items():
        fora = [j for j, d in l if d is None]; dif = [(j, d) for j, d in l if d]; ruim += len(dif)
        print(f"{BANCOS[m][0]} {v}: {len(l)} execuções, {len(l)-len(fora)-len(dif)} iguais, {len(dif)} diferentes, {len(fora)} sem como rodar aqui")
        for j, d in dif: print("  -", j["codigo"].replace("\n", " ")[:260]); [print("     ", x) for x in d]
    if so == list(BANCOS) and not ruim: escreve(res)
    sys.exit(bool(ruim))
