"""Ato 1, Peça: mundos 1 (Pebble), 2 (Tray) e 3 (Pattern)."""
from conteudo import *
M = []

# ============================== 01 · PEBBLE ==============================
TRES = """db.produtos.insertMany([
  { _id: 1, nome: 'tapete', preco: 90, medidas: { largura: 2, comprimento: 3 }, cores: ['azul', 'areia'] },
  { _id: 2, nome: 'vaso', preco: 35, litros: 4, cores: ['telha'] },
  { _id: 3, nome: 'chá', preco: 12, validade: '2027-08-30' }
])"""
M.append(missao("m01a", L("O cartão do tapete", "The rug's card"), "rejunte",
    L("Meu livro tem uma coluna para cada coisa: nome, preço, litros, validade. Hoje a Dona Suri trouxe um tapete, que tem largura, comprimento e duas cores. Onde eu escrevo isso?",
      "My book has a column for everything: name, price, litres, expiry. Today Dona Suri brought a rug, which has a width, a length and two colours. Where do I write that?"),
    L("""Numa **tabela**, todas as linhas têm as mesmas colunas. O que não serve para um produto fica vazio, e o que aparece de novo pede uma coluna a mais para todos.
Num **documento**, cada registro leva só os campos que tem. O tapete leva medidas e cores. O chá leva validade.
Um campo pode guardar outro documento dentro dele, como `medidas`, ou uma lista, como `cores`. No mosaico do mercado, cada pedrinha é um valor e o desenho inteiro é um documento.""",
      """In a **table**, every row has the same columns. What doesn't fit a product stays empty, and anything new needs one more column for everybody.
In a **document**, each record carries only the fields it has. The rug carries measurements and colours. The tea carries an expiry date.
A field can hold another document inside it, like `medidas`, or a list, like `cores`. In the market's mosaic, each pebble is a value and the whole picture is a document."""),
    [termo(L("documento", "document"), L("Um registro com nome para cada valor. Pode ter listas e outros documentos dentro.", "A record with a name for each value. It can hold lists and other documents.")),
     termo(L("campo", "field"), L("O nome de um valor dentro do documento, como `preco`.", "The name of a value inside the document, such as `preco`.")),
     termo(L("coleção", "collection"), L("O lugar onde documentos parecidos ficam juntos. Faz o papel que a tabela faz no banco relacional.", "Where similar documents live together. It plays the part a table plays in a relational database."))],
    [montar(L("Monte o cartão do tapete só com as pedras que são dele.", "Build the rug's card using only the pebbles that belong to it."), L("produtos", "products"),
        [("nome", "'tapete'", True, None), ("litros", "null", False, L("Tapete não tem litros. No documento, o campo que não existe simplesmente não entra.", "A rug has no litres. In a document, a field that doesn't exist just isn't there.")),
         ("preco", "90", True, None), ("medidas", "{ largura: 2, comprimento: 3 }", True, None), ("validade", "null", False, L("A validade é do chá. Não precisa deixar o lugar vazio no tapete.", "The expiry date is the tea's. There's no need to leave an empty slot on the rug.")),
         ("cores", "['azul', 'areia']", True, None)],
        L("O documento do tapete tem quatro campos. `medidas` guarda outro documento e `cores` guarda uma lista. Os campos do vaso e do chá nem aparecem.", "The rug's document has four fields. `medidas` holds another document and `cores` holds a list. The vase's and the tea's fields aren't there at all."),
        [L("Pergunte de cada pedra: o tapete tem isso?", "Ask of each pebble: does the rug have this?"), L("Um campo com `null` só ocupa lugar. Deixe de fora o que não é do tapete.", "A field holding `null` only takes up room. Leave out what isn't the rug's.")]),
     numero(L("No livro em tabela, quantas casas ficam vazias com estes três produtos?", "In the table version, how many cells stay empty with these three products?"), 8,
        L("O tapete deixa vazias 2 casas, o vaso 3 e o chá 3. São 8 casas vazias em 18. Com mil tipos de produto, a tabela teria centenas de colunas, quase todas vazias em cada linha.", "The rug leaves 2 cells empty, the vase 3 and the tea 3. That's 8 empty cells out of 18. With a thousand kinds of product, the table would have hundreds of columns, almost all empty in each row."),
        [L("Conte os traços, linha por linha.", "Count the dashes, row by row."), L("O tapete tem 2 casas vazias. Faltam as do vaso e as do chá.", "The rug has 2 empty cells. Now the vase's and the tea's.")], tolerancia=0,
        contexto=tabela([L("nome", "name"), L("preço", "price"), L("largura", "width"), L("comprimento", "length"), L("litros", "litres"), L("validade", "expiry")],
                        [[L("tapete", "rug"), 90, 2, 3, None, None], [L("vaso", "vase"), 35, None, None, 4, None], [L("chá", "tea"), 12, None, None, None, "2027-08-30"]])),
     emB(L("Guarde o vaso e o chá. Troque cada `___` pelo que falta.", "Store the vase and the tea. Replace each `___` with what's missing."), "doc",
        """db.produtos.insertMany([
  { _id: 2, nome: 'vaso', preco: 35, litros: ___ },
  { _id: 3, nome: 'chá', preco: 12, ___: '2027-08-30' }
])""",
        [caso(L("o vaso tem 4 litros", "the vase holds 4 litres"), sonda="db.produtos.find({ litros: 4 }, { nome: 1 })"), caso(L("a validade do chá está num campo com esse nome", "the tea's expiry date is in a field with that name"), sonda="db.produtos.find({ validade: { $exists: true } }, { nome: 1, validade: 1 })"),
         caso(L("os três produtos estão na coleção", "all three products are in the collection"), sonda="db.produtos.find({}, { nome: 1, preco: 1 })")],
        """db.produtos.insertMany([
  { _id: 2, nome: 'vaso', preco: 35, litros: 4 },
  { _id: 3, nome: 'chá', preco: 12, validade: '2027-08-30' }
])""",
        L("Cada documento entrou com os seus campos, e ninguém precisou mudar a coleção antes. `_id` é o identificador: se você não der um, o banco cria.", "Each document went in with its own fields, and nobody had to change the collection first. `_id` is the identifier: if you don't give one, the database makes it up."),
        [L("O vaso guarda 4 litros. O chá precisa do nome do campo da data.", "The vase holds 4 litres. The tea needs the name of the date field."), L("`litros` recebe o número 4, sem aspas. O campo do chá se chama `validade`.", "`litros` takes the number 4, without quotes. The tea's field is called `validade`.")],
        antes="""db.produtos.insertOne({ _id: 1, nome: 'tapete', preco: 90, medidas: { largura: 2, comprimento: 3 } })""", mostra=[tabela([L("produto", "product"), L("preço", "price"), L("o que mais ele tem", "what else it has")], [[L("vaso", "vase"), 35, L("4 litros", "4 litres")], [L("chá", "tea"), 12, L("vale até 30/08/2027", "good until 30 Aug 2027")]])])],
    montar(L("Chegou um livro usado. Monte o documento dele.", "A second-hand book arrived. Build its document."), L("produtos", "products"),
        [("nome", "'livro'", True, None), ("autores", "['Lia', 'Caio']", True, None), ("autor1", "'Lia'", False, L("Com dois autores, uma lista resolve: `autores`. Campos numerados são a tabela disfarçada.", "With two authors, a list does the job: `autores`. Numbered fields are a table in disguise.")),
         ("litros", "null", False, L("Livro não tem litros, e o campo vazio não ajuda ninguém.", "A book has no litres, and the empty field helps nobody.")), ("preco", "20", True, None), ("estado", "'usado'", True, None)],
        L("Os dois autores cabem numa lista só. Se chegar um livro com cinco autores, o formato continua servindo.", "Both authors fit in a single list. If a book with five authors turns up, the shape still works."),
        [L("Há duas formas de guardar os autores. Qual delas serve para um livro com cinco?", "There are two ways to store the authors. Which one also works for a book with five?"), L("Use `autores`, que é uma lista, e deixe `autor1` de fora.", "Use `autores`, which is a list, and leave `autor1` out.")]),
    L("No documento, cada registro leva só os campos que tem. Lista e documento dentro de campo são normais.", "In a document, each record carries only the fields it has. Lists and documents inside a field are normal."),
    [escolha(L("Um produto novo tem um campo que nenhum outro tem. Num banco de documentos, o que é preciso fazer antes de guardar?", "A new product has a field no other product has. In a document database, what must you do before storing it?"),
        [(L("Nada: o documento entra com o campo", "Nothing: the document goes in with the field"), True, L("Isso. A coleção aceita formatos diferentes, a menos que você crie uma regra.", "Right. The collection accepts different shapes, unless you create a rule.")),
         (L("Criar o campo vazio em todos os outros", "Create the empty field in all the others"), False, L("Esse é o costume da tabela. Aqui os outros documentos ficam como estão.", "That's the table habit. Here the other documents stay as they are.")),
         (L("Abrir uma coleção só para ele", "Open a collection just for it"), False, L("Não precisa: produtos diferentes convivem na mesma coleção.", "No need: different products live in the same collection."))],
        L("A flexibilidade é esta: o formato mora em cada documento. O custo aparece depois, na hora de buscar.", "That's the flexibility: the shape lives in each document. The cost shows up later, when you search."),
        [L("Lembre do tapete ao lado do chá.", "Think of the rug next to the tea."), L("Os três produtos entraram sem preparo nenhum.", "All three products went in with no preparation at all.")])]))

QUEB = """{
  "nome": "mosaico",
  "preco": 120,
  "cores": ["azul", "telha",
  "medidas": { "largura": 1, "altura": 2 },
  "artesa": { "nome": "Nina", "cidade": "Ostra" }
}"""
MOS = """db.pecas.insertMany([
  { _id: 1, nome: 'mosaico', preco: 120, cores: ['azul', 'telha'], artesa: { nome: 'Nina', cidade: 'Ostra' } },
  { _id: 2, nome: 'tigela', preco: 28, cores: ['verde'], artesa: { nome: 'Ravi', cidade: 'Lago' } },
  { _id: 3, nome: 'azulejo', preco: 9, cores: ['azul'], artesa: { nome: 'Nina', cidade: 'Ostra' } },
  { _id: 4, nome: 'mesa', preco: 300, cores: ['areia', 'azul'], artesa: { nome: 'Bento', cidade: 'Serra' } }
])"""
M.append(missao("m01b", L("Ler sem tropeçar", "Reading without tripping"), "pangolin",
    L("Este papel veio de outra praça e o banco não aceitou. Falta alguma coisa, e quem sabe ler acha em um minuto.", "This sheet came from another plaza and the database turned it down. Something's missing, and anyone who can read it will spot it in a minute."),
    L("""**JSON** é um jeito de escrever documentos em texto. São poucas regras:
- `{ }` abre e fecha um documento, com pares de nome e valor separados por vírgula.
- `[ ]` abre e fecha uma lista.
- Texto vai entre aspas. Número, `true`, `false` e `null` vão sem.
Para apontar um valor que está dentro de outro documento, junte os nomes com ponto: `artesa.cidade`. Nesta bancada, como no mongosh, as aspas dos nomes simples podem ser omitidas. Com ponto no nome, elas são obrigatórias: `'artesa.cidade'`.""",
      """**JSON** is a way to write documents as text. The rules are few:
- `{ }` opens and closes a document, with name and value pairs separated by commas.
- `[ ]` opens and closes a list.
- Text goes in quotes. Numbers, `true`, `false` and `null` don't.
To point at a value inside another document, join the names with a dot: `artesa.cidade`. On this bench, as in mongosh, plain names can go without quotes. With a dot in the name, quotes are required: `'artesa.cidade'`."""),
    [termo(L("JSON", "JSON"), L("Formato de texto para documentos e listas. Quase toda linguagem lê e escreve.", "A text format for documents and lists. Almost every language reads and writes it.")),
     termo(L("BSON", "BSON"), L("A forma que o MongoDB usa por dentro: parecida com JSON, com mais tipos, como data e número inteiro.", "The form MongoDB uses inside: like JSON, with more types, such as dates and integers.")),
     termo(L("caminho com ponto", "dotted path"), L("O endereço de um valor lá dentro: `artesa.cidade`.", "The address of a value deep inside: `artesa.cidade`."))],
    [cacar(L("Em qual linha falta fechar alguma coisa?", "On which line is something left open?"), "peca.json", QUEB, ['"cores"'],
        L("A lista de `cores` abre com `[` e nunca fecha. O certo é `\"cores\": [\"azul\", \"telha\"],`. O banco só percebe na linha de baixo, e por isso a mensagem de erro costuma apontar um pouco depois do defeito.", "The `cores` list opens with `[` and never closes. It should be `\"cores\": [\"azul\", \"telha\"],`. The database only notices on the next line, which is why error messages often point a little after the fault."),
        [L("Conte os que abrem e os que fecham: `{`, `}`, `[` e `]`.", "Count what opens and what closes: `{`, `}`, `[` and `]`."), L("As chaves estão certas. Olhe os colchetes.", "The braces are fine. Look at the square brackets.")],
        porques={'"medidas"': L("Esta abre e fecha direito. O problema começou uma linha antes.", "This one opens and closes properly. The trouble began one line earlier.")}),
     classificar(L("Que tipo de valor é cada um?", "What type of value is each one?"), [("t", L("texto", "text")), ("n", L("número", "number")), ("l", L("lista", "list")), ("d", L("documento", "document"))],
        [(L("`120`", "`120`"), "n"), (L("`'120'`", "`'120'`"), "t"), (L("`['azul', 'telha']`", "`['azul', 'telha']`"), "l"), (L("`{ nome: 'Nina' }`", "`{ nome: 'Nina' }`"), "d"), (L("`'2027-03-10'`", "`'2027-03-10'`"), "t")],
        L("As aspas decidem: `'120'` é texto, e texto não entra em conta de soma. A data entre aspas também é texto, embora escrita de ano para dia ela ordene direito.", "The quotes decide: `'120'` is text, and text can't be added up. The quoted date is text too, although written year-first it still sorts correctly."),
        [L("Olhe o primeiro caractere de cada um.", "Look at the first character of each."), L("Aspas: texto. Colchete: lista. Chave: documento.", "Quotes: text. Square bracket: list. Brace: document.")]),
     emB(L("Ache as peças feitas em Ostra. A cidade está dentro de `artesa`.", "Find the pieces made in Oyster. The city is inside `artesa`."), "doc",
        "db.pecas.find({ '___': 'Ostra' })", [caso(L("só as peças de Ostra", "only the pieces from Oyster")), caso(L("com outras peças também", "with other pieces too"), antes=MOS + "\ndb.pecas.insertOne({ _id: 5, nome: 'vaso', preco: 50, artesa: { nome: 'Ostra', cidade: 'Lago' } })", porque=L("Apareceu alguém chamado Ostra. O caminho precisa apontar para a cidade.", "Someone called Oyster turned up. The path has to point at the city."))],
        "db.pecas.find({ 'artesa.cidade': 'Ostra' })",
        L("`find` recebe um documento que diz como são os que você quer. Com ponto, ele desce até o campo de dentro.", "`find` takes a document that describes the ones you want. With a dot, it goes down to the inner field."),
        [L("O nome do campo de fora vem primeiro, depois o ponto, depois o de dentro.", "The outer field's name comes first, then the dot, then the inner one."), L("Escreva `artesa.cidade` no lugar da lacuna e mantenha as aspas.", "Write `artesa.cidade` in the blank and keep the quotes.")],
        antes=MOS, mostra=[colecao("pecas", MOS)])],
    escolha(L("Nesta coleção, `find({ cores: 'azul' })` traz quais peças?", "In this collection, which pieces does `find({ cores: 'azul' })` return?"),
        [(L("As três que têm azul em algum lugar da lista", "The three with blue anywhere in the list"), True, L("Isso. Quando o campo é uma lista, basta um dos valores bater.", "Right. When the field is a list, one matching value is enough.")),
         (L("Só a que tem azul e mais nenhuma cor", "Only the one that is blue and nothing else"), False, L("Para exigir a lista exata, o filtro seria `{ cores: ['azul'] }`.", "To demand the exact list, the filter would be `{ cores: ['azul'] }`.")),
         (L("Nenhuma, porque texto não é igual a lista", "None, because text isn't equal to a list"), False, L("O banco olha dentro da lista por você.", "The database looks inside the list for you."))],
        L("Filtrar por um valor numa lista quer dizer “tem este valor”. É por isso que `mosaico`, `azulejo` e `mesa` aparecem.", "Filtering a list by a value means “has this value”. That's why `mosaico`, `azulejo` and `mesa` show up."),
        [L("A mesa tem duas cores. Ela tem azul?", "The table has two colours. Does it have blue?"), L("O filtro pergunta se o valor está na lista.", "The filter asks whether the value is in the list.")], contexto=colecao("pecas", MOS)),
    L("Chave é documento, colchete é lista, aspas é texto. Ponto desce até o campo de dentro.", "Braces mean a document, square brackets a list, quotes mean text. A dot goes down to the inner field."),
    [escolha(L("Num documento, `preco: '35'` e `preco: 35` são a mesma coisa?", "In a document, are `preco: '35'` and `preco: 35` the same thing?"),
        [(L("Não: um é texto e o outro é número", "No: one is text and the other is a number"), True, L("Isso, e uma busca por preço maior que 30 só acha o número.", "Right, and a search for prices above 30 only finds the number.")),
         (L("Sim: o banco converte sozinho", "Yes: the database converts on its own"), False, L("Ele guarda cada um como veio.", "It stores each one as it came.")),
         (L("Sim, se os dois estiverem na mesma coleção", "Yes, if both are in the same collection"), False, L("A coleção não muda o tipo de ninguém.", "The collection doesn't change anyone's type."))],
        L("O tipo é do valor. Misturar os dois na mesma coleção é um defeito comum, e o mundo 2 conserta um.", "The type belongs to the value. Mixing both in one collection is a common fault, and world 2 repairs one."),
        [L("Repare nas aspas.", "Notice the quotes."), L("Aspas fazem texto.", "Quotes make text.")])]))

MIST = """db.produtos.insertMany([
  { _id: 1, nome: 'tapete', preco: 90 }, { _id: 2, nome: 'vaso', preco: 35 }, { _id: 3, nome: 'chá', valor: 12 },
  { _id: 4, nome: 'mesa', preco: 300 }, { _id: 5, nome: 'sino', valor: 48 }, { _id: 6, nome: 'tigela', preco: 28 }
])"""
M.append(missao("m01c", L("O preço da liberdade", "The price of freedom"), "rejunte",
    L("Bonito, cada um com seu formato. Ontem pedi a lista de tudo que custa até 50 moedas e faltaram dois produtos. No meu livro isso não acontece.", "Very pretty, everyone with a shape of their own. Yesterday I asked for everything up to 50 coins and two products were missing. That doesn't happen in my book."),
    L("""O formato flexível tem um custo: quem lê precisa saber que formatos existem. Se metade dos produtos usa `preco` e a outra metade usa `valor`, uma busca por `preco` não vê a outra metade, e o banco não avisa.
Na tabela, o formato é combinado **antes** de gravar. No documento sem regra, a conta chega na **leitura**.
Por isso bancos diferentes existem. Dados que se cruzam de muitos jeitos, com regras firmes entre eles, ficam bem num banco relacional. Registros lidos inteiros e com campos que variam ficam bem em documentos. Muitos bancos relacionais também guardam JSON numa coluna, o que às vezes basta.""",
      """A flexible shape has a cost: whoever reads needs to know which shapes exist. If half the products use `preco` and the other half use `valor`, a search on `preco` can't see the other half, and the database doesn't warn you.
In a table, the shape is agreed **before** writing. In a document with no rule, the bill arrives on **reading**.
That's why different databases exist. Data that gets combined in many ways, with firm rules between the parts, sits well in a relational database. Records read whole, with fields that vary, sit well in documents. Many relational databases also store JSON in a column, and sometimes that's enough."""),
    [termo(L("esquema", "schema"), L("O combinado sobre quais campos existem e de que tipo são.", "The agreement on which fields exist and what types they have.")),
     termo(L("esquema na escrita", "schema on write"), L("O banco confere o formato ao gravar e recusa o que não serve.", "The database checks the shape on writing and refuses what doesn't fit.")),
     termo(L("esquema na leitura", "schema on read"), L("O banco aceita tudo, e o programa que lê lida com as diferenças.", "The database accepts anything, and the program that reads deals with the differences."))],
    [emB(L("Ache os produtos que **não** têm o campo `preco`.", "Find the products that do **not** have a `preco` field."), "doc", "db.produtos.find({ preco: { $exists: ___ } })",
        [caso(L("os dois que sumiram da lista", "the two that went missing from the list")), caso(L("com outros produtos", "with other products"), antes="db.produtos.insertMany([{ _id: 1, nome: 'sino', valor: 48 }, { _id: 2, nome: 'vaso', preco: 0 }])")],
        "db.produtos.find({ preco: { $exists: false } })",
        L("O chá e o sino foram gravados com `valor`. Nenhum erro apareceu na hora, e a busca por `preco` passou por eles sem dizer nada.", "The tea and the bell were stored with `valor`. No error showed up at the time, and the search on `preco` walked past them without a word."),
        [L("`$exists` pergunta se o campo está no documento. Você quer os que respondem que não.", "`$exists` asks whether the field is in the document. You want the ones that answer no."), L("Troque a lacuna por `false`, sem aspas.", "Replace the blank with `false`, without quotes.")], antes=MIST, mostra=[colecao("produtos", MIST)]),
     classificar(L("Onde você guardaria cada caso, em primeira opção?", "Where would you store each case, as a first choice?"), [("r", L("banco relacional", "relational database")), ("d", L("documentos", "documents"))],
        [(L("Contas a receber: todo lançamento tem conta, data e valor, e os totais precisam bater", "Receivables: every entry has an account, a date and an amount, and totals must match"), "r"),
         (L("Ficha de produto: cada tipo tem campos próprios, e a página mostra a ficha inteira", "Product sheet: each type has its own fields, and the page shows the whole sheet"), "d"),
         (L("Reservas: pessoa, sala e horário, com perguntas novas toda semana cruzando os três", "Bookings: person, room and time, with new questions every week combining all three"), "r"),
         (L("Respostas de formulários que mudam a cada evento e são lidas uma por uma", "Answers to forms that change with every event and are read one at a time"), "d")],
        L("Nos dois casos relacionais, o formato é igual para todos e as perguntas cruzam os dados. Nos de documento, o registro é lido inteiro e os campos mudam de um para outro. Dava para fazer os quatro de qualquer jeito; muda o esforço.", "In the two relational cases, the shape is the same for everyone and the questions cut across the data. In the document ones, the record is read whole and the fields change from one to the next. All four could be done either way; what changes is the effort."),
        [L("Duas perguntas ajudam: os campos variam? O registro é lido inteiro ou cruzado com outros?", "Two questions help: do the fields vary? Is the record read whole or combined with others?"), L("Campos fixos e muitos cruzamentos: relacional. Campos que variam e leitura inteira: documento.", "Fixed fields and many combinations: relational. Varying fields and whole reads: document.")]),
     escolha(L("O Mestre Rejunte quer evitar que `valor` apareça de novo. O que resolve?", "Mestre Rejunte wants to stop `valor` from turning up again. What fixes it?"),
        [(L("Criar na coleção uma regra que exige `preco` numérico", "Create a rule on the collection requiring a numeric `preco`"), True, L("Isso. Banco de documentos também confere formato, quando você pede.", "Right. Document databases check shapes too, when you ask them to.")),
         (L("Pedir a todo mundo para escrever com mais atenção", "Ask everyone to write more carefully"), False, L("Ajuda por uns dias. Programas novos não leem recados.", "It helps for a few days. New programs don't read notices.")),
         (L("Trocar o banco, porque documento não aceita regra", "Change databases, since documents can't have rules"), False, L("Aceita, sim: chama-se validação de esquema.", "They can: it's called schema validation."))],
        L("Flexível não quer dizer sem regra. Você escolhe o que é obrigatório e deixa o resto livre. A validação entra no mundo 2.", "Flexible doesn't mean without rules. You choose what's required and leave the rest free. Validation comes in world 2."),
        [L("Quem está presente em toda gravação?", "Who is present at every single write?"), L("O banco. É nele que a regra precisa morar.", "The database. That's where the rule has to live.")])],
    escolha(L("Um colega diz: “com documentos, não preciso mais pensar em formato”. Qual resposta é a mais justa?", "A colleague says: “with documents, I no longer have to think about shape”. Which answer is fairest?"),
        [(L("O formato continua existindo; só muda quem confere e quando", "The shape still exists; what changes is who checks it and when"), True, L("Isso. Se o banco não confere na gravação, cada programa confere na leitura.", "Right. If the database doesn't check on writing, every program checks on reading.")),
         (L("Está certo, porque o banco adapta os campos sozinho", "That's right, because the database adapts the fields by itself"), False, L("Ele não junta `preco` com `valor`. Você viu os dois sumirem da lista.", "It won't merge `preco` with `valor`. You saw the two go missing.")),
         (L("Está errado, porque documento exige o mesmo formato em todos", "That's wrong, because documents require the same shape for all"), False, L("Não exige. O tapete e o chá moram juntos sem problema.", "They don't. The rug and the tea live together just fine."))],
        L("Sempre há um formato esperado por quem lê. A escolha é onde ele fica escrito: no banco, no programa ou só na cabeça de alguém.", "Whoever reads always expects some shape. The choice is where it's written: in the database, in the program or only in somebody's head."),
        [L("O que aconteceu com quem buscou por `preco`?", "What happened to the person searching on `preco`?"), L("Alguém sempre paga a conferência, na escrita ou na leitura.", "Someone always pays for the check, on writing or on reading.")]),
    L("Formato livre facilita gravar e cobra na leitura. Decida o que é obrigatório e deixe o resto variar.", "A free shape makes writing easy and charges you on reading. Decide what's required and let the rest vary."),
    [escolha(L("Uma busca por `preco` até 50 não trouxe um produto que custa 12. Não houve erro. Qual é a causa mais provável?", "A search for `preco` up to 50 missed a product that costs 12. There was no error. What's the likeliest cause?"),
        [(L("O produto foi gravado com outro nome de campo", "The product was stored under another field name"), True, L("Ou com o preço em texto. Nos dois casos o banco fica calado.", "Or with the price as text. In both cases the database keeps quiet.")),
         (L("O banco perdeu o documento", "The database lost the document"), False, L("Ele está lá. Um `find()` sem filtro mostra.", "It's there. A `find()` with no filter shows it.")),
         (L("A coleção tem produtos demais", "The collection has too many products"), False, L("Muita coisa deixa a busca lenta, não incompleta.", "Having a lot makes a search slow, not incomplete."))],
        L("Busca sem erro e com resultado faltando costuma ser campo com outro nome ou de outro tipo. `$exists` e `$type` ajudam a achar.", "A search with no error and missing results usually means a field with another name or type. `$exists` and `$type` help you find it."),
        [L("Pense no chá e no sino.", "Think of the tea and the bell."), L("Eles tinham `valor`.", "They had `valor`.")])], desafio=True))

# ============================== 02 · TRAY ==============================
BAND = """db.pecas.insertMany([
  { _id: 1, nome: 'vaso', tipo: 'barro', preco: 35, estoque: 4, cores: ['telha'] },
  { _id: 2, nome: 'azulejo', tipo: 'cerâmica', preco: 9, estoque: 120, cores: ['azul', 'areia'] },
  { _id: 3, nome: 'tigela', tipo: 'barro', preco: 28, estoque: 0, cores: ['verde'] },
  { _id: 4, nome: 'mesa', tipo: 'pedra', preco: 300, estoque: 1, cores: ['areia'] },
  { _id: 5, nome: 'jarra', tipo: 'barro', preco: 60, estoque: 2, cores: ['azul'] },
  { _id: 6, nome: 'prato', tipo: 'cerâmica', preco: 22, estoque: 35, cores: ['azul', 'verde'] }
])"""
BAND2 = BAND + """
db.pecas.insertMany([{ _id: 7, nome: 'copo', tipo: 'barro', preco: 40, estoque: 9, cores: ['azul'] }, { _id: 8, nome: 'pires', tipo: 'barro', preco: 12, estoque: 1, cores: [] }])"""
M.append(missao("m02a", L("Perguntar com um documento", "Asking with a document"), "suri",
    L("Tem freguesa esperando. Quero as peças de barro até 50 moedas, da mais barata para a mais cara, e só o nome e o preço na tela. Rápido!", "There's a customer waiting. I want the clay pieces up to 50 coins, cheapest first, with just the name and the price on screen. Quickly!"),
    L("""A pergunta também é um documento. `find({ tipo: 'barro' })` traz os que têm esse valor. Duas condições no mesmo documento valem juntas.
Para comparar, o valor vira um documento com operador:
- `{ preco: { $lte: 50 } }` é preço até 50. `$lt`, `$gt` e `$gte` seguem a mesma ideia.
- `{ tipo: { $in: ['barro', 'pedra'] } }` é um dos dois.
O segundo argumento escolhe os campos que voltam: `{ nome: 1, preco: 1, _id: 0 }`. Depois vêm `.sort({ preco: 1 })`, com 1 para crescente e -1 para decrescente, e `.limit(3)`.""",
      """The question is a document too. `find({ tipo: 'barro' })` brings the ones with that value. Two conditions in the same document must both hold.
To compare, the value becomes a document with an operator:
- `{ preco: { $lte: 50 } }` means a price up to 50. `$lt`, `$gt` and `$gte` follow the same idea.
- `{ tipo: { $in: ['barro', 'pedra'] } }` means either of the two.
The second argument picks the fields that come back: `{ nome: 1, preco: 1, _id: 0 }`. Then come `.sort({ preco: 1 })`, with 1 for ascending and -1 for descending, and `.limit(3)`."""),
    [termo(L("filtro", "filter"), L("O documento que descreve quais registros interessam.", "The document that describes which records you want.")),
     termo(L("operador", "operator"), L("Nome que começa com `$` e diz como comparar ou mudar: `$lte`, `$in`, `$set`.", "A name starting with `$` that says how to compare or change: `$lte`, `$in`, `$set`.")),
     termo(L("projeção", "projection"), L("A escolha dos campos que voltam na resposta.", "The choice of fields that come back in the answer."))],
    [numero(L("Quantas peças esta busca devolve?", "How many pieces does this search return?"), 2, L("São de barro: vaso, tigela e jarra. Até 50 moedas: vaso (35) e tigela (28). A jarra custa 60 e fica de fora.", "The clay ones are the vase, the bowl and the jug. Up to 50 coins: vase (35) and bowl (28). The jug costs 60 and stays out."),
        [L("As duas condições valem juntas.", "Both conditions must hold."), L("Separe as de barro e depois corte as que passam de 50.", "Take the clay ones, then drop those above 50.")], tolerancia=0,
        contexto=[colecao("pecas", BAND), codigo("mongosh", "db.pecas.find({ tipo: 'barro', preco: { $lte: 50 } })")]),
     emB(L("Escreva a busca da Dona Suri: barro, até 50 moedas, da mais barata para a mais cara, só com `nome` e `preco`.", "Write Dona Suri's search: clay, up to 50 coins, cheapest first, with only `nome` and `preco`."), "doc",
        "db.pecas.find(\n  { tipo: 'barro' },\n  { nome: 1, preco: 1, _id: 0 }\n)",
        [caso(L("as peças certas, na ordem certa", "the right pieces in the right order")), caso(L("também quando chegam peças novas", "also when new pieces arrive"), antes=BAND2)],
        "db.pecas.find(\n  { tipo: 'barro', preco: { $lte: 50 } },\n  { nome: 1, preco: 1, _id: 0 }\n).sort({ preco: 1 })",
        L("O filtro cuida de quem entra, a projeção cuida do que aparece e o `sort` cuida da ordem. Sem `sort`, a ordem é a que o banco achar mais cômoda, e ela pode mudar.", "The filter decides who gets in, the projection decides what shows, and `sort` decides the order. Without `sort`, the order is whatever suits the database, and it can change."),
        [L("Falta uma condição no primeiro documento e falta a ordem no fim.", "One condition is missing from the first document, and the order is missing at the end."), L("Acrescente `preco: { $lte: 50 }` ao filtro e `.sort({ preco: 1 })` depois do parêntese.", "Add `preco: { $lte: 50 }` to the filter and `.sort({ preco: 1 })` after the bracket.")], antes=BAND),
     emB(L("Agora, as peças que têm azul **e** estoque, da mais cara para a mais barata. Traga só as duas primeiras, com todos os campos.", "Now the pieces that have blue **and** stock, dearest first. Bring only the first two, with every field."), "doc",
        "db.pecas.find({ cores: 'azul' })",
        [caso(L("as duas peças certas", "the right two pieces")), caso(L("com outras peças", "with other pieces"), antes="""db.pecas.insertMany([{ _id: 1, nome: 'vaso', preco: 10, estoque: 1, cores: ['azul'] }, { _id: 2, nome: 'sino', preco: 80, estoque: 0, cores: ['azul'] }, { _id: 3, nome: 'copo', preco: 20, estoque: 3, cores: ['azul'] }, { _id: 4, nome: 'prato', preco: 15, estoque: 3, cores: ['azul'] }])""", porque=L("Aqui há uma peça azul sem estoque, e ela é a mais cara. Ela precisa ficar de fora.", "Here there's a blue piece with no stock, and it's the dearest. It has to stay out."))],
        "db.pecas.find({ cores: 'azul', estoque: { $gt: 0 } }).sort({ preco: -1 }).limit(2)",
        L("`cores: 'azul'` vale quando a lista contém azul. `$gt: 0` exige estoque. A ordem decrescente vem antes do corte, e por isso o `limit` pega as mais caras.", "`cores: 'azul'` holds when the list contains blue. `$gt: 0` requires stock. The descending order comes before the cut, so `limit` takes the dearest."),
        [L("São três coisas a mais: uma condição, uma ordem e um limite.", "Three things to add: a condition, an order and a limit."), L("`estoque: { $gt: 0 }`, depois `.sort({ preco: -1 })` e `.limit(2)`.", "`estoque: { $gt: 0 }`, then `.sort({ preco: -1 })` and `.limit(2)`.")], antes=BAND)],
    emB(L("A Dona Suri quer as peças de cerâmica **ou** de pedra com menos de 50 unidades, em ordem de nome. Só `nome` e `estoque`, sem `_id`.", "Dona Suri wants the ceramic **or** stone pieces with fewer than 50 units, in name order. Just `nome` and `estoque`, without `_id`."), "doc", "db.pecas.find(\n  {  },\n  { nome: 1, estoque: 1, _id: 0 }\n)",
        [caso(L("as peças certas em ordem de nome", "the right pieces in name order")), caso(L("com outras peças", "with other pieces"), antes="""db.pecas.insertMany([{ _id: 1, nome: 'sino', tipo: 'metal', estoque: 1 }, { _id: 2, nome: 'vaso', tipo: 'pedra', estoque: 50 }, { _id: 3, nome: 'prato', tipo: 'pedra', estoque: 49 }, { _id: 4, nome: 'copo', tipo: 'cerâmica', estoque: 0 }])""", porque=L("Um vaso tem exatamente 50 unidades. Menos de 50 não inclui o 50.", "One vase has exactly 50 units. Fewer than 50 doesn't include 50."))],
        "db.pecas.find(\n  { tipo: { $in: ['cerâmica', 'pedra'] }, estoque: { $lt: 50 } },\n  { nome: 1, estoque: 1, _id: 0 }\n).sort({ nome: 1 })",
        L("`$in` aceita qualquer um da lista. Duas chaves `tipo` no mesmo documento não funcionariam: a segunda apagaria a primeira.", "`$in` accepts anything on the list. Two `tipo` keys in one document wouldn't work: the second would erase the first."),
        [L("Para aceitar dois tipos, use um operador com uma lista.", "To accept two types, use an operator with a list."), L("`tipo: { $in: ['cerâmica', 'pedra'] }` e `estoque: { $lt: 50 }`.", "`tipo: { $in: ['cerâmica', 'pedra'] }` and `estoque: { $lt: 50 }`.")], antes=BAND, mostra=[colecao("pecas", BAND)]),
    L("Filtro diz quem entra, projeção diz o que aparece, `sort` diz a ordem. Sem `sort`, não conte com ordem nenhuma.", "The filter says who gets in, the projection says what shows, `sort` says the order. Without `sort`, don't count on any order."),
    [escolha(L("O que `find({ tipo: 'barro', preco: { $lte: 50 } })` exige de cada documento?", "What does `find({ tipo: 'barro', preco: { $lte: 50 } })` require of each document?"),
        [(L("As duas condições ao mesmo tempo", "Both conditions at once"), True, L("Isso. Para aceitar uma ou outra, existe o `$or`.", "Right. To accept either one, there's `$or`.")), (L("Pelo menos uma das duas", "At least one of the two"), False, L("Isso seria `$or`, com uma lista de filtros.", "That would be `$or`, with a list of filters.")), (L("A primeira; a segunda só ordena", "The first; the second only sorts"), False, L("Quem ordena é o `sort`.", "`sort` is what sorts."))],
        L("Condições lado a lado no filtro somam exigências.", "Conditions side by side in the filter add up requirements."), [L("A jarra de barro custa 60. Ela apareceu?", "The clay jug costs 60. Did it show up?"), L("Não. Ser de barro não bastou.", "No. Being clay wasn't enough.")])]))

M.append(missao("m02b", L("Mexer sem quebrar", "Changing without breaking"), "suri",
    L("Vendi dois vasos e subi o preço da mesa. Meu sobrinho foi anotar e sumiu com a ficha inteira da mesa. Só sobrou o preço!", "I sold two vases and raised the price of the table. My nephew went to write it down and wiped out the table's whole record. Only the price was left!"),
    L("""Mudar um documento pede dois argumentos: **quem** e **o quê**.
- `updateOne({ _id: 4 }, { $set: { preco: 320 } })` troca só o preço da mesa.
- `$inc: { estoque: -2 }` soma ou tira de um número, sem você precisar ler antes.
- `$push` põe um item no fim de uma lista, e `$pull` tira dela os itens que combinam.
- `$unset` remove um campo.
`replaceOne` troca o documento inteiro pelo que você mandar. O que não estiver lá some. Foi o que aconteceu com a mesa.
Antes de um `updateMany` ou `deleteMany`, rode o mesmo filtro com `find` e veja quem vai ser atingido. Filtro vazio atinge todo mundo.""",
      """Changing a document takes two arguments: **who** and **what**.
- `updateOne({ _id: 4 }, { $set: { preco: 320 } })` changes only the table's price.
- `$inc: { estoque: -2 }` adds to or takes from a number, without you having to read it first.
- `$push` adds an item to the end of a list, and `$pull` takes out of it the items that match.
- `$unset` removes a field.
`replaceOne` swaps the whole document for the one you send. Whatever isn't in it is gone. That's what happened to the table.
Before an `updateMany` or `deleteMany`, run the same filter with `find` and see who will be hit. An empty filter hits everyone."""),
    [termo("`$set`", L("Troca ou cria os campos citados e deixa os outros em paz.", "Changes or creates the fields you name and leaves the others alone.")), termo("`$inc`", L("Soma um número ao campo, positivo ou negativo, num passo só dentro do banco.", "Adds a number to the field, positive or negative, in a single step inside the database.")),
     termo(L("upsert", "upsert"), L("Muda se existir, cria se não existir. Liga-se com `{ upsert: true }`.", "Updates it if it exists, creates it if it doesn't. Turned on with `{ upsert: true }`."))],
    [escolha(L("Qual comando apagou os outros campos da mesa?", "Which command wiped the table's other fields?"),
        [(L("`replaceOne({ _id: 4 }, { preco: 320 })`", "`replaceOne({ _id: 4 }, { preco: 320 })`"), True, L("Isso. O documento novo só tinha o preço, e foi isso que ficou.", "Right. The new document only had the price, and that's what remained.")),
         (L("`updateOne({ _id: 4 }, { $set: { preco: 320 } })`", "`updateOne({ _id: 4 }, { $set: { preco: 320 } })`"), False, L("Este não apaga nada: `$set` mexe só no que foi citado.", "This one wipes nothing: `$set` only touches what you name.")),
         (L("`updateOne({ _id: 4 }, { $inc: { preco: 20 } })`", "`updateOne({ _id: 4 }, { $inc: { preco: 20 } })`"), False, L("`$inc` soma ao número e não toca no resto.", "`$inc` adds to the number and leaves the rest alone."))],
        L("`replaceOne` serve quando você tem o documento completo na mão. Para mudar um pedaço, use `updateOne` com um operador.", "`replaceOne` is for when you have the complete document in hand. To change one part, use `updateOne` with an operator."),
        [L("Procure o comando que recebe um documento sem nenhum `$`.", "Look for the command that takes a document with no `$` in it."), L("O nome dele já diz: trocar.", "Its name says it: replace.")], contexto=rodado("doc", "db.pecas.replaceOne({ _id: 4 }, { preco: 320 })\ndb.pecas.findOne({ _id: 4 })", BAND, medidor=False, so=True, titulo=L("a ficha da mesa agora", "the table's record now"))),
     emB(L("Anote o dia: 2 vasos (`_id: 1`) vendidos, e a mesa (`_id: 4`) agora custa 320.", "Write up the day: 2 vases (`_id: 1`) sold, and the table (`_id: 4`) now costs 320."), "doc", "db.pecas.updateOne({ _id: 1 }, { $inc: { estoque: ___ } })\ndb.pecas.updateOne({ _id: 4 }, { ___: { preco: 320 } })",
        [caso(L("o estoque do vaso caiu 2", "the vase's stock went down by 2"), sonda="db.pecas.findOne({ _id: 1 })"), caso(L("a mesa mudou de preço e manteve o resto", "the table changed price and kept the rest"), sonda="db.pecas.findOne({ _id: 4 })"), caso(L("com outro estoque de partida", "starting from another stock level"), antes="db.pecas.insertMany([{ _id: 1, nome: 'vaso', estoque: 11 }, { _id: 4, nome: 'mesa', preco: 300 }])", sonda="db.pecas.find()", porque=L("O vaso podia ter qualquer estoque. Peça a diferença, não o valor final.", "The vase could have had any stock level. Ask for the difference, not the final value."))],
        "db.pecas.updateOne({ _id: 1 }, { $inc: { estoque: -2 } })\ndb.pecas.updateOne({ _id: 4 }, { $set: { preco: 320 } })",
        L("Com `$inc`, duas vendas ao mesmo tempo somam direito, porque a conta é feita dentro do banco. Ler o estoque, calcular fora e gravar abriria espaço para uma venda apagar a outra.", "With `$inc`, two simultaneous sales add up correctly, because the sum happens inside the database. Reading the stock, calculating elsewhere and writing back would let one sale erase the other."),
        [L("Tirar 2 é somar um número negativo.", "Taking away 2 is adding a negative number."), L("`-2` na primeira lacuna e `$set` na segunda.", "`-2` in the first blank and `$set` in the second.")], antes=BAND),
     emB(L("Todo `barro` ganha 10% de desconto hoje: guarde a marca `promo: true` nesses, sem mexer nos outros. Depois, remova do catálogo as peças com estoque 0.", "All `barro` gets 10% off today: store the flag `promo: true` on those without touching the others. Then remove from the catalogue the pieces with stock 0."), "doc", "db.pecas.updateOne({ tipo: 'barro' }, { $set: { promo: true } })\ndb.pecas.deleteMany({  })",
        [caso(L("todas as de barro estão marcadas", "every clay piece is flagged"), sonda="db.pecas.find({ promo: true })", solta=True), caso(L("só saiu quem tinha estoque 0", "only those with stock 0 were removed"), sonda="db.pecas.find({}, { nome: 1, estoque: 1 })", solta=True, porque=L("Confira o filtro do `deleteMany`. Vazio, ele leva a coleção inteira.", "Check the `deleteMany` filter. Left empty, it takes the whole collection.")), caso(L("com outras peças", "with other pieces"), antes=BAND2, sonda="db.pecas.find()", solta=True)],
        "db.pecas.updateMany({ tipo: 'barro' }, { $set: { promo: true } })\ndb.pecas.deleteMany({ estoque: 0 })",
        L("`updateOne` para no primeiro que bate. Para todos, `updateMany`. No `deleteMany`, o filtro é a única coisa entre você e uma coleção vazia.", "`updateOne` stops at the first match. For all of them, `updateMany`. In `deleteMany`, the filter is the only thing between you and an empty collection."),
        [L("Uma das linhas mexe em um documento só; a outra mexe em todos.", "One line touches a single document; the other touches them all."), L("Troque para `updateMany` e escreva `{ estoque: 0 }` no `deleteMany`.", "Switch to `updateMany` and write `{ estoque: 0 }` in `deleteMany`.")], antes=BAND)],
    emB(L("O contador de visitas: some 1 em `total` no documento `{ _id: 'hoje' }` da coleção `visitas`. Na primeira visita do dia ele ainda não existe. Um comando só.", "The visit counter: add 1 to `total` in the document `{ _id: 'hoje' }` of the `visitas` collection. On the first visit of the day it doesn't exist yet. One command only."), "doc",
        "db.visitas.updateOne({ _id: 'hoje' }, { $inc: { total: 1 } })", [caso(L("na primeira visita, o contador nasce com 1", "on the first visit, the counter starts at 1"), sonda="db.visitas.find()"), caso(L("com 41 visitas, passa para 42", "with 41 visits, it goes to 42"), antes="db.visitas.insertOne({ _id: 'hoje', total: 41 })", sonda="db.visitas.find()")],
        "db.visitas.updateOne({ _id: 'hoje' }, { $inc: { total: 1 } }, { upsert: true })",
        L("Com `upsert: true`, o banco cria o documento quando o filtro não acha ninguém, e o `$inc` parte do zero.", "With `upsert: true`, the database creates the document when the filter finds nobody, and `$inc` starts from zero."),
        [L("Rode como está e leia `matchedCount`.", "Run it as it is and read `matchedCount`."), L("O terceiro argumento é `{ upsert: true }`.", "The third argument is `{ upsert: true }`.")]),
    L("`$set` muda um pedaço, `replaceOne` troca tudo. Antes de mudar ou apagar muitos, rode o filtro com `find`.", "`$set` changes one part, `replaceOne` swaps everything. Before changing or deleting many, run the filter with `find`."),
    [escolha(L("Duas vendas do mesmo vaso chegam juntas. Por que `$inc: { estoque: -1 }` é mais seguro do que ler o estoque e gravar o número novo?", "Two sales of the same vase arrive together. Why is `$inc: { estoque: -1 }` safer than reading the stock and writing the new number?"),
        [(L("A conta acontece dentro do banco, uma de cada vez", "The sum happens inside the database, one at a time"), True, L("Isso. Nenhuma das duas trabalha com um número velho.", "Right. Neither of them works from an old number.")), (L("O `$inc` impede que o estoque fique negativo", "`$inc` keeps the stock from going negative"), False, L("Não impede. Para isso, ponha `estoque: { $gte: 1 }` no filtro.", "It doesn't. For that, put `estoque: { $gte: 1 }` in the filter.")), (L("O `$inc` grava mais depressa em disco", "`$inc` writes to disk faster"), False, L("A vantagem é não usar valor desatualizado.", "The advantage is not using an outdated value."))],
        L("Ler, calcular fora e gravar tem um intervalo em que outra pessoa pode mudar o número.", "Reading, calculating elsewhere and writing leaves a gap in which someone else can change the number."), [L("As duas leram estoque 5. O que cada uma grava?", "Both read a stock of 5. What does each one write?"), L("As duas gravam 4, e uma venda some.", "Both write 4, and one sale vanishes.")])]))

SUJO = """db.catalogo.insertMany([
  { _id: 1, nome: 'vaso', preco: 35 }, { _id: 2, nome: 'azulejo', preco: '9' }, { _id: 3, nome: 'tigela', preco: 28 }, { _id: 4, nome: 'mesa', preco: '300' },
  { _id: 5, nome: 'jarra', preco: 60 }, { _id: 6, nome: 'prato', preco: '22' }, { _id: 7, nome: 'sino', preco: '«a combinar|on request»' }
])"""
LIMPO = """db.catalogo.insertMany([
  { _id: 1, nome: 'vaso', preco: 35 }, { _id: 2, nome: 'azulejo', preco: 9 }, { _id: 4, nome: 'mesa', preco: 300 }, { _id: 7, nome: 'sino', precoTexto: '«a combinar|on request»' }
])"""
M.append(missao("m02c", L("Número ou texto?", "Number or text?"), "pangolin",
    L("A Dona Suri pediu o que custa até 50 e o azulejo de 9 moedas não veio. Metade do catálogo foi digitada entre aspas. Vamos consertar sem perder nenhum dado bom, e fechar a porta para não acontecer de novo.", "Dona Suri asked for everything up to 50 and the 9-coin tile didn't come. Half the catalogue was typed in quotes. Let's fix it without losing any good data, and then close the door so it doesn't happen again."),
    L("""Consertar dado tem uma ordem que evita susto:
1. **Medir**: quantos estão errados, e de que jeito? `$type` acha pelo tipo: `{ preco: { $type: 'string' } }`. Depois de contar, guarde uma cópia.
2. **Separar** o que dá para converter do que não dá. `'300'` vira 300. `'«a combinar|on request»'` não é número nenhum.
3. **Converter** dentro do banco. Com colchetes no segundo argumento, o update enxerga os valores do próprio documento: `[{ $set: { preco: { $toDouble: '$preco' } } }]`.
4. **Fechar a porta** com uma regra de validação na coleção.
A regra vale para as gravações novas. Quem já estava lá dentro não é expulso, e por isso a limpeza vem antes.""",
      """Fixing data has an order that avoids nasty surprises:
1. **Measure**: how many are wrong, and in what way? `$type` searches by type: `{ preco: { $type: 'string' } }`. Once counted, keep a copy.
2. **Separate** what can be converted from what can't. `'300'` becomes 300. `'«a combinar|on request»'` is no number at all.
3. **Convert** inside the database. With square brackets in the second argument, the update can see the document's own values: `[{ $set: { preco: { $toDouble: '$preco' } } }]`.
4. **Close the door** with a validation rule on the collection.
The rule applies to new writes. Whoever was already inside isn't thrown out, and that's why the cleaning comes first."""),
    [termo("`$type`", L("Filtro por tipo do valor: `'string'`, `'number'`, `'date'`, `'array'`.", "Filters by the value's type: `'string'`, `'number'`, `'date'`, `'array'`.")), termo("`$jsonSchema`", L("A descrição do formato aceito: campos obrigatórios, tipos e limites.", "The description of the accepted shape: required fields, types and limits.")),
     termo("`validationAction`", L("O que fazer com quem não passa: `'error'` recusa, `'warn'` aceita e anota no registro do servidor.", "What to do with whatever fails: `'error'` refuses it, `'warn'` accepts it and logs it on the server."))],
    [emB(L("Meça o estrago: traga os documentos em que `preco` é texto.", "Measure the damage: bring the documents where `preco` is text."), "doc", "db.catalogo.find({ preco: { $type: '___' } })", [caso(L("só os que têm texto no preço", "only those with text in the price")), caso(L("em outro catálogo", "in another catalogue"), antes="db.catalogo.insertMany([{ _id: 1, preco: '12' }, { _id: 2, preco: null }, { _id: 3, preco: 7 }, { _id: 4 }])")],
        "db.catalogo.find({ preco: { $type: 'string' } })",
        L("São quatro: três números vestidos de texto e um “a combinar”. Se o conserto fosse feito às cegas, esse último quebraria a conversão ou viraria um preço inventado.", "There are four: three numbers dressed as text, and one “price on request”. Done blindly, the fix would either break on that last one or turn it into a made-up price."),
        [L("O nome do tipo é o que as linguagens usam para texto.", "The type's name is what programming languages use for text."), L("`string`, entre as aspas que já estão lá.", "`string`, inside the quotes already there.")], antes=SUJO, mostra=[colecao("catalogo", SUJO)]),
     ordenar(L("Ponha o conserto numa ordem que não perde dado bom. Nesta equipe, só se copia depois de contar, para saber quanto espaço a cópia pede.", "Put the repair in an order that loses no good data. This team only copies after counting, to know how much space the copy needs."),
        [L("Contar quantos preços são texto e ver quais são", "Count how many prices are text and see which ones"), L("Guardar uma cópia da coleção", "Keep a copy of the collection"), L("Mover “a combinar” para um campo próprio", "Move “price on request” to a field of its own"), L("Converter os textos que são números", "Convert the texts that are numbers"), L("Conferir que não sobrou texto em `preco`", "Check that no text is left in `preco`"), L("Ligar a regra de validação", "Turn on the validation rule")],
        L("Medir, copiar, separar, converter, conferir e só então fechar a porta. Ligar a regra primeiro não conserta nada do que já está dentro e ainda atrapalha as correções.", "Measure, copy, separate, convert, check, and only then close the door. Turning the rule on first repairs nothing already inside and even gets in the way of the fixes."),
        [L("Antes de mexer, saiba o tamanho do problema e tenha como voltar.", "Before touching anything, know the size of the problem and have a way back."), L("A cópia vem logo depois da medição, e a regra é o último passo.", "The copy comes right after measuring, and the rule is the last step.")]),
     emB(L("Converta. Primeiro, o que não é número vai para `precoTexto`. Depois, os textos que são só algarismos viram número.", "Convert. First, whatever isn't a number goes to `precoTexto`. Then the texts made only of digits become numbers."), "doc",
        """db.catalogo.updateMany(
  { preco: { $type: 'string', $not: /^[0-9]+$/ } },
  { $rename: { preco: 'precoTexto' } }
)
db.catalogo.updateMany(
  { preco: { $type: 'string' } },
  [{ $set: { preco: { ___: '$preco' } } }]
)""",
        [caso(L("não sobrou texto em `preco`", "no text is left in `preco`"), sonda="db.catalogo.countDocuments({ preco: { $type: 'string' } })"), caso(L("a busca até 50 acha o azulejo", "the search up to 50 finds the tile"), sonda="db.catalogo.find({ preco: { $lte: 50 } }, { nome: 1, preco: 1 }).sort({ preco: 1 })"), caso(L("o “a combinar” foi guardado, não apagado", "the “price on request” was kept, not deleted"), sonda="db.catalogo.find({ precoTexto: { $exists: true } })")],
        """db.catalogo.updateMany(
  { preco: { $type: 'string', $not: /^[0-9]+$/ } },
  { $rename: { preco: 'precoTexto' } }
)
db.catalogo.updateMany(
  { preco: { $type: 'string' } },
  [{ $set: { preco: { $toDouble: '$preco' } } }]
)""",
        L("`'$preco'`, com cifrão e aspas, quer dizer “o valor do campo preco deste documento”. Sem os colchetes em volta, o banco gravaria esse texto ao pé da letra.", "`'$preco'`, with the dollar sign and quotes, means “the value of this document's price field”. Without the square brackets around it, the database would store that text literally."),
        [L("O operador converte para número com casas decimais.", "The operator converts to a number with decimals."), L("É o `$toDouble`.", "It's `$toDouble`.")], antes=SUJO)],
    emB(L("Feche a porta: exija `nome` e, quando houver `preco`, que seja número de zero para cima. O sino, que só tem `precoTexto`, precisa continuar valendo.", "Close the door: require `nome` and, whenever there is a `preco`, that it's a number from zero up. The bell, which only has `precoTexto`, must remain valid."), "doc",
        """db.runCommand({ collMod: 'catalogo', validator: { $jsonSchema: {
  required: ['nome', 'preco'],
  properties: { preco: { bsonType: 'string' } }
} } })""",
        [caso(L("recusa preço em texto", "refuses a price as text"), sonda="db.catalogo.insertOne({ _id: 20, nome: 'copo', preco: '15' })", olha="erro", x="validation"), caso(L("recusa preço negativo", "refuses a negative price"), sonda="db.catalogo.insertOne({ _id: 21, nome: 'copo', preco: -3 })", olha="erro", x="validation"), caso(L("recusa produto sem nome", "refuses a product with no name"), sonda="db.catalogo.insertOne({ _id: 22, preco: 3 })", olha="erro", x="validation"),
         caso(L("aceita preço em número", "accepts a numeric price"), sonda="db.catalogo.insertOne({ _id: 23, nome: 'copo', preco: 15 })\ndb.catalogo.find({ nome: 'copo' })"), caso(L("aceita produto sem preço", "accepts a product with no price"), sonda="db.catalogo.insertOne({ _id: 24, nome: '«sino grande|big bell»', precoTexto: '«a combinar|on request»' })\ndb.catalogo.find({ _id: 24 })", porque=L("Produto a combinar não tem `preco`. Tire o campo da lista de obrigatórios.", "A price-on-request product has no `preco`. Take the field off the required list."))],
        """db.runCommand({ collMod: 'catalogo', validator: { $jsonSchema: {
  required: ['nome'],
  properties: { preco: { bsonType: 'number', minimum: 0 } }
} } })""",
        L("`required` lista os obrigatórios. `properties` descreve os campos quando eles aparecem. `bsonType: 'number'` aceita inteiro e decimal. O catálogo continua livre para ter outros campos.", "`required` lists what's mandatory. `properties` describes fields when they appear. `bsonType: 'number'` accepts integers and decimals. The catalogue is still free to have other fields."),
        [L("Só `nome` é obrigatório. E o tipo de `preco` está trocado.", "Only `nome` is required. And the type of `preco` is the wrong one."), L("Em `properties`, use `preco: { bsonType: 'number', minimum: 0 }`.", "In `properties`, use `preco: { bsonType: 'number', minimum: 0 }`.")], antes=LIMPO, mostra=[colecao("catalogo", LIMPO)]),
    L("Meça, copie, separe, converta, confira e só então ligue a regra. O que não converte ganha um campo próprio, nunca um valor inventado.", "Measure, copy, separate, convert, check, and only then turn the rule on. What can't be converted gets a field of its own, never a made-up value."),
    [escolha(L("Você ligou a validação numa coleção que já tinha 40 documentos errados. O que acontece com eles?", "You turned on validation for a collection that already had 40 bad documents. What happens to them?"),
        [(L("Continuam lá; a regra só olha gravações novas", "They stay; the rule only looks at new writes"), True, L("Isso. E uma alteração futura num deles pode ser recusada.", "Right. And a future change to one of them may be refused.")), (L("São apagados na hora", "They're deleted on the spot"), False, L("O banco não apaga dado por causa de regra nova.", "The database doesn't delete data because of a new rule.")), (L("São convertidos para o tipo certo", "They're converted to the right type"), False, L("Converter é trabalho seu, com um update.", "Converting is your job, with an update."))],
        L("A validação age na escrita. Limpar o que já existe é outro passo, e vem antes.", "Validation acts on writes. Cleaning what already exists is a separate step, and it comes first."), [L("Em que momento a regra é conferida?", "When is the rule checked?"), L("Ao gravar.", "On writing.")])], desafio=True))

# ============================== 03 · PATTERN ==============================
PED = """db.pedidos.insertMany([
  { _id: 1, cliente: { id: 'c1', nome: 'Ana' }, itens: [{ peca: 'vaso', preco: 35, quantidade: 2 }, { peca: 'prato', preco: 22, quantidade: 1 }], status: 'pago' },
  { _id: 2, cliente: { id: 'c2', nome: 'Bia' }, itens: [{ peca: 'mesa', preco: 300, quantidade: 1 }], status: 'aberto' },
  { _id: 3, cliente: { id: 'c1', nome: 'Ana' }, itens: [{ peca: 'azulejo', preco: 9, quantidade: 40 }], status: 'aberto' }
])"""
PED2 = PED + "\ndb.pedidos.insertOne({ _id: 4, cliente: { id: 'c3', nome: 'Caio' }, itens: [{ peca: 'vaso', preco: 40, quantidade: 1 }, { peca: 'vaso', preco: 35, quantidade: 3 }], status: 'pago' })"
M.append(missao("m03a", L("O que anda junto", "What travels together"), "pangolin",
    L("Um pedido tem cliente, itens e situação. Quem vai procurar isto, e como? Se você responder “tanto faz”, eu me enrolo.", "An order has a customer, items and a status. Who will look for this, and how? If you answer “whatever”, I'll roll up."),
    L("""Modelar documentos começa pelas **perguntas**. A página do pedido mostra os itens, os preços e o nome do cliente. Se tudo isso estiver num documento só, a página abre com uma leitura.
**Embutir** é guardar junto: os itens moram dentro do pedido. Serve quando a parte só faz sentido com o todo, é lida com ele e tem tamanho limitado.
**Referenciar** é guardar separado e deixar o identificador: o pedido leva `clienteId` e a ficha completa mora em `clientes`. Serve quando a parte tem vida própria, muda sozinha ou cresce sem parar.
O preço do item dentro do pedido é uma cópia de propósito: é o preço **do dia da compra**. Se a loja mudar o preço amanhã, o pedido de hoje não pode mudar.""",
      """Modelling documents starts with the **questions**. The order page shows the items, the prices and the customer's name. If all of that sits in one document, the page opens with a single read.
**Embedding** means storing together: the items live inside the order. It works when the part only makes sense with the whole, is read with it and has a limited size.
**Referencing** means storing apart and leaving the identifier: the order carries `clienteId` and the full record lives in `clientes`. It works when the part has a life of its own, changes on its own or keeps growing.
The item's price inside the order is a deliberate copy: it's the price **on the day of purchase**. If the shop changes the price tomorrow, today's order must not change."""),
    [termo(L("embutir", "embed"), L("Guardar a parte dentro do documento do todo.", "Storing the part inside the document of the whole.")), termo(L("referenciar", "reference"), L("Guardar só o identificador e deixar a parte em outra coleção.", "Storing only the identifier and leaving the part in another collection.")), termo(L("padrão de acesso", "access pattern"), L("As perguntas que o sistema faz, com que frequência e com que pressa.", "The questions the system asks, how often and how urgently."))],
    [classificar(L("A página do pedido precisa abrir com uma leitura. Para cada parte, escolha.", "The order page must open with one read. Choose for each part."), [("e", L("embutir no pedido", "embed in the order")), ("r", L("referenciar", "reference"))],
        [(L("Os itens comprados, no máximo uns 50", "The items bought, 50 at most"), "e"), (L("O endereço de entrega usado naquele pedido", "The delivery address used for that order"), "e"), (L("A ficha do cliente, com telefones, documentos e preferências", "The customer's record, with phones, papers and preferences"), "r"), (L("O estoque atual de cada peça, que muda o dia todo", "The current stock of each piece, which changes all day"), "r")],
        L("Itens e endereço de entrega pertencem àquele pedido e têm tamanho limitado. A ficha do cliente e o estoque vivem por conta própria e são alterados por outras telas.", "Items and delivery address belong to that order and have a limited size. The customer's record and the stock have lives of their own and are changed by other screens."),
        [L("Pergunte: se eu apagar o pedido, esta parte ainda faz falta?", "Ask: if I delete the order, is this part still needed?"), L("A ficha do cliente e o estoque continuam fazendo falta sem o pedido.", "The customer's record and the stock are still needed without the order.")]),
     escolha(L("Por que o preço do vaso aparece dentro do pedido, se ele já está no catálogo?", "Why does the vase's price appear in the order, if it's already in the catalogue?"),
        [(L("Para o pedido guardar quanto a pessoa pagou naquele dia", "So the order records what the person paid that day"), True, L("Isso. É um fato do pedido, e não pode mudar com o catálogo.", "Right. It's a fact about the order, and must not change with the catalogue.")), (L("Para o catálogo saber o preço mais recente", "So the catalogue knows the latest price"), False, L("É o contrário: o preço mais recente é assunto do catálogo.", "It's the other way round: the latest price is the catalogue's business.")), (L("Porque documento não consegue ler outra coleção", "Because documents can't read another collection"), False, L("Consegue, com `$lookup`. O motivo aqui é outro.", "They can, with `$lookup`. The reason here is different."))],
        L("Há cópias que são duplicação e cópias que são história. Esta é história: ninguém deve atualizá-la.", "Some copies are duplication and some are history. This one is history: nobody should update it."), [L("O vaso sobe para 40 amanhã. Quanto deve aparecer no pedido de hoje?", "The vase goes up to 40 tomorrow. What should today's order show?"), L("35, o que foi pago.", "35, what was paid.")], contexto=rodado("doc", "db.pedidos.findOne({ _id: 1 })", PED)),
     emB(L("Ache os pedidos que têm `vaso` entre os itens. Traga o pedido inteiro.", "Find the orders with a `vaso` among the items. Bring the whole order."), "doc", "db.pedidos.find({ '___': 'vaso' })", [caso(L("o pedido da Ana com vaso", "Ana's order with the vase")), caso(L("com mais pedidos", "with more orders"), antes=PED2)], "db.pedidos.find({ 'itens.peca': 'vaso' })",
        L("O ponto atravessa a lista: `itens.peca` olha o campo `peca` de cada item. Os itens vieram junto, sem segunda busca.", "The dot goes through the list: `itens.peca` looks at the `peca` field of each item. The items came along, with no second search."), [L("O campo mora dentro de cada item da lista.", "The field lives inside each item of the list."), L("`itens.peca`.", "`itens.peca`.")], antes=PED)],
    emB(L("A equipe de produto quer os pedidos em que **um mesmo item** custa até 30 e saiu em 2 unidades ou mais. Com dois filtros soltos, um item pode cumprir o preço e **outro** a quantidade. `$elemMatch` exige tudo do mesmo item.", "The product team wants orders where **the same item** costs 30 or less and sold 2 units or more. With two loose filters, one item can meet the price and **another** the quantity. `$elemMatch` requires it all of the same item."), "doc",
        "db.pedidos.find({\n  'itens.preco': { $lte: 30 },\n  'itens.quantidade': { $gte: 2 }\n})", [caso(L("só o pedido do azulejo", "only the order with the tile"), porque=L("O pedido 1 entrou por engano: o prato custa 22, e quem saiu em 2 unidades foi o vaso.", "Order 1 got in by mistake: the plate costs 22, and it was the vase that sold 2 units.")), caso(L("com outros pedidos", "with other orders"), antes="db.pedidos.insertMany([{ _id: 7, itens: [{ peca: 'copo', preco: 18, quantidade: 6 }, { peca: 'mesa', preco: 300, quantidade: 1 }] }, { _id: 8, itens: [{ peca: 'copo', preco: 18, quantidade: 1 }, { peca: 'vaso', preco: 40, quantidade: 4 }] }])")],
        "db.pedidos.find({\n  itens: { $elemMatch: { preco: { $lte: 30 }, quantidade: { $gte: 2 } } }\n})", L("Os dois filtros soltos perguntam “a lista tem um preço assim?” e “a lista tem uma quantidade assim?”. `$elemMatch` pergunta “existe **um item** assim?”.", "The two loose filters ask “does the list have such a price?” and “does the list have such a quantity?”. `$elemMatch` asks “is there **one item** like this?”."),
        [L("Junte as duas condições dentro de `itens: { $elemMatch: { … } }`.", "Put both conditions inside `itens: { $elemMatch: { … } }`."), L("`{ itens: { $elemMatch: { preco: { $lte: 30 }, quantidade: { $gte: 2 } } } }`.", "`{ itens: { $elemMatch: { preco: { $lte: 30 }, quantidade: { $gte: 2 } } } }`.")], antes=PED, mostra=[colecao("pedidos", PED)]),
    L("Comece pelas perguntas. Embuta o que é lido junto, pertence ao todo e tem limite. Referencie o que vive sozinho.", "Start with the questions. Embed what is read together, belongs to the whole and has a limit. Reference what lives on its own."),
    [escolha(L("Qual destes é o melhor candidato a ficar embutido?", "Which of these is the best candidate for embedding?"), [(L("As 3 fotos da página de uma peça", "The 3 photos on a piece's page"), True, L("Isso: lidas com a peça, poucas e só dela.", "Right: read with the piece, few, and only its own.")), (L("Todas as vendas de uma peça desde 2010", "Every sale of a piece since 2010"), False, L("Cresce para sempre e quase nunca é lida com a peça.", "It grows forever and is rarely read with the piece.")), (L("A ficha da artesã, usada em 400 peças", "The artisan's record, used by 400 pieces"), False, L("Uma mudança na ficha teria de passar por 400 documentos.", "One change to the record would have to go through 400 documents."))],
        L("Três perguntas: é lido junto? Pertence só a este todo? Tem tamanho limitado?", "Three questions: is it read together? Does it belong only to this whole? Is its size limited?"), [L("Procure o que é pequeno e sempre lido com a peça.", "Look for what is small and always read with the piece."), L("Fotos da página.", "Page photos.")])]))

CLI = """db.clientes.insertMany([{ _id: 'c1', nome: 'Ana', cidade: 'Ostra' }, { _id: 'c2', nome: 'Bia', cidade: 'Lago' }, { _id: 'c3', nome: 'Caio', cidade: 'Serra' }])
db.pedidos.insertMany([
  { _id: 1, clienteId: 'c1', total: 92 }, { _id: 2, clienteId: 'c2', total: 300 }, { _id: 3, clienteId: 'c1', total: 360 }, { _id: 4, clienteId: 'c3', total: 15 }
])"""
DUP = """db.clientes.insertMany([{ _id: 'c1', nome: 'Ana' }, { _id: 'c2', nome: 'Bia' }, { _id: 'c3', nome: 'Ana' }])
db.pedidos.insertMany([
  { _id: 1, clienteId: 'c1', clienteNome: 'Ana', status: 'entregue' }, { _id: 2, clienteId: 'c2', clienteNome: 'Bia', status: 'aberto' },
  { _id: 3, clienteId: 'c1', clienteNome: 'Ana', status: 'aberto' }, { _id: 4, clienteId: 'c1', clienteNome: 'Ana', status: 'aberto' }, { _id: 5, clienteId: 'c3', clienteNome: 'Ana', status: 'aberto' }
])"""
M.append(missao("m03b", L("A mesma pedra em dois desenhos", "The same pebble in two pictures"), "teo",
    L("A Ana casou e mudou de nome! Contei na ficha dela na semana passada. Engraçado: os pedidos abertos ainda chamam pelo nome antigo.", "Ana got married and changed her name! I updated her record last week. Funny thing: the open orders still use the old one."),
    L("""Quando o pedido guarda só `clienteId`, a tela que lista pedidos com o nome do cliente precisa de duas coleções. `$lookup` faz a junção dentro do banco, e a cada documento que entra ele procura o par do outro lado. Ele é uma etapa de `aggregate`, que recebe uma **lista de etapas**. Aqui há uma só; a esteira completa vem no mundo 4.
Se essa tela abre mil vezes por dia e o nome muda uma vez por ano, vale copiar o nome para dentro do pedido. Isso se chama **referência estendida**: o identificador mais os poucos campos que a tela usa.
A cópia tem um preço. Quando o nome muda, **alguém precisa atualizar todas as cópias**, e por um tempo as duas versões convivem. No mosaico, a pedra repetida fica bonita para sempre. No banco, a cópia envelhece.""",
      """When the order only stores `clienteId`, a screen listing orders with the customer's name needs two collections. `$lookup` does the join inside the database, and for each incoming document it looks up the match on the other side. It's a stage of `aggregate`, which takes a **list of stages**. Here there's just one; the full pipeline comes in world 4.
If that screen opens a thousand times a day and the name changes once a year, it's worth copying the name into the order. This is called an **extended reference**: the identifier plus the few fields the screen uses.
The copy has a price. When the name changes, **someone has to update every copy**, and for a while both versions coexist. In a mosaic, a repeated pebble stays pretty forever. In a database, a copy goes stale."""),
    [termo("`$lookup`", L("Etapa que busca em outra coleção os documentos que combinam e os põe numa lista.", "A stage that fetches the matching documents from another collection and puts them in a list.")), termo(L("referência estendida", "extended reference"), L("O identificador acompanhado de uma cópia dos campos mais lidos.", "The identifier along with a copy of the most-read fields.")), termo(L("duplicação", "duplication"), L("O mesmo valor em mais de um lugar. Acelera a leitura e encarece a mudança.", "The same value in more than one place. It speeds up reads and makes changes dearer."))],
    [emB(L("Junte cada pedido à ficha do cliente. O resultado da junção fica no campo `cliente`.", "Join each order to its customer's record. The result of the join goes in the `cliente` field."), "doc", """db.pedidos.aggregate([
  { $lookup: {
      from: 'clientes',
      localField: '___',
      foreignField: '_id',
      as: 'cliente'
  } }
])""", [caso(L("cada pedido com o seu cliente", "each order with its customer")), caso(L("com um cliente que não existe", "with a customer that doesn't exist"), antes=CLI + "\ndb.pedidos.insertOne({ _id: 9, clienteId: 'c9', total: 1 })")], """db.pedidos.aggregate([
  { $lookup: {
      from: 'clientes',
      localField: 'clienteId',
      foreignField: '_id',
      as: 'cliente'
  } }
])""", L("`localField` é o campo do pedido e `foreignField` é o do cliente. O resultado é sempre uma lista, mesmo com um só achado. Sem par, a lista vem vazia, e o banco não reclama: ele não garante que o cliente exista.", "`localField` is the order's field and `foreignField` is the customer's. The result is always a list, even with a single match. With no match, the list comes back empty, and the database doesn't complain: it doesn't guarantee that the customer exists."),
        [L("Qual campo do pedido guarda o identificador do cliente?", "Which field of the order holds the customer's identifier?"), L("`clienteId`.", "`clienteId`.")], antes=CLI, mostra=[colecao("pedidos", CLI), colecao("clientes", CLI)]),
     numero(L("Com o nome copiado nos pedidos, quantos documentos precisam mudar quando a Ana (`c1`) troca de nome, contando a ficha dela e **todos** os pedidos?", "With the name copied into the orders, how many documents must change when Ana (`c1`) changes her name, counting her record and **all** the orders?"), 4, L("A ficha mais os pedidos 1, 3 e 4. O pedido 5 também diz Ana, mas é de outra pessoa: `c3`. Atualize pelo identificador, nunca pelo nome.", "Her record plus orders 1, 3 and 4. Order 5 also says Ana, but it's someone else's: `c3`. Update by identifier, never by name."),
        [L("Conte pelo `clienteId`, não pelo nome.", "Count by `clienteId`, not by name."), L("Três pedidos são de `c1`. Some a ficha.", "Three orders belong to `c1`. Add the record.")], tolerancia=0, contexto=[colecao("clientes", DUP), colecao("pedidos", DUP)]),
     emB(L("A Ana `c1` agora se chama `Ana Reis`. Atualize a ficha e os pedidos **abertos** dela. Os entregues ficam como foram.", "Ana `c1` is now called `Ana Reis`. Update her record and her **open** orders. Delivered ones stay as they were."), "doc", "db.clientes.updateOne({ _id: 'c1' }, { $set: { nome: 'Ana Reis' } })\n", [caso(L("a ficha mudou", "the record changed"), sonda="db.clientes.find()"), caso(L("só os pedidos abertos da Ana `c1` mudaram", "only the open orders of Ana `c1` changed"), sonda="db.pedidos.find()", porque=L("Há outra Ana, a `c3`, e um pedido já entregue. O filtro precisa de duas condições.", "There's another Ana, `c3`, and one order already delivered. The filter needs two conditions."))],
        "db.clientes.updateOne({ _id: 'c1' }, { $set: { nome: 'Ana Reis' } })\ndb.pedidos.updateMany({ clienteId: 'c1', status: 'aberto' }, { $set: { clienteNome: 'Ana Reis' } })",
        L("Duplicar é uma decisão com dois lados: o que se lê mais rápido e a lista de lugares a atualizar. Anote essa lista, porque daqui a um ano ninguém lembra dela.", "Duplicating is a decision with two sides: what reads faster, and the list of places to update. Write that list down, because a year from now nobody will remember it."), [L("Vários documentos da mesma cliente e com a mesma situação.", "Several documents, same customer, same status."), L("`updateMany({ clienteId: 'c1', status: 'aberto' }, …)` com `$set` em `clienteNome`.", "`updateMany({ clienteId: 'c1', status: 'aberto' }, …)` with `$set` on `clienteNome`.")], antes=DUP)],
    escolha(L("A lista de pedidos mostra a foto da artesã, que troca de foto quase todo dia. A lista abre poucas vezes. O que guardar no pedido?", "The order list shows the artisan's photo, which changes almost daily. The list is opened only a few times. What should the order store?"),
        [(L("Só o identificador da artesã, e buscar a foto na hora", "Just the artisan's identifier, fetching the photo on the spot"), True, L("Isso. Muda muito e é lida pouco: a cópia daria mais trabalho do que economia.", "Right. It changes a lot and is read a little: the copy would cost more than it saves.")), (L("A foto copiada em todos os pedidos dela", "The photo copied into all of their orders"), False, L("Cada troca de foto atualizaria todos os pedidos.", "Each new photo would update every order.")), (L("A ficha inteira da artesã, para não faltar nada", "The artisan's whole record, so nothing is missing"), False, L("Mais campos copiados são mais campos para envelhecer.", "More copied fields are more fields to go stale."))],
        L("Copie o que é muito lido e quase não muda. Quando a proporção se inverte, a referência simples ganha.", "Copy what is read a lot and hardly changes. When the ratio flips, a plain reference wins."), [L("Compare quantas vezes lê com quantas vezes muda.", "Compare how often it's read with how often it changes."), L("Aqui muda mais do que é lida.", "Here it changes more than it's read.")]),
    L("Duplicar paga quando se lê muito e se muda pouco. Toda cópia entra numa lista de lugares a atualizar.", "Duplicating pays off when reads are many and changes few. Every copy goes on a list of places to update."),
    [escolha(L("Um `$lookup` não achou o cliente de um pedido. O que aparece?", "A `$lookup` found no customer for an order. What shows up?"), [(L("O pedido, com uma lista vazia no campo da junção", "The order, with an empty list in the join field"), True, L("Isso. Ele se parece com a junção à esquerda do SQL.", "Right. It behaves like SQL's left join.")), (L("Um erro dizendo que o cliente não existe", "An error saying the customer doesn't exist"), False, L("O banco não confere essa ligação sozinho.", "The database doesn't check that link by itself.")), (L("Nada: o pedido sai do resultado", "Nothing: the order drops out of the result"), False, L("Só sairia se você usasse `$unwind` depois.", "It would only drop out if you used `$unwind` afterwards."))],
        L("Em documentos, a garantia de que o par existe é responsabilidade do programa. Num banco relacional, a chave estrangeira cuida disso.", "With documents, making sure the match exists is the program's job. In a relational database, the foreign key takes care of it."), [L("Lembre do pedido do cliente `c9`.", "Remember the order from customer `c9`."), L("Ele apareceu, com a lista vazia.", "It showed up, with an empty list.")])]))

COM = """db.pecas.insertOne({ _id: 7, nome: 'mosaico', preco: 120, totalComentarios: 3, ultimos: [{ quem: 'Ana', texto: 'chegou bem' }, { quem: 'Bia', texto: 'linda cor' }, { quem: 'Caio', texto: '«bem pesado|quite heavy»' }] })
db.comentarios.insertMany([{ _id: 1, peca: 7, quem: 'Ana', texto: 'chegou bem' }, { _id: 2, peca: 7, quem: 'Bia', texto: 'linda cor' }, { _id: 3, peca: 7, quem: 'Caio', texto: '«bem pesado|quite heavy»' }])"""
ONDE = [op("dentro", "todos dentro da peça", "all inside the piece"), op("fora", "todos em outra coleção", "all in another collection"), op("ultimos", "os 5 últimos dentro, todos fora", "the last 5 inside, all outside")]
M.append(missao("m03c", L("A lista que não para", "The list that won't stop"), "suri",
    L("Meu mosaico mais vendido ficou famoso. São 200 mil comentários, e a página dele agora não abre. As outras continuam rápidas!", "My best-selling mosaic got famous. It has 200 thousand comments, and its page no longer opens. The others are still fast!"),
    L("""Embutir uma lista é ótimo enquanto ela tem um limite. Comentário não tem: a peça famosa recebe mais, o documento engorda, e **cada leitura carrega tudo**, mesmo que a tela mostre cinco.
No MongoDB, um documento tem no máximo **16 MB**. Antes desse teto, a lentidão já chegou.
Três saídas comuns:
- **Separar**: cada comentário é um documento, com o identificador da peça.
- **Subconjunto**: os poucos que a tela mostra ficam dentro, e a lista completa fica fora.
- **Número pronto**: guardar `totalComentarios` e somar 1 a cada comentário, em vez de contar a cada visita.
No subconjunto, `$push` com `$slice` mantém o tamanho: entra um, sai o mais antigo.""",
      """Embedding a list is great as long as it has a limit. Comments don't: the famous piece gets more, the document swells, and **every read hauls it all**, even if the screen shows five.
In MongoDB, a document can be **16 MB** at most. Long before that ceiling, it has already become slow.
Three common ways out:
- **Separate**: each comment is a document, with the piece's identifier.
- **Subset**: the few the screen shows stay inside, and the full list stays outside.
- **Ready-made number**: store `totalComentarios` and add 1 per comment, instead of counting on every visit.
In the subset, `$push` with `$slice` keeps the size: one goes in, the oldest goes out."""),
    [termo(L("lista sem limite", "unbounded list"), L("Lista embutida que cresce com o uso e nunca para.", "An embedded list that grows with use and never stops.")), termo(L("subconjunto", "subset"), L("Guardar dentro só os itens mais lidos e deixar o resto em outra coleção.", "Keeping only the most-read items inside and the rest in another collection.")), termo("`$slice`", L("No `$push`, corta a lista. Com número negativo, guarda os últimos.", "In `$push`, trims the list. With a negative number, it keeps the last ones."))],
    [bancada(L("Onde guardar os comentários para a página da peça abrir com **uma leitura** e o documento ficar **abaixo de 1 MB**?", "Where should comments go so the piece's page opens with **one read** and the document stays **under 1 MB**?"),
        [param("onde", L("Comentários", "Comments"), ONDE, ini="dentro"), param("n", L("Comentários na peça famosa", "Comments on the famous piece"), [op("300", "300"), op("20000", "20 mil", "20 thousand"), op("200000", "200 mil", "200 thousand")], ini="300")],
        [med("mb", "MB da peça", "MB of the piece", 2), med("leC", "leituras para abrir a página", "reads to open the page"), med("esc", "gravações por comentário", "writes per comment")], {"onde": "ultimos", "n": "200000"},
        L("Dentro, 300 comentários cabem bem e 200 mil passam de 20 MB, acima do teto de 16. Fora, o documento fica leve e a página lê seis documentos: a peça e cinco comentários. Com o subconjunto, uma leitura basta, e o preço é gravar em dois lugares.", "Inside, 300 comments fit nicely and 200 thousand go past 20 MB, above the 16 MB ceiling. Outside, the document stays light and the page reads six documents: the piece and five comments. With the subset, one read is enough, and the price is writing in two places."),
        [L("Rode com 200 mil comentários nas três formas e compare as colunas.", "Run all three with 200 thousand comments and compare the columns."), L("Só uma forma tem uma leitura e documento leve ao mesmo tempo.", "Only one has a single read and a light document at once.")],
        sim="engorda", metas=[meta(L("uma leitura para abrir a página", "one read to open the page"), "leC", "<=", 1), meta(L("documento abaixo de 1 MB", "document under 1 MB"), "mb", "<=", 1), meta(L("com os 200 mil comentários", "with all 200 thousand comments"), "leT", ">=", 4000, L("Com poucos comentários tudo cabe. Teste com os 200 mil da peça famosa.", "With few comments everything fits. Test with the famous piece's 200 thousand."))],
        prever=prever(L("Com 200 mil comentários dentro, a peça cabe no limite de 16 MB?", "With 200 thousand comments inside, does the piece fit in the 16 MB limit?"), [L("Cabe, com folga", "Yes, with room to spare"), L("Não cabe", "No")], 1, L("Cada comentário tem uns 120 bytes: 200 mil dão mais de 20 MB.", "Each comment is about 120 bytes: 200 thousand make over 20 MB."))),
     emB(L("Chegou um comentário do Davi. Ponha em `ultimos`, mantendo só os **3 mais novos**, e some 1 em `totalComentarios`.", "A comment from Davi came in. Add it to `ultimos`, keeping only the **3 newest**, and add 1 to `totalComentarios`."), "doc", """db.comentarios.insertOne({ _id: 4, peca: 7, quem: 'Davi', texto: 'perfeito' })
db.pecas.updateOne({ _id: 7 }, {
  $push: { ultimos: { $each: [{ quem: 'Davi', texto: 'perfeito' }], $slice: ___ } },
  $inc: { totalComentarios: 1 }
})""", [caso(L("ficaram os três mais novos e o total certo", "the three newest stayed and the total is right"), sonda="db.pecas.findOne({ _id: 7 })"), caso(L("com uma peça sem comentários", "with a piece that has no comments"), antes="db.pecas.insertOne({ _id: 7, nome: 'mosaico', totalComentarios: 0, ultimos: [] })", sonda="db.pecas.findOne({ _id: 7 })")], """db.comentarios.insertOne({ _id: 4, peca: 7, quem: 'Davi', texto: 'perfeito' })
db.pecas.updateOne({ _id: 7 }, {
  $push: { ultimos: { $each: [{ quem: 'Davi', texto: 'perfeito' }], $slice: -3 } },
  $inc: { totalComentarios: 1 }
})""", L("`-3` guarda os três do fim, que são os mais novos. Com `3` ficariam os três primeiros, e o Davi nem apareceria.", "`-3` keeps the three at the end, which are the newest. With `3` you'd keep the first three, and Davi wouldn't show at all."), [L("O novo entra no fim da lista. Você quer guardar o fim.", "The new one goes at the end of the list. You want to keep the end."), L("Número negativo conta do fim: `-3`.", "A negative number counts from the end: `-3`.")], antes=COM, mostra=[rodado("doc", "db.pecas.findOne({ _id: 7 })", COM, so=True, titulo=L("a peça antes", "the piece before"), medidor=False)]),
     multipla(L("Quais destas listas não devem ficar embutidas?", "Which of these lists should not be embedded?"), [(L("Seguidores de uma banca", "Followers of a stall"), True), (L("Dias da semana em que a banca abre", "Weekdays when the stall opens"), False), (L("Leituras de uma balança, uma a cada 5 segundos", "Readings from a scale, one every 5 seconds"), True), (L("Telefones de contato de um cliente", "A customer's contact phone numbers"), False), (L("Histórico de preços gravado a cada minuto", "Price history saved every minute"), True)],
        L("Seguidores, leituras e histórico crescem com o tempo ou com a fama. Dias da semana são no máximo sete, e telefones costumam ser dois ou três.", "Followers, readings and history grow with time or fame. Weekdays are seven at most, and phone numbers are usually two or three."), [L("Imagine cada lista daqui a cinco anos.", "Picture each list five years from now."), L("Três delas crescem sem parar.", "Three of them never stop growing.")])],
    escolha(L("Uma oficina tem até 12 alunos por turma. A tela da turma sempre mostra os nomes. Cada aluno também tem uma página própria, com notas. Qual desenho combina?", "A workshop takes up to 12 students per class. The class screen always shows their names. Each student also has their own page, with grades. Which design fits?"),
        [(L("Turma com nome e identificador dos alunos; ficha do aluno à parte", "Class with students' names and identifiers; student record apart"), True, L("Isso: uma leitura na tela da turma, e o resto do aluno tem a sua casa.", "Right: one read for the class screen, and the rest of the student has its own home.")), (L("Turma com a ficha completa de cada aluno dentro", "Class with each student's full record inside"), False, L("As notas ficariam presas na turma, e a página do aluno teria de procurá-las lá.", "Grades would be trapped in the class, and the student's page would have to dig them out.")), (L("Três coleções, e juntar tudo em cada tela", "Three collections, joining everything on every screen"), False, L("Funciona, mas faz três buscas para uma lista de 12 nomes que quase não muda.", "It works, but takes three searches for a list of 12 names that hardly changes."))],
        L("São no máximo 12, o nome quase não muda e a tela sempre usa: referência estendida. As notas vivem com o aluno.", "There are 12 at most, names hardly change and the screen always uses them: an extended reference. Grades live with the student."), [L("A lista tem limite? O que a tela da turma precisa de cada aluno?", "Does the list have a limit? What does the class screen need from each student?"), L("Só o nome. O resto pode ficar na ficha.", "Just the name. The rest can stay in the record.")]),
    L("Lista embutida precisa de limite. Se cresce com o uso, separe, e guarde dentro só o que a tela mostra.", "An embedded list needs a limit. If it grows with use, separate it, and keep inside only what the screen shows."),
    [escolha(L("A página de uma peça ficou lenta, e só a dela. Qual é a primeira suspeita?", "One piece's page became slow, and only that one. What's the first suspect?"), [(L("Uma lista embutida que cresceu demais naquele documento", "An embedded list that grew too long in that document"), True, L("Isso. O tamanho é de cada documento, e o dela estourou.", "Right. Size belongs to each document, and this one blew up.")), (L("O servidor está sem memória", "The server is out of memory"), False, L("Aí todas as páginas sofreriam.", "Then every page would suffer.")), (L("A coleção tem documentos demais", "The collection has too many documents"), False, L("Buscar por `_id` não fica lento por isso, e as outras seguem rápidas.", "Searching by `_id` doesn't slow down for that, and the others are still fast."))],
        L("Quando só um registro é lento, olhe o tamanho dele antes de olhar o servidor.", "When a single record is slow, look at its size before you look at the server."), [L("O que esta peça tem de diferente?", "What's different about this piece?"), L("Ela é a famosa.", "It's the famous one.")])], desafio=True))
