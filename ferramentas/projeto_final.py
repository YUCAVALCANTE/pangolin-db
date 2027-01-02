"""Projeto final do Pangolin.db: "A praça nova". Doze passos, 100 pontos, sem dica. Rubrica do GDD: modelo 35, medidas 25, falha 25, defesa 15."""
from conteudo import *

def dec(tema, dim, lab, pontos, ok, nao, essencial=False, contexto=None):
    e = {k: v for k, v in lab.items() if k != "enunciado"}
    d = {"tema": tema, "dimensao": dim, "enunciado": lab["enunciado"], "lab": e, "pontos": pontos, "porque_ok": ok, "porque_nao": nao}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
def esc(tema, dim, enunciado, opcoes, essencial=False, contexto=None):
    d = {"tema": tema, "dimensao": dim, "enunciado": enunciado, "opcoes": [{"texto": t, "pontos": p, "porque": q} for t, p, q in opcoes]}
    if essencial: d["essencial"] = True
    if contexto: d["contexto"] = contexto
    return d
V = L("—", "—"); PV = [V, V]
FOLHA = tabela([L("o que se pergunta", "what is asked"), L("com que frequência", "how often"), L("quanto tolera", "what it tolerates")], [
  [L("**A.** Abrir a tela de uma peça, com as 3 avaliações mais novas", "**A.** Open a piece's screen, with its 3 newest reviews"), L("400 por segundo", "400 a second"), L("dado de até 1 minuto atrás", "data up to 1 minute old")],
  [L("**B.** Os pedidos abertos de uma banca, do mais novo ao mais antigo", "**B.** A stall's open orders, newest first"), L("5 por segundo", "5 a second"), L("sempre o dado atual", "always current data")],
  [L("**C.** Vender uma peça única", "**C.** Sell a one-off piece"), L("1 por segundo", "1 a second"), L("nunca vender duas vezes", "never sell it twice")],
  [L("**D.** Gravar um pedido no dia do festival", "**D.** Save an order on festival day"), L("12.000 por minuto", "12,000 a minute"), L("nenhum recusado", "none refused")],
  [L("**E.** Voltar depois de um desastre", "**E.** Come back after a disaster"), L("esperamos que nunca", "never, we hope"), L("perder até 5 minutos, voltar em 1 hora", "lose 5 minutes at most, back in 1 hour")]], L("A folha de perguntas da Praça do Rio", "River Plaza's sheet of questions"))
PED = "@gera pedidos 1200 dias=20 bancas=12"
LIDAS_B = mede("doc", "db.pedidos.find({ banca: 12, status: 'aberto' })", PED, "devolvidos")
UNI = "db.pecas.insertMany([{ _id: 7, nome: 'vaso', estoque: 1, avisos: [] }, { _id: 8, nome: 'sino', estoque: 6, avisos: [] }])"
UNI0 = "db.pecas.insertMany([{ _id: 7, nome: 'vaso', estoque: 0, avisos: ['vendida'] }])"
AVA = """db.avaliacoes.insertMany([{ peca: 1, nota: 5 }, { peca: 1, nota: 4 }, { peca: 2, nota: 5 }, { peca: 3, nota: 2 }, { peca: 3, nota: 5 }, { peca: 4, nota: 4 }, { peca: 4, nota: 4 }, { peca: 4, nota: 5 }])"""
EMB = """db.pecas.insertMany([
  { _id: 1, nome: 'vaso', avaliacoes: [{ cliente: 'ana', nota: 5 }, { cliente: 'rui', nota: 4 }] },
  { _id: 2, nome: 'sino', avaliacoes: [{ cliente: 'bia', nota: 3 }] },
  { _id: 3, nome: 'tapete', avaliacoes: [{ cliente: 'rui', nota: 5 }, { cliente: 'ana', nota: 2 }, { cliente: 'ana', nota: 4 }] }
])"""

PROJETO = {
 "id": "projeto-final", "minimo": 75,
 "titulo": L("A praça nova", "The new plaza"),
 "cenario": L("A Praça do Rio abre em um mês, com 60 bancas e um festival por ano. Ninguém desenhou os dados. Dona Suri trouxe a folha de perguntas, o Mestre Rejunte trouxe a desconfiança, e eu trouxe as pedras. O desenho é seu.", "River Plaza opens in a month, with 60 stalls and one festival a year. Nobody has designed the data. Dona Suri brought the sheet of questions, Mestre Rejunte brought his doubts, and I brought the stones. The design is yours."),
 "como": L("São doze passos, sem dica. Vale 100 pontos e passa com **75**.\n- Quatro passos são **essenciais**: vender a peça única, medir a consulta da banca, revisar o plano de falha e atender ao pedido de exclusão. Neles, só o acerto completo vale.\n- No meio do caminho chega uma pergunta nova, que a folha não previa.\n- Dá para refazer quantas vezes quiser. Vale a melhor nota.\n- No fim, você leva o parecer por dimensão, o registro de decisão e um arquivo para rodar tudo num MongoDB de verdade.", "There are twelve steps and no hints. It's worth 100 points and the pass mark is **75**.\n- Four steps are **essential**: selling the one-off piece, measuring the stall's query, reviewing the failure plan and handling the deletion request. On those, only a fully right answer counts.\n- Midway, a new question arrives that the sheet didn't foresee.\n- You can redo it as many times as you like. Your best score counts.\n- At the end you get a verdict for each dimension, the decision record and a file to run it all on a real MongoDB."),
 "entrega": L("""REGISTRO DE DECISÃO: OS DADOS DA PRAÇA DO RIO

SITUAÇÃO
60 bancas. Tela da peça 400 vezes por segundo; 12.000 pedidos por minuto no festival.
Peça única não pode ser vendida duas vezes. Perda aceita: 5 minutos. Volta: 1 hora.

OPÇÕES
1. Relacional com índices e tabela de pedidos dividida por banca e dia.
2. Banco de documentos, com pedidos divididos por banca e dia.
3. Não dividir nada e comprar uma máquina maior.

DECISÃO
Um banco só, com documentos. A opção 1 também atende à folha; a equipe escolheu a 2 porque a tela da peça sai de uma leitura.

MEDIDAS (1.200 pedidos de teste)
Pedidos abertos da banca 12: de 1.200 documentos lidos sem índice para só os que voltam na resposta.
Festival: nenhuma placa passa de 4.500 por minuto com a chave banca e data, dividindo a banca maior em 8 partes.

FALHA E RECUPERAÇÃO
Três cópias, gravação confirmada pela maioria. Sem maioria, a venda de peça única é recusada.
Cópia diária e diário das gravações em outra cidade, com ensaio de restauração todo mês.

O QUE FICOU PIOR
O nome do artesão se repete nas peças: mudá-lo exige atualizar todas.
O total da banca maior junta 8 partes.
"Todos os pedidos de um cliente" passa por todas as placas.

REVER SE
Os relatórios novos virarem rotina, ou se a lista de avaliações embutidas passar de 3.""", """DECISION RECORD: RIVER PLAZA'S DATA

SITUATION
60 stalls. Piece screen 400 times a second; 12,000 orders a minute at the festival.
A one-off piece can't be sold twice. Accepted loss: 5 minutes. Recovery: 1 hour.

OPTIONS
1. Relational with indexes, and an orders table split by stall and day.
2. Document database, with orders split by stall and day.
3. Split nothing and buy a bigger machine.

DECISION
A single database, with documents. Option 1 also meets the sheet; the team chose 2 because the piece screen comes from one read.

MEASUREMENTS (1,200 test orders)
Stall 12's open orders: from 1,200 documents read with no index to only those returned in the answer.
Festival: no slab exceeds 4,500 a minute with the stall and date key, splitting the largest stall into 8 parts.

FAILURE AND RECOVERY
Three copies, writes confirmed by a majority. Without a majority, selling a one-off piece is refused.
Daily copy and write log in another city, with a restore drill every month.

WHAT GOT WORSE
The maker's name is repeated in the pieces: changing it means updating them all.
The largest stall's total gathers 8 parts.
"All of a customer's orders" goes through every slab.

REVIEW IF
New reports become routine, or if the embedded review list goes past 3."""),
 "decisoes": [
  esc(L("A primeira pergunta", "The first question"), "modelo", L("Antes de desenhar, falta uma informação na folha que muda o desenho da tela da peça. Qual você pede primeiro?", "Before designing, the sheet is missing a piece of information that changes the piece screen's design. Which do you ask for first?"), [
    (L("“Qual banco de dados a equipe gostaria de aprender?”", "“Which database would the team like to learn?”"), 0, L("Gosto importa no fim. Não muda o que a tela precisa ler.", "Taste matters at the end. It doesn't change what the screen needs to read.")),
    (L("“Quantas avaliações uma peça pode chegar a ter?”", "“How many reviews can a piece end up having?”"), 5, L("Decide o que embutir. Três cabem na peça; milhares, não.", "It decides what to embed. Three fit in the piece; thousands don't.")),
    (L("“De que cor será o fundo da tela da peça no celular?”", "“What background colour will the piece screen have on phones?”"), 0, L("Não mexe em nenhum dado.", "It doesn't touch any data."))], contexto=[FOLHA]),
  dec(L("O documento da peça", "The piece document"), "modelo", montar(L("Monte o documento que responde à pergunta **A** numa leitura só, sem crescer para sempre nem carregar o que a tela não mostra. Um artesão quase nunca muda de nome", "Build the document that answers question **A** in a single read, without growing forever or carrying what the screen doesn't show. Makers hardly ever change their name"), L("uma peça", "a piece"), [
      ("nome", "'vaso azul'", True, None), ("preco", "90", True, None), ("artesao", "{ _id: 4, nome: 'Nina' }", True, None), ("ultimas", "[«3 avaliações mais novas|3 newest reviews»]", True, None),
      ("avaliacoes", "[«todas, desde o início|all of them, from the start»]", False, L("Cresce sem limite, e a tela só mostra 3.", "It grows without limit, and the screen only shows 3.")), ("compradores", "[«nomes e endereços|names and addresses»]", False, L("A tela não mostra, e é dado pessoal na página mais aberta do sistema.", "The screen doesn't show it, and it's personal data on the system's most opened page.")), ("outras_pecas", "[«catálogo do artesão|the maker's catalogue»]", False, L("Nenhuma pergunta da folha pede isso.", "No question on the sheet asks for it."))], V, PV), 10,
    L("Uma leitura entrega a tela inteira. O nome do artesão se repete de propósito, e as avaliações completas vivem na própria coleção.", "One read delivers the whole screen. The maker's name is repeated on purpose, and the full reviews live in their own collection."), L("Sobrou ou faltou peça. A tela pede nome, preço, artesão e as 3 avaliações mais novas, e nada que cresça sem fim.", "There's a piece too many or too few. The screen needs the name, price, maker and 3 newest reviews, and nothing that grows forever."), contexto=[FOLHA]),
  dec(L("A peça única", "The one-off piece"), "modelo", emB(L("Duas pessoas clicam em comprar a peça 7 no mesmo instante. Escreva **uma só gravação** que baixe o `estoque` em 1 e acrescente `'vendida'` a `avisos`, mas somente se ainda houver estoque", "Two people click to buy piece 7 at the same instant. Write **a single write** that lowers `estoque` by 1 and adds `'vendida'` to `avisos`, but only if there's still stock"), "doc", "db.pecas.updateOne(\n  { _id: 7 },\n  { $inc: { estoque: -1 } }\n)", [caso(L("a primeira compra leva a peça", "the first purchase takes the piece"), sonda="db.pecas.find({ _id: 7 })"), caso(L("a segunda compra não muda nada", "the second purchase changes nothing"), antes=UNI0, sonda="db.pecas.find({ _id: 7 })"), caso(L("as outras peças ficam iguais", "the other pieces stay the same"), sonda="db.pecas.find({ _id: 8 })")],
      "db.pecas.updateOne(\n  { _id: 7, estoque: { $gt: 0 } },\n  { $inc: { estoque: -1 }, $push: { avisos: 'vendida' } }\n)", V, PV, antes=UNI, mostra=[colecao("pecas", UNI)]), 10, L("A condição e a mudança vão na mesma gravação. O banco atende uma por vez, e a segunda não encontra mais a peça disponível.", "The condition and the change go in the same write. The database handles one at a time, and the second no longer finds the piece available."),
    L("Um dos testes não passou. O filtro precisa de `estoque: { $gt: 0 }`, e a mudança, de `$inc` e `$push` juntos.", "One of the tests failed. The filter needs `estoque: { $gt: 0 }`, and the change needs `$inc` and `$push` together."), True),
  dec(L("A consulta da banca", "The stall's query"), "medidas", emB(L("Pergunta **B**. Crie o índice que faz esta consulta ler **só os documentos que devolve**, sem ordenar na memória, e rode a consulta", "Question **B**. Create the index that makes this query read **only the documents it returns**, without sorting in memory, and run the query"), "doc", "db.pedidos.createIndex({ dia: -1 })\ndb.pedidos.find({ banca: 12, status: 'aberto' }).sort({ dia: -1 })", [caso(L("a mesma resposta", "the same answer"), solta=True), caso(L("lê só o que devolve", "reads only what it returns"), olha="lidas", op="<=", x=LIDAS_B)], "db.pedidos.createIndex({ banca: 1, status: 1, dia: -1 })\ndb.pedidos.find({ banca: 12, status: 'aberto' }).sort({ dia: -1 })", V, PV, antes=PED, mostra=[colecao("pedidos", PED, 4)]), 10,
    L("Igualdades primeiro, ordem depois. A consulta entra no lugar certo do índice e sai com a resposta pronta.", "Equalities first, sort after. The query enters the index at the right place and leaves with the answer ready."), L("A consulta ainda lê pedidos que joga fora. Ponha no índice os dois campos da igualdade e depois o da ordem: `{ banca: 1, status: 1, dia: -1 }`.", "The query still reads orders it throws away. Put both equality fields in the index, then the sort one: `{ banca: 1, status: 1, dia: -1 }`."), True),
  dec(L("Quanto cresce", "How much it grows"), "medidas", numero(L("Fora do festival são 300.000 pedidos por dia, e cada um ocupa 1 KB. Quantos **GB** em um ano de 365 dias, sem contar cópias nem índices? Use 1 GB = 1.000.000 KB", "Outside the festival there are 300,000 orders a day, each taking 1 KB. How many **GB** in a 365-day year, not counting copies or indexes? Use 1 GB = 1,000,000 KB"), 109.5, V, PV, unidade="GB", tolerancia=0.6), 5,
    L("300.000 × 365 = 109,5 milhões de KB, ou 109,5 GB. Com três cópias e índices, conte com umas quatro vezes isso. Ainda cabe num servidor: o que pede divisão é o pico do festival.", "300,000 × 365 = 109.5 million KB, or 109.5 GB. With three copies and indexes, count on about four times that. It still fits on one server: what calls for splitting is the festival's peak."), L("300.000 pedidos × 1 KB × 365 dias = 109.500.000 KB. Divida por um milhão.", "300,000 orders × 1 KB × 365 days = 109,500,000 KB. Divide by a million.")),
  dec(L("O dia do festival", "Festival day"), "medidas", bancada(L("São 4 servidores, cada um aguenta **4.500** pedidos por minuto, e a banca 12 faz metade das vendas. Escolha a chave e as partes: ninguém passa do limite, e a pergunta “pedidos da banca 12 hoje” junta **no máximo 8** partes", "There are 4 servers, each can take **4,500** orders a minute, and stall 12 makes half of the sales. Choose the key and the parts: nobody exceeds the limit, and the question “stall 12's orders today” gathers **8 parts at most**"), [param("chave", L("Chave", "Key"), [op("dia", "data", "date"), op("pedido", "número do pedido", "order number"), op("bancadia", "banca e data", "stall and date")], ini="dia"), param("partes", L("Partes da banca 12", "Parts for stall 12"), [op(1, "1"), op(4, "4"), op(8, "8")], ini=1)], [med("maior", "servidor mais cheio", "fullest server"), med("leParts", "partes lidas", "parts read"), med("lePlacas", "servidores consultados", "servers consulted")], {"chave": "bancadia", "partes": 8}, V, PV,
      sim="festival", fixos={"grande": .5}, metas=[meta(L("ninguém acima de 4.500", "nobody above 4,500"), "maior", "<=", 4500), meta(L("no máximo 8 partes na leitura", "8 parts at most when reading"), "leParts", "<=", 8), meta(L("só lê pedidos da banca 12", "reads only stall 12's orders"), "soBanca", "==", 1)]), 10,
    L("A chave tem a pergunta dentro, e só a banca enorme foi dividida. As outras 59 continuam com uma leitura.", "The key has the question inside it, and only the huge stall was split. The other 59 still need a single read."), L("Com a data, tudo cai num servidor. Com o número do pedido, a pergunta varre todos os pedidos do mercado. Com banca e data, falta dividir a banca 12 em 8.", "With the date, everything lands on one server. With the order number, the question sweeps every order in the market. With stall and date, stall 12 still needs splitting into 8.")),
  dec(L("A pergunta que chegou no meio", "The question that arrived midway"), "modelo", emB(L("A prefeitura pede uma vitrine com **as peças de nota média 4 ou mais e pelo menos 2 avaliações**, da melhor média para a pior. Devolva `_id` (a peça), `media` e `quantas`", "The city wants a shop window with **the pieces averaging 4 or more with at least 2 reviews**, best average first. Return `_id` (the piece), `media` and `quantas`"), "doc", "db.avaliacoes.aggregate([\n  { $match: { nota: { $gte: 4 } } },\n  { $group: { _id: '$peca', media: { $avg: '$nota' }, quantas: { $sum: 1 } } },\n  { $sort: { media: -1 } }\n])", [caso(L("as peças certas, em ordem", "the right pieces, in order")), caso(L("com outras avaliações", "with other reviews"), antes="db.avaliacoes.insertMany([{ peca: 9, nota: 1 }, { peca: 9, nota: 5 }, { peca: 9, nota: 5 }, { peca: 6, nota: 5 }, { peca: 6, nota: 5 }, { peca: 5, nota: 4 }, { peca: 5, nota: 5 }])")],
      "db.avaliacoes.aggregate([\n  { $group: { _id: '$peca', media: { $avg: '$nota' }, quantas: { $sum: 1 } } },\n  { $match: { media: { $gte: 4 }, quantas: { $gte: 2 } } },\n  { $sort: { media: -1 } }\n])", V, PV, antes=AVA, mostra=[colecao("avaliacoes", AVA)]), 10, L("O filtro vem depois do grupo, porque fala da média, e não de cada nota. E deu para responder sem banco novo nem formato novo: sinal de que o desenho aguenta mudança.", "The filter comes after the group, because it's about the average, not each score. And it could be answered with no new database or format: a sign the design copes with change."),
    L("Filtrar as notas **antes** do `$group` esconde as ruins e engorda a média. Agrupe primeiro e filtre `media` e `quantas` depois.", "Filtering the scores **before** `$group` hides the bad ones and inflates the average. Group first, then filter `media` and `quantas`.")),
  esc(L("A ponte caiu", "The bridge is down"), "falha", L("O servidor da outra margem perdeu contato com os outros dois. Chega lá uma compra da peça única. O que ele faz?", "The server on the other bank lost contact with the other two. A purchase of the one-off piece arrives there. What does it do?"), [
    (L("Aceita a venda e resolve com “a última vence” quando a ponte voltar", "It accepts the sale and settles it with “last one wins” when the bridge is back"), 0, L("Duas pessoas pagam pela mesma peça, e uma descobre depois.", "Two people pay for the same piece, and one finds out later.")),
    (L("Recusa a venda com um aviso claro, e continua mostrando as peças", "It refuses the sale with a clear message, and keeps showing the pieces"), 5, L("A venda única precisa da maioria. Olhar a vitrine tolera dado velho, como diz a folha.", "A one-off sale needs the majority. Browsing tolerates old data, as the sheet says.")),
    (L("Desliga tudo naquela margem até que os três servidores concordem", "It shuts everything down on that bank until all three servers agree"), 0, L("Ninguém pediu isso: a vitrine pode seguir aberta.", "Nobody asked for that: the shop window can stay open."))], contexto=[FOLHA]),
  dec(L("Revisar o plano de falha", "Reviewing the failure plan"), "falha", cacar(L("Um ajudante escreveu o plano. Marque as **três** linhas que não se sustentam", "A helper wrote the plan. Mark the **three** lines that don't hold up"), "«plano-de-falha.txt|failure-plan.txt»", """
«Três cópias dos dados, e cada gravação espera a maioria.|Three copies of the data, and each write waits for the majority.»
«Com três cópias, não precisamos de cópia de segurança.|With three copies, we don't need backups.»
«Uma cópia completa por dia, guardada em outra cidade.|One full copy a day, kept in another city.»
«Guardar também o diário das gravações, de 5 em 5 minutos.|Also keep the log of writes, every 5 minutes.»
«A restauração está garantida, porque a cópia termina sem erro.|The restore is guaranteed, because the copy finishes without errors.»
«Uma vez por mês, restaurar num servidor separado e marcar o tempo.|Once a month, restore to a separate server and time it.»
«A vitrine entra no banco com a conta do administrador, para não travar.|The shop window signs in with the administrator's account, so it never gets stuck.»
«Quem aplica a migração confere antes se há cópia restaurável.|Whoever runs the migration first checks there's a restorable copy.»
""", ["Com três cópias", "está garantida", "administrador"], V, PV), 10,
    L("Réplica copia o engano, cópia sem ensaio é esperança, e a vitrine só precisa ler.", "Replicas copy the mistake, an untested backup is a hope, and the shop window only needs to read."), L("Procure quem confunde réplica com cópia, quem dá por certo o que não foi testado, e quem recebeu chave demais.", "Look for the one confusing replicas with backups, the one taking untested things for granted, and the one given too many keys."), True),
  dec(L("“Apaguem o que é meu”", "“Delete what's mine”"), "falha", emB(L("A Ana pediu para sair. As avaliações dela estão **dentro** das peças. Tire só as dela e deixe as dos outros", "Ana asked to leave. Her reviews are **inside** the pieces. Remove only hers and leave everyone else's"), "doc", "db.pecas.deleteMany({ 'avaliacoes.cliente': 'ana' })", [caso(L("nada da Ana ficou", "nothing of Ana's remains"), sonda="db.pecas.countDocuments({ 'avaliacoes.cliente': 'ana' })"), caso(L("as peças e as outras avaliações continuam", "the pieces and the other reviews remain"), sonda="db.pecas.find().sort({ _id: 1 })")],
      "db.pecas.updateMany(\n  { 'avaliacoes.cliente': 'ana' },\n  { $pull: { avaliacoes: { cliente: 'ana' } } }\n)", V, PV, antes=EMB, mostra=[colecao("pecas", EMB)]), 10, L("`$pull` tira da lista todos os itens que combinam. Falta repetir na coleção de avaliações, no cache e na busca, e anotar o pedido para reaplicar depois de uma restauração.", "`$pull` removes every matching item from the list. It still has to be repeated in the reviews collection, the cache and the search, and the request noted so it's applied again after a restore."),
    L("Um dos testes não passou. `deleteMany` apaga a peça inteira. Use `updateMany` com `$pull: { avaliacoes: { cliente: 'ana' } }`.", "One of the tests failed. `deleteMany` deletes the whole piece. Use `updateMany` with `$pull: { avaliacoes: { cliente: 'ana' } }`."), True),
  esc(L("Defender a escolha", "Defending the choice"), "defesa", L("O Mestre Rejunte pergunta: “E por que não um relacional?” Qual resposta se sustenta?", "Mestre Rejunte asks: “And why not a relational one?” Which answer holds up?"), [
    (L("“Serviria: atende à folha inteira, com índices e pedidos divididos por banca e dia. Se a equipe já o conhece, fique com ele.”", "“It would do: it meets the whole sheet, with indexes and orders split by stall and day. If the team already knows it, keep it.”"), 5, L("Certa. Um relacional atende a esta folha, e conhecer a ferramenta vale muito.", "Right. A relational database meets this sheet, and knowing the tool is worth a lot.")),
    (L("“Serviria. Escolhi documentos porque a tela mais aberta sai de uma leitura, e aceito atualizar o nome do artesão em várias peças.”", "“It would do. I chose documents because the most opened screen comes from one read, and I accept updating the maker's name in several pieces.”"), 5, L("Certa também. Diz o ganho, com a pergunta que o justifica, e diz o preço.", "Also right. It states the gain, with the question that justifies it, and states the price.")),
    (L("“Porque relacional não escala, não aceita lista nenhuma e ficou para trás. As empresas grandes já trocaram todas.”", "“Because relational doesn't scale, can't take lists of any kind and has been left behind. All the big companies have switched.”"), 0, L("Nada disso é verdade, e nada fala da praça.", "None of that is true, and none of it is about the plaza."))]),
  dec(L("O registro de decisão", "The decision record"), "defesa", cacar(L("Este é o rascunho do registro. Marque as **três** linhas que um bom registro não teria", "This is the record's draft. Mark the **three** lines a good record wouldn't have"), "«registro.txt|record.txt»", """
«Situação: tela da peça aberta 400 vezes por segundo; pico de 12.000 pedidos por minuto.|Situation: piece screen opened 400 times a second; peak of 12,000 orders a minute.»
«Opções: relacional com índices, documentos, ou não mudar nada.|Options: relational with indexes, documents, or no change.»
«Escolhemos o mais moderno, que é o que o mercado usa.|We chose the most modern one, which is what the market uses.»
«Medida: com 1.200 pedidos de teste, a consulta da banca lê só o que devolve.|Measurement: with 1,200 test orders, the stall's query reads only what it returns.»
«O teste com 1.200 pedidos prova que aguenta 100 milhões.|The test with 1,200 orders proves it can take 100 million.»
«Ficou pior: mudar o nome de um artesão atualiza todas as peças dele.|Got worse: changing a maker's name updates all their pieces.»
«Não há nenhum risco conhecido.|There are no known risks.»
«Rever se: o pico passar de 15.000 pedidos por minuto.|Review if: the peak exceeds 15,000 orders a minute.»
""", ["mais moderno", "aguenta 100 milhões", "nenhum risco"], V, PV), 10,
    L("Moda não é motivo, teste pequeno não prova tamanho grande, e registro sem risco esconde o que vigiar.", "Fashion isn't a reason, a small test doesn't prove large scale, and a record with no risks hides what to watch."), L("Procure um motivo que não fala da praça, uma conclusão maior que o teste e uma promessa de perfeição.", "Look for a reason that isn't about the plaza, a conclusion larger than the test and a promise of perfection.")),
 ],
}
DIMS = ("modelo", "medidas", "falha", "defesa")
pts = lambda d: d.get("pontos") or max(o["pontos"] for o in d["opcoes"])
assert {k: sum(pts(d) for d in PROJETO["decisoes"] if d["dimensao"] == k) for k in DIMS} == {"modelo": 35, "medidas": 25, "falha": 25, "defesa": 15}
