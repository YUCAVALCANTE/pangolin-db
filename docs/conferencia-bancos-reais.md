# Conferência nos bancos de verdade

O jogo roda as consultas em motores pequenos, escritos para o curso (`js/motor/`). Cada consulta das missões e cada receita da oficina também rodou no banco de verdade, com os mesmos dados, e as respostas foram comparadas. Última conferência: 02/01/2027.

| Banco | Versão | Execuções | Iguais | Sem como rodar |
|---|---|---:|---:|---:|
| MongoDB | 9.0.9 | 133 | 126 | 7 |
| Redis | 8.12.2 | 28 | 28 | 0 |
| Cassandra | 5.0.9 | 16 | 16 | 0 |
| Neo4j | 2026.11.0 | 18 | 18 | 0 |

## O que é comparado

- **MongoDB:** os documentos ou o valor devolvidos, quantos foram achados, mudados e apagados, a mensagem de erro e o medidor: `totalDocsExamined` e `totalKeysExamined` do `explain('executionStats')`.
- **Redis:** a resposta de cada comando. `@clock +N`, que só existe no jogo, vira a redução do prazo das chaves em N segundos.
- **Cassandra:** colunas, linhas, ordem dentro da partição e a recusa com `ALLOW FILTERING`.
- **Neo4j:** colunas, linhas e ordem.

## Diferenças conhecidas

- **`$vectorSearch`** não existe no `mongod` sozinho: precisa do processo de busca `mongot` ou do Atlas. Essas consultas não rodaram no banco de verdade. No jogo, a busca é exata, com a nota de cosseno que a documentação descreve, `(1 + cosseno) / 2`.
- **Índice com prazo:** a faxina do MongoDB segue o relógio da máquina e não dá para adiantar. As consultas com `@clock` ficaram de fora; no jogo, some quem passou do prazo em `expireAfterSeconds`.
- **`$lookup`:** o medidor do jogo não soma as chaves lidas na coleção de fora; o MongoDB soma.
- **Sem ordem pedida,** o jogo devolve sempre na mesma ordem. O MongoDB, o Neo4j e o Cassandra, entre partições, podem devolver em outra. A comparação ignora a ordem nesses casos, e as missões avisam.
- **`_id` gerado:** cada banco cria o seu.
- **Medidor do Cassandra e do Neo4j:** partições, linhas, nós e relações são contados pelo motor do jogo. O Cassandra mede isso com `TRACING ON` e o Neo4j com `PROFILE`, em outras unidades.
- **Réplicas, partições entre servidores, quórum e cópia de segurança** (mundos 9 a 11) são simulações, com rede e falhas marcadas de antemão. Não são comparadas com um conjunto real de servidores.

## Como repetir

```
pip install cassandra-driver redis neo4j
docker run -d --name pg-mongo --network host mongo:9 --port 27117
docker run -d --name pg-redis --network host redis:8 --port 7379
docker run -d --name pg-cass --network host cassandra:5
docker run -d --name pg-neo --network host -e NEO4J_AUTH=none neo4j:2026.11.0-community
python3 ferramentas/conferir_bancos.py
```

Com alguma diferença, o programa mostra a consulta e as duas respostas, e este arquivo não é reescrito.

## Consultas

### MongoDB

- igual: `` db.produtos.insertMany([ { _id: 2, nome: 'vaso', preco: 35, litros: 4 }, { _id: 3, nome: 'chá', preco: 12, validade: '2027-08-30' } ]) db.produtos.find({ litros: 4 }, { nome: 1 }) ``
- igual: `` db.produtos.insertMany([ { _id: 2, nome: 'vaso', preco: 35, litros: 4 }, { _id: 3, nome: 'chá', preco: 12, validade: '2027-08-30' } ]) db.produtos.find({ validade: { $exists: true } }, { nome: 1, validade: 1 }) ``
- igual: `` db.produtos.insertMany([ { _id: 2, nome: 'vaso', preco: 35, litros: 4 }, { _id: 3, nome: 'chá', preco: 12, validade: '2027-08-30' } ]) db.produtos.find({}, { nome: 1, preco: 1 }) ``
- igual: `` db.pecas.find().limit(8) ``
- igual: `` db.pecas.find({ 'artesa.cidade': 'Ostra' }) ``
- igual: `` db.pecas.find({ 'artesa.cidade': 'Ostra' }) ``
- igual: `` db.produtos.find().limit(8) ``
- igual: `` db.produtos.find({ preco: { $exists: false } }) ``
- igual: `` db.produtos.find({ preco: { $exists: false } }) ``
- igual: `` db.pecas.find().limit(8) ``
- igual: `` db.pecas.find( { tipo: 'barro', preco: { $lte: 50 } }, { nome: 1, preco: 1, _id: 0 } ).sort({ preco: 1 }) ``
- igual: `` db.pecas.find( { tipo: 'barro', preco: { $lte: 50 } }, { nome: 1, preco: 1, _id: 0 } ).sort({ preco: 1 }) ``
- igual: `` db.pecas.find({ cores: 'azul', estoque: { $gt: 0 } }).sort({ preco: -1 }).limit(2) ``
- igual: `` db.pecas.find({ cores: 'azul', estoque: { $gt: 0 } }).sort({ preco: -1 }).limit(2) ``
- igual: `` db.pecas.find( { tipo: { $in: ['cerâmica', 'pedra'] }, estoque: { $lt: 50 } }, { nome: 1, estoque: 1, _id: 0 } ).sort({ nome: 1 }) ``
- igual: `` db.pecas.find( { tipo: { $in: ['cerâmica', 'pedra'] }, estoque: { $lt: 50 } }, { nome: 1, estoque: 1, _id: 0 } ).sort({ nome: 1 }) ``
- igual: `` db.pecas.replaceOne({ _id: 4 }, { preco: 320 }) db.pecas.findOne({ _id: 4 }) ``
- igual: `` db.pecas.updateOne({ _id: 1 }, { $inc: { estoque: -2 } }) db.pecas.updateOne({ _id: 4 }, { $set: { preco: 320 } }) db.pecas.findOne({ _id: 1 }) ``
- igual: `` db.pecas.updateOne({ _id: 1 }, { $inc: { estoque: -2 } }) db.pecas.updateOne({ _id: 4 }, { $set: { preco: 320 } }) db.pecas.findOne({ _id: 4 }) ``
- igual: `` db.pecas.updateOne({ _id: 1 }, { $inc: { estoque: -2 } }) db.pecas.updateOne({ _id: 4 }, { $set: { preco: 320 } }) db.pecas.find() ``
- igual: `` db.pecas.updateMany({ tipo: 'barro' }, { $set: { promo: true } }) db.pecas.deleteMany({ estoque: 0 }) db.pecas.find({ promo: true }) ``
- igual: `` db.pecas.updateMany({ tipo: 'barro' }, { $set: { promo: true } }) db.pecas.deleteMany({ estoque: 0 }) db.pecas.find({}, { nome: 1, estoque: 1 }) ``
- igual: `` db.pecas.updateMany({ tipo: 'barro' }, { $set: { promo: true } }) db.pecas.deleteMany({ estoque: 0 }) db.pecas.find() ``
- igual: `` db.visitas.updateOne({ _id: 'hoje' }, { $inc: { total: 1 } }, { upsert: true }) db.visitas.find() ``
- igual: `` db.visitas.updateOne({ _id: 'hoje' }, { $inc: { total: 1 } }, { upsert: true }) db.visitas.find() ``
- igual: `` db.catalogo.find().limit(8) ``
- igual: `` db.catalogo.find({ preco: { $type: 'string' } }) ``
- igual: `` db.catalogo.find({ preco: { $type: 'string' } }) ``
- igual: `` db.catalogo.updateMany( { preco: { $type: 'string', $not: /^[0-9]+$/ } }, { $rename: { preco: 'precoTexto' } } ) db.catalogo.updateMany( { preco: { $type: 'string' } }, [{ $set: { preco: { $toDouble: '$preco' } } }] ) db.catalogo. … ``
- igual: `` db.catalogo.updateMany( { preco: { $type: 'string', $not: /^[0-9]+$/ } }, { $rename: { preco: 'precoTexto' } } ) db.catalogo.updateMany( { preco: { $type: 'string' } }, [{ $set: { preco: { $toDouble: '$preco' } } }] ) db.catalogo. … ``
- igual: `` db.catalogo.updateMany( { preco: { $type: 'string', $not: /^[0-9]+$/ } }, { $rename: { preco: 'precoTexto' } } ) db.catalogo.updateMany( { preco: { $type: 'string' } }, [{ $set: { preco: { $toDouble: '$preco' } } }] ) db.catalogo. … ``
- igual: `` db.catalogo.find().limit(8) ``
- igual: `` db.runCommand({ collMod: 'catalogo', validator: { $jsonSchema: { required: ['nome'], properties: { preco: { bsonType: 'number', minimum: 0 } } } } }) db.catalogo.insertOne({ _id: 20, nome: 'copo', preco: '15' }) ``
- igual: `` db.runCommand({ collMod: 'catalogo', validator: { $jsonSchema: { required: ['nome'], properties: { preco: { bsonType: 'number', minimum: 0 } } } } }) db.catalogo.insertOne({ _id: 21, nome: 'copo', preco: -3 }) ``
- igual: `` db.runCommand({ collMod: 'catalogo', validator: { $jsonSchema: { required: ['nome'], properties: { preco: { bsonType: 'number', minimum: 0 } } } } }) db.catalogo.insertOne({ _id: 22, preco: 3 }) ``
- igual: `` db.runCommand({ collMod: 'catalogo', validator: { $jsonSchema: { required: ['nome'], properties: { preco: { bsonType: 'number', minimum: 0 } } } } }) db.catalogo.insertOne({ _id: 23, nome: 'copo', preco: 15 }) db.catalogo.find({ n … ``
- igual: `` db.runCommand({ collMod: 'catalogo', validator: { $jsonSchema: { required: ['nome'], properties: { preco: { bsonType: 'number', minimum: 0 } } } } }) db.catalogo.insertOne({ _id: 24, nome: 'sino grande', precoTexto: 'a combinar' } … ``
- igual: `` db.pedidos.findOne({ _id: 1 }) ``
- igual: `` db.pedidos.find({ 'itens.peca': 'vaso' }) ``
- igual: `` db.pedidos.find({ 'itens.peca': 'vaso' }) ``
- igual: `` db.pedidos.find().limit(8) ``
- igual: `` db.pedidos.find({ itens: { $elemMatch: { preco: { $lte: 30 }, quantidade: { $gte: 2 } } } }) ``
- igual: `` db.pedidos.find({ itens: { $elemMatch: { preco: { $lte: 30 }, quantidade: { $gte: 2 } } } }) ``
- igual: `` db.pedidos.find().limit(8) ``
- igual: `` db.clientes.find().limit(8) ``
- igual: `` db.pedidos.aggregate([ { $lookup: { from: 'clientes', localField: 'clienteId', foreignField: '_id', as: 'cliente' } } ]) ``
- igual: `` db.pedidos.aggregate([ { $lookup: { from: 'clientes', localField: 'clienteId', foreignField: '_id', as: 'cliente' } } ]) ``
- igual: `` db.clientes.find().limit(8) ``
- igual: `` db.pedidos.find().limit(8) ``
- igual: `` db.clientes.updateOne({ _id: 'c1' }, { $set: { nome: 'Ana Reis' } }) db.pedidos.updateMany({ clienteId: 'c1', status: 'aberto' }, { $set: { clienteNome: 'Ana Reis' } }) db.clientes.find() ``
- igual: `` db.clientes.updateOne({ _id: 'c1' }, { $set: { nome: 'Ana Reis' } }) db.pedidos.updateMany({ clienteId: 'c1', status: 'aberto' }, { $set: { clienteNome: 'Ana Reis' } }) db.pedidos.find() ``
- igual: `` db.pecas.findOne({ _id: 7 }) ``
- igual: `` db.comentarios.insertOne({ _id: 4, peca: 7, quem: 'Davi', texto: 'perfeito' }) db.pecas.updateOne({ _id: 7 }, { $push: { ultimos: { $each: [{ quem: 'Davi', texto: 'perfeito' }], $slice: -3 } }, $inc: { totalComentarios: 1 } }) db. … ``
- igual: `` db.comentarios.insertOne({ _id: 4, peca: 7, quem: 'Davi', texto: 'perfeito' }) db.pecas.updateOne({ _id: 7 }, { $push: { ultimos: { $each: [{ quem: 'Davi', texto: 'perfeito' }], $slice: -3 } }, $inc: { totalComentarios: 1 } }) db. … ``
- igual: `` db.pedidos.find({ banca: 12 }) ``
- igual: `` db.pedidos.find({ banca: 12 }) ``
- igual: `` db.pedidos.find({ banca: 12 }).limit(600) ``
- igual: `` db.pedidos.createIndex({ banca: 1 }) db.pedidos.find({ banca: 12 }) ``
- igual: `` db.pedidos.createIndex({ banca: 1 }) db.pedidos.find({ banca: 12 }) db.pedidos.find({ banca: 3 }) ``
- igual: `` db.pedidos.createIndex({ cliente: 1, status: 1, dia: -1 }) db.pedidos.find({ cliente: 'c007', status: 'aberto' }).sort({ dia: -1 }) ``
- igual: `` db.pedidos.createIndex({ cliente: 1, status: 1, dia: -1 }) db.pedidos.find({ cliente: 'c007', status: 'aberto' }).sort({ dia: -1 }) db.pedidos.find({ cliente: 'c031', status: 'aberto' }).sort({ dia: -1 }) ``
- igual: `` db.pedidos.find().limit(8) ``
- igual: `` db.pedidos.aggregate([{ $match: { banca: 12 } }, { $unwind: '$itens' }, { $group: { _id: '$itens', vezes: { $sum: 1 } } }, { $limit: 2 }]) ``
- igual: `` db.pedidos.aggregate([ { $group: { _id: '$banca', vendeu: { $sum: '$total' } } }, { $sort: { vendeu: -1 } } ]) ``
- igual: `` db.pedidos.aggregate([ { $group: { _id: '$banca', vendeu: { $sum: '$total' } } }, { $sort: { vendeu: -1 } } ]) ``
- igual: `` db.pedidos.aggregate([ { $group: { _id: '$banca', vendeu: { $sum: '$total' } } }, { $match: { vendeu: { $gt: 80 } } }, { $sort: { vendeu: -1 } } ]) ``
- igual: `` db.pedidos.aggregate([ { $group: { _id: '$banca', vendeu: { $sum: '$total' } } }, { $match: { vendeu: { $gt: 80 } } }, { $sort: { vendeu: -1 } } ]) ``
- igual: `` db.pedidos.aggregate([ { $unwind: '$itens' }, { $group: { _id: '$itens', vezes: { $sum: 1 } } }, { $sort: { vezes: -1, _id: 1 } }, { $limit: 2 } ]) ``
- igual: `` db.pedidos.aggregate([ { $unwind: '$itens' }, { $group: { _id: '$itens', vezes: { $sum: 1 } } }, { $sort: { vezes: -1, _id: 1 } }, { $limit: 2 } ]) ``
- igual: `` db.pedidos.getIndexes() db.pedidos.dropIndex('banca_1') db.pedidos.dropIndex('total_1') ``
- igual: `` db.pedidos.getIndexes() db.pedidos.dropIndex('banca_1') db.pedidos.dropIndex('total_1') db.pedidos.find({ banca: 12 }) ``
- igual: `` db.pedidos.getIndexes() db.pedidos.dropIndex('banca_1') db.pedidos.dropIndex('total_1') db.pedidos.find({ cliente: 'c010' }) ``
- igual: `` db.pedidos.createIndex( { banca: 1, dia: 1 }, { partialFilterExpression: { status: 'aberto' } } ) db.pedidos.find({ banca: 12, status: 'aberto' }).sort({ dia: 1 }) ``
- igual: `` db.pedidos.createIndex({ banca: 1, dia: 1, total: 1 }) db.pedidos.find({ banca: 12 }, { _id: 0, dia: 1, total: 1 }) ``
- igual: `` db.clientes.createIndex({ email: 1 }, { unique: true }) db.clientes.insertOne({ _id: 9, nome: 'Bia', email: 'ana@mercado.exemplo' }) ``
- igual: `` db.clientes.createIndex({ email: 1 }, { unique: true }) db.clientes.insertOne({ _id: 9, nome: 'Bia', email: 'bia@mercado.exemplo' }) db.clientes.countDocuments() ``
- igual: `` db.pecas.find().limit(8) ``
- igual: `` db.pecas.find( { $text: { $search: 'barro flores' } }, { nome: 1, nota: { $meta: 'textScore' } } ).sort({ nota: { $meta: 'textScore' } }).limit(2) ``
- igual: `` db.pecas.find({ $text: { $search: 'jarro' } }, { nome: 1 }) ``
- igual: `` db.pecas.find().limit(8) ``
- não rodou: `` db.pecas.aggregate([ { $vectorSearch: { index: 'vetor_pecas', path: 'v', queryVector: [1, 1, 0], exact: true, limit: 3 } }, { $project: { nome: 1, _id: 0 } } ]) ``
- não rodou: `` db.pecas.aggregate([ { $vectorSearch: { index: 'vetor_pecas', path: 'v', queryVector: [1, 0, 0.3], exact: true, limit: 2, filter: { banca: 12 } } }, { $project: { nome: 1, _id: 0 } } ]) ``
- igual: `` db.pecas.find().limit(8) ``
- não rodou: `` db.pecas.aggregate([ { $vectorSearch: { index: 'vetor_pecas', path: 'v', queryVector: [1, 0, 0.3], exact: true, limit: 2, filter: { assinada: true, estoque: { $gt: 0 } } } }, { $project: { nome: 1, _id: 0 } } ]) ``
- não rodou: `` db.pecas.aggregate([ { $vectorSearch: { index: 'vetor_pecas', path: 'v', queryVector: [1, 0, 0.3], exact: true, limit: 2, filter: { assinada: true, estoque: { $gt: 0 } } } }, { $project: { nome: 1, _id: 0 } } ]) ``
- igual: `` db.carrinhos.find().limit(8) ``
- igual: `` db.carrinhos.aggregate([ { $unwind: '$itens' }, { $group: { _id: '$cliente', itens: { $addToSet: '$itens' } } }, { $merge: { into: 'juntos' } } ]) db.juntos.aggregate([{ $unwind: '$itens' }, { $sort: { itens: 1 } }]) ``
- igual: `` db.carrinhos.aggregate([ { $unwind: '$itens' }, { $group: { _id: '$cliente', itens: { $addToSet: '$itens' } } }, { $merge: { into: 'juntos' } } ]) db.juntos.aggregate([{ $unwind: '$itens' }, { $sort: { itens: 1 } }]) ``
- igual: `` db.pecas_copia.find().limit(8) ``
- igual: `` db.pecas.find().limit(8) ``
- igual: `` db.pecas_copia.aggregate([ { $project: { preco: 1 } }, { $merge: { into: 'pecas', on: '_id', whenMatched: 'merge', whenNotMatched: 'discard' } } ]) db.pecas.find().sort({ _id: 1 }) ``
- igual: `` db.pecas_copia.aggregate([ { $project: { preco: 1 } }, { $merge: { into: 'pecas', on: '_id', whenMatched: 'merge', whenNotMatched: 'discard' } } ]) db.pecas.find().sort({ _id: 1 }) ``
- igual: `` db.pecas.find().limit(8) ``
- igual: `` db.pecas.aggregate([ { $project: { _id: 0, nome: 1, valor: { $ifNull: ['$preco.valor', '$preco'] } } }, { $sort: { nome: 1 } } ]) ``
- igual: `` db.pecas.aggregate([ { $project: { _id: 0, nome: 1, valor: { $ifNull: ['$preco.valor', '$preco'] } } }, { $sort: { nome: 1 } } ]) ``
- igual: `` db.pecas.updateMany( { versao: { $exists: false } }, [{ $set: { preco: { valor: '$preco', moeda: 'BRL' }, versao: 2 } }] ) db.pecas.find().sort({ _id: 1 }) ``
- igual: `` db.pecas.updateMany( { versao: { $exists: false } }, [{ $set: { preco: { valor: '$preco', moeda: 'BRL' }, versao: 2 } }] ) db.pecas.find().sort({ _id: 1 }) ``
- igual: `` db.entregas.find().limit(8) ``
- igual: `` db.entregas.find({ _id: 51, retirada: { $eq: { $ne: '' } } }) ``
- igual: `` db.pedidos.find().limit(8) ``
- igual: `` db.pedidos.updateMany( { cliente: 'ana' }, { $set: { cliente: 'removido' }, $unset: { fone: '' } } ) db.pedidos.countDocuments({ $or: [{ cliente: 'ana' }, { fone: '5511' }] }) ``
- igual: `` db.pedidos.updateMany( { cliente: 'ana' }, { $set: { cliente: 'removido' }, $unset: { fone: '' } } ) db.pedidos.aggregate([{ $group: { _id: null, soma: { $sum: '$total' } } }]) ``
- igual: `` db.pedidos.updateMany( { cliente: 'ana' }, { $set: { cliente: 'removido' }, $unset: { fone: '' } } ) db.pedidos.find().sort({ _id: 1 }) ``
- igual: `` db.contatos.find().limit(8) ``
- não rodou: `` db.contatos.createIndex({ criadoEm: 1 }, { expireAfterSeconds: 2592000 }) @clock +432000 db.contatos.find() ``
- não rodou: `` db.contatos.createIndex({ criadoEm: 1 }, { expireAfterSeconds: 2592000 }) @clock +432000 db.contatos.find() @clock +2592000 db.contatos.countDocuments() ``
- não rodou: `` db.contatos.createIndex({ criadoEm: 1 }, { expireAfterSeconds: 2592000 }) @clock +432000 db.contatos.find() ``
- igual: `` db.pedidos.countDocuments() ``
- igual: `` db.pedidos.find().limit(4) ``
- igual: `` db.pedidos.createIndex({ banca: 1, dia: 1 }) db.pedidos.find({ banca: 12, dia: '2027-03-04' }) ``
- igual: `` db.pedidos.find().limit(8) ``
- igual: `` db.pedidos.updateOne( { _id: 51, status: 'aberto' }, { $set: { status: 'pago' }, $push: { avisos: 'pago' } } ) db.pedidos.find({ _id: 51 }) ``
- igual: `` db.pedidos.updateOne( { _id: 51, status: 'aberto' }, { $set: { status: 'pago' }, $push: { avisos: 'pago' } } ) db.pedidos.find({ _id: 51 }) ``
- igual: `` db.pedidos.aggregate([ { $group: { _id: '$banca', vendeu: { $sum: '$total' } } }, { $sort: { vendeu: -1 } }, { $limit: 3 } ]) ``
- igual: `` db.pedidos.aggregate([ { $group: { _id: '$banca', vendeu: { $sum: '$total' } } }, { $sort: { vendeu: -1 } }, { $limit: 3 } ]) ``
- igual: `` db.pecas.find().limit(8) ``
- igual: `` db.pecas.updateOne( { _id: 7, estoque: { $gt: 0 } }, { $inc: { estoque: -1 }, $push: { avisos: 'vendida' } } ) db.pecas.find({ _id: 7 }) ``
- igual: `` db.pecas.updateOne( { _id: 7, estoque: { $gt: 0 } }, { $inc: { estoque: -1 }, $push: { avisos: 'vendida' } } ) db.pecas.find({ _id: 7 }) ``
- igual: `` db.pecas.updateOne( { _id: 7, estoque: { $gt: 0 } }, { $inc: { estoque: -1 }, $push: { avisos: 'vendida' } } ) db.pecas.find({ _id: 8 }) ``
- igual: `` db.pedidos.find().limit(4) ``
- igual: `` db.pedidos.createIndex({ banca: 1, status: 1, dia: -1 }) db.pedidos.find({ banca: 12, status: 'aberto' }).sort({ dia: -1 }) ``
- igual: `` db.avaliacoes.find().limit(8) ``
- igual: `` db.avaliacoes.aggregate([ { $group: { _id: '$peca', media: { $avg: '$nota' }, quantas: { $sum: 1 } } }, { $match: { media: { $gte: 4 }, quantas: { $gte: 2 } } }, { $sort: { media: -1 } } ]) ``
- igual: `` db.avaliacoes.aggregate([ { $group: { _id: '$peca', media: { $avg: '$nota' }, quantas: { $sum: 1 } } }, { $match: { media: { $gte: 4 }, quantas: { $gte: 2 } } }, { $sort: { media: -1 } } ]) ``
- igual: `` db.pecas.find().limit(8) ``
- igual: `` db.pecas.updateMany( { 'avaliacoes.cliente': 'ana' }, { $pull: { avaliacoes: { cliente: 'ana' } } } ) db.pecas.countDocuments({ 'avaliacoes.cliente': 'ana' }) ``
- igual: `` db.pecas.updateMany( { 'avaliacoes.cliente': 'ana' }, { $pull: { avaliacoes: { cliente: 'ana' } } } ) db.pecas.find().sort({ _id: 1 }) ``
- igual: `` db.pedidos.aggregate([ { $group: { _id: '$banca', total: { $sum: '$total' } } }, { $sort: { total: -1 } }, { $limit: 5 } ]) ``
- igual: `` db.orders.aggregate([ { $group: { _id: '$stall', total: { $sum: '$total' } } }, { $sort: { total: -1 } }, { $limit: 5 } ]) ``
- igual: `` db.pecas.createIndex({ tipo: 1, preco: 1 }) db.pecas.find({ tipo: 'vaso', preco: { $lt: 40 } }).sort({ preco: 1 }) ``
- igual: `` db.pieces.createIndex({ kind: 1, price: 1 }) db.pieces.find({ kind: 'vase', price: { $lt: 40 } }).sort({ price: 1 }) ``
- igual: `` db.pecas.find({ cor: 'azul' }).limit(5) ``
- igual: `` db.pieces.find({ colour: 'blue' }).limit(5) ``

### Redis

- igual: `` HSET carrinho:ana vaso 2 prato 1 EXPIRE carrinho:ana 1800 HGETALL carrinho:ana ``
- igual: `` HSET carrinho:ana vaso 2 prato 1 EXPIRE carrinho:ana 1800 TTL carrinho:ana ``
- igual: `` HSET carrinho:ana vaso 2 prato 1 EXPIRE carrinho:ana 1800 @clock +1860 EXISTS carrinho:ana ``
- igual: `` @clock +1200 HINCRBY carrinho:ana vaso 1 EXPIRE carrinho:ana 1800 HGET carrinho:ana vaso ``
- igual: `` @clock +1200 HINCRBY carrinho:ana vaso 1 EXPIRE carrinho:ana 1800 TTL carrinho:ana ``
- igual: `` @clock +1200 HINCRBY carrinho:ana vaso 1 EXPIRE carrinho:ana 1800 HGET carrinho:ana prato ``
- igual: `` SET codigo:bia 4821 EX 300 GETDEL codigo:bia EXISTS codigo:bia ``
- igual: `` SET codigo:bia 4821 EX 300 GETDEL codigo:bia ``
- igual: `` GET preco:vaso DEL preco:vaso SET preco:vaso 40 EX 60 GET preco:vaso ``
- igual: `` GET preco:vaso DEL preco:vaso SET preco:vaso 40 EX 60 TTL preco:vaso ``
- igual: `` GET preco:vaso DEL preco:vaso SET preco:vaso 40 EX 60 @clock +61 GET preco:vaso ``
- igual: `` A> SET reserva:mesa ana EX 600 NX B> SET reserva:mesa bia EX 600 NX GET reserva:mesa ``
- igual: `` A> SET reserva:mesa ana EX 600 NX B> SET reserva:mesa bia EX 600 NX ``
- igual: `` A> SET reserva:mesa ana EX 600 NX B> SET reserva:mesa bia EX 600 NX @clock +601 EXISTS reserva:mesa ``
- igual: `` RPUSH fila:entregas p1 p2 p3 LMOVE fila:entregas fila:andamento LEFT RIGHT LRANGE fila:entregas 0 -1 ``
- igual: `` RPUSH fila:entregas p1 p2 p3 LMOVE fila:entregas fila:andamento LEFT RIGHT LRANGE fila:andamento 0 -1 ``
- igual: `` RPUSH fila:entregas p1 p2 p3 LMOVE fila:entregas fila:andamento LEFT RIGHT ``
- igual: `` A> WATCH saldo A> GET saldo A> MULTI A> DECRBY saldo 30 B> DECRBY saldo 50 A> EXEC GET saldo GET saldo ``
- igual: `` A> WATCH saldo A> GET saldo A> MULTI A> DECRBY saldo 30 B> DECRBY saldo 50 A> EXEC GET saldo ``
- igual: `` ZINCRBY placar 3 suri ZRANGE placar 0 1 REV WITHSCORES ``
- igual: `` ZINCRBY placar 3 suri ZRANGE placar 0 1 REV WITHSCORES ``
- igual: `` SET aviso:881 1 NX EX 86400 ``
- igual: `` SET aviso:881 1 NX EX 86400 ``
- igual: `` SET aviso:881 1 NX EX 86400 TTL aviso:881 ``
- igual: `` HSET carrinho:ana tapete 1 sino 2 EXPIRE carrinho:ana 1800 TTL carrinho:ana @clock +1860 EXISTS carrinho:ana ``
- igual: `` HSET cart:ana rug 1 bell 2 EXPIRE cart:ana 1800 TTL cart:ana @clock +1860 EXISTS cart:ana ``
- igual: `` INCR visitas INCR visitas INCRBY visitas 10 GET visitas ``
- igual: `` INCR visits INCR visits INCRBY visits 10 GET visits ``

### Cassandra

- igual: `` SELECT * FROM leituras LIMIT 9; ``
- igual: `` SELECT hora, peso FROM leituras WHERE balanca = 'b1' AND hora >= '2027-03-10 09:00'; ``
- igual: `` SELECT * FROM leituras WHERE peso > 7; ``
- igual: `` CREATE TABLE visor ( balanca text, hora timestamp, peso double, PRIMARY KEY (balanca, hora) ) WITH CLUSTERING ORDER BY (hora DESC); INSERT INTO visor (balanca, hora, peso) VALUES ('b1', '2027-03-10 08:00', 2.5); INSERT INTO visor  … ``
- igual: `` CREATE TABLE visor ( balanca text, hora timestamp, peso double, PRIMARY KEY (balanca, hora) ) WITH CLUSTERING ORDER BY (hora DESC); INSERT INTO visor (balanca, hora, peso) VALUES ('b1', '2027-03-10 08:00', 2.5); INSERT INTO visor  … ``
- igual: `` SELECT hora, peso FROM leituras WHERE balanca = 'b1' AND dia = '2027-03-10'; SELECT hora, peso FROM leituras WHERE balanca = 'b1' AND dia = '2027-03-09' AND hora >= '2027-03-09 12:00'; ``
- igual: `` INSERT INTO pedidos_por_cliente (cliente, dia, numero, total) VALUES ('ana', '2027-03-10', 51, 92); INSERT INTO pedidos_por_banca (banca, dia, numero, cliente, total) VALUES (12, '2027-03-10', 51, 'ana', 92); SELECT * FROM pedidos … ``
- igual: `` INSERT INTO pedidos_por_cliente (cliente, dia, numero, total) VALUES ('ana', '2027-03-10', 51, 92); INSERT INTO pedidos_por_banca (banca, dia, numero, cliente, total) VALUES (12, '2027-03-10', 51, 'ana', 92); SELECT * FROM pedidos … ``
- igual: `` CREATE TABLE abertos_por_banca ( banca int, dia date, numero int, cliente text, PRIMARY KEY (banca, dia, numero) ); INSERT INTO abertos_por_banca (banca, dia, numero, cliente) VALUES (12, '2027-03-10', 51, 'ana'); INSERT INTO aber … ``
- igual: `` CREATE TABLE abertos_por_banca ( banca int, dia date, numero int, cliente text, PRIMARY KEY (banca, dia, numero) ); INSERT INTO abertos_por_banca (banca, dia, numero, cliente) VALUES (12, '2027-03-10', 51, 'ana'); INSERT INTO aber … ``
- igual: `` SELECT sum(total) FROM pedidos_partes WHERE banca = 12 AND dia = '2027-03-10' AND parte IN (0, 1, 2, 3); ``
- igual: `` SELECT sum(total) FROM pedidos_partes WHERE banca = 12 AND dia = '2027-03-10' AND parte IN (0, 1, 2, 3); ``
- igual: `` SELECT hora, peso FROM leituras WHERE balanca = 'b2' AND dia = '2027-03-09' LIMIT 6; ``
- igual: `` SELECT hour, weight FROM readings WHERE scale = 'b2' AND day = '2027-03-09' LIMIT 6; ``
- igual: `` SELECT hora, peso FROM leituras WHERE peso > 29; ``
- igual: `` SELECT hour, weight FROM readings WHERE weight > 29; ``

### Neo4j

- igual: `` MATCH (n) RETURN count(n) ``
- igual: `` MATCH (o)-[e:ENVIA]->(b:Banca {nome: 'Suri'}) RETURN o.nome, e.horas ORDER BY e.horas ``
- igual: `` MATCH (o)-[e:ENVIA]->(b:Banca {nome: 'Suri'}) RETURN o.nome, e.horas ORDER BY e.horas ``
- igual: `` MATCH (s:Pedreira)-[:ENVIA]->(o:Oficina)-[:ENVIA]->(b:Banca) RETURN s.nome, o.nome, b.nome ORDER BY b.nome ``
- igual: `` MATCH (s:Pedreira)-[:ENVIA]->(o:Oficina)-[:ENVIA]->(b:Banca) RETURN s.nome, o.nome, b.nome ORDER BY b.nome ``
- igual: `` MATCH p = (o {nome: 'Lago'})-[:ENVIA]->{1,4}(b {nome: 'Suri'}) RETURN [n IN nodes(p) | n.nome] AS rota, reduce(t = 0, r IN relationships(p) | t + r.horas) AS horas ORDER BY horas ``
- igual: `` MATCH p = (o {nome: 'Lago'})-[:ENVIA]->{1,4}(b {nome: 'Suri'}) RETURN [n IN nodes(p) | n.nome] AS rota, reduce(t = 0, r IN relationships(p) | t + r.horas) AS horas ORDER BY horas ``
- igual: `` MATCH p = (o {nome: 'Lago'})-[:ENVIA]->{1,5}(b:Banca) WHERE none(n IN nodes(p) WHERE n.nome = 'Moinho') RETURN DISTINCT b.nome ``
- igual: `` MATCH p = (o {nome: 'Lago'})-[:ENVIA]->{1,5}(b:Banca) WHERE none(n IN nodes(p) WHERE n.nome = 'Moinho') RETURN DISTINCT b.nome ``
- igual: `` MATCH (n) RETURN count(n) ``
- igual: `` MATCH (c:Conta)-[:USA]->(t:Telefone) WITH t, collect(c.nome) AS contas WHERE size(contas) >= 3 RETURN t.numero, contas ``
- igual: `` MATCH (c:Conta)-[:USA]->(t:Telefone) WITH t, collect(c.nome) AS contas WHERE size(contas) >= 3 RETURN t.numero, contas ``
- igual: `` MATCH (a:Conta)-[:PAGOU]->{3}(a) RETURN DISTINCT a.nome ORDER BY a.nome ``
- igual: `` MATCH (a:Conta)-[:PAGOU]->{3}(a) RETURN DISTINCT a.nome ORDER BY a.nome ``
- igual: `` MATCH (a:Pessoa {nome: 'Ana'})-[:COMPROU]->(p:Peca)<-[:COMPROU]-(outra:Pessoa) RETURN outra.nome, p.nome ``
- igual: `` MATCH (a:Person {name: 'Ana'})-[:BOUGHT]->(p:Piece)<-[:BOUGHT]-(other:Person) RETURN other.name, p.name ``
- igual: `` MATCH (a:Pessoa {nome: 'Ana'})-[:CONHECE*1..3]->(b:Pessoa) RETURN b.nome ``
- igual: `` MATCH (a:Person {name: 'Ana'})-[:KNOWS*1..3]->(b:Person) RETURN b.name ``
