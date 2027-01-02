# Pangolin.db

**Modele. Espalhe. Confie.** · *Shape it. Spread it. Trust it.*

Jogo gratuito e bilíngue (PT/EN) para aprender **bancos de dados NoSQL** e escolher o certo para cada problema: documentos, índices e agregação, chave-valor, colunas largas, grafos, busca por texto e por vetores, réplicas e quórum, partições, cópia de segurança, migração, acesso e LGPD. Às vezes a resposta certa é o banco relacional, e o jogo também ensina a dizer isso. É o 50º jogo da [Code Fauna](https://yucavalcante.com/code-fauna/).

- Jogar: https://yucavalcante.com/pangolin-db/
- Ementa: https://yucavalcante.com/pangolin-db/ementa/
- Aulas para ler, sem JavaScript: https://yucavalcante.com/pangolin-db/aulas/

## O que tem

- 12 mundos, 37 missões, um caso novo em cada uma e um projeto final com nota. Cerca de 16 horas.
- **Quatro bancos no navegador**, sem instalar nada: a mesma escrita do MongoDB (`mongosh`), do Redis, do Cassandra (CQL) e do Neo4j (Cypher).
- **Medidor de pedras**: cada documento lido vira uma pedra. Dá para ver o que a consulta abriu à toa e o que serviu.
- **Simulações**: três cidades trocando recados atrasados, partições quentes, cópia de segurança e restauração.
- **Projeto final** que sai num arquivo para rodar num MongoDB de verdade.
- **Oficina do mosaico**: um piso para montar com as pedras ganhas e os quatro bancos sem nota.
- Certificado, revisão espaçada, "Já sei um pouco" e conta.

## Os motores e os bancos de verdade

Os motores de `js/motor/` foram escritos para o curso e entendem só o que as missões usam. `python3 ferramentas/conferir_bancos.py` roda todas as consultas também no MongoDB, no Redis, no Cassandra e no Neo4j e compara as respostas. O resultado e as diferenças conhecidas estão em [docs/conferencia-bancos-reais.md](docs/conferencia-bancos-reais.md).

O Mercado das Pedras, as pessoas e os números são inventados. O projeto não tem ligação com MongoDB, Redis, Apache Cassandra nem Neo4j.

## Como mexer

Site estático, sem etapa de build. Para abrir: `python3 -m http.server 8765` na raiz.

| Onde | O quê |
| --- | --- |
| `ferramentas/ato1.py` a `ato4.py`, `projeto_final.py` | missões e projeto, nos dois idiomas |
| `ferramentas/glossario.txt`, `nomes_bancos.txt` | tradução dos nomes que aparecem no código |
| `ferramentas/gerar_conteudo.py`, `gerar_paginas.py` | escrevem `conteudo/jogo.json`, a página do jogo, a ementa e as aulas |
| `ferramentas/arte/` | desenha cenas, personagens e peças em mosaico de pedra |
| `js/motor/` | os quatro bancos, os dados de exemplo e as simulações |
| `js/jogo/resultado.js`, `quadros.js`, `bancada.js`, `oficina.js` | respostas, medidor, grafo, exercícios e oficina |

## Testes

```sh
python3 ferramentas/gerar_conteudo.py --conferir && python3 ferramentas/gerar_paginas.py --conferir
python3 ferramentas/conferir_respostas.py
mkdir -p code-fauna/js && echo "// vazio" > code-fauna/js/medicao.js
npm install --no-save playwright axe-core && python3 -m http.server 8765 &
node testes/esquema.mjs && node testes/niveis.mjs && node testes/jogo.mjs && node testes/conta.mjs && node testes/nuvem.mjs && node testes/porta.mjs && node testes/espera.mjs && node testes/aparelhos.mjs && node testes/acessibilidade.mjs
```

## Licenças

Código sob AGPL-3.0 (`LICENSE`); conteúdo educacional e arte sob CC BY-NC-SA 4.0 (`LICENSE-CONTEUDO`). Fontes tipográficas Marcellus, Ysabeau (só os algarismos), Mulish e JetBrains Mono sob SIL OFL (`fontes/`). Nome e logo seguem a política de marca da Code Fauna.
