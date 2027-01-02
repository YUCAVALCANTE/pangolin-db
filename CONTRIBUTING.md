# Como contribuir

1. Abra uma issue contando o que quer mudar.
2. Faça um fork, crie uma branch com nome descritivo e mande um pull request para a `main`, dizendo o que muda e como testar.
3. Missões ficam em `ferramentas/ato1.py` a `ato4.py`; o projeto, em `ferramentas/projeto_final.py`. Depois de editar:

   ```sh
   python3 ferramentas/gerar_conteudo.py
   python3 ferramentas/gerar_paginas.py
   python3 ferramentas/conferir_respostas.py
   python3 ferramentas/conferir_bancos.py   # precisa de Docker
   ```

   Consulta nova precisa rodar igual no banco de verdade: o começo de `conferir_bancos.py` mostra como subir os quatro. Nunca edite à mão `conteudo/jogo.json`, `index.html`, `ementa/`, `aulas/` ou `404.html`. Ao mudar `css/`, suba `V` em `gerar_paginas.py`.
4. Rode os testes do README. O check `conteudo` precisa passar.

## Regras de conteúdo

- Todo texto em português e inglês. Linguagem simples; termo técnico explicado na hora.
- Código é escrito uma vez, com nomes em português; o inglês sai de `ferramentas/glossario.txt`. Palavra nova precisa entrar lá.
- Todo exercício de código tem um começo que falha e uma solução que passa, nos dois idiomas. O teste confere a resposta e o que foi lido, não o jeito: outra solução correta precisa passar.
- Número que aparece numa explicação sai de uma conta que dá para repetir com os dados do repositório, nunca de cabeça.
- Certo e errado se dizem com símbolo e tipo de contorno. Desenho de grafo, medidor e simulação têm descrição em texto e não dependem só da cor.
- Número citado vai com fonte em `js/jogo/paginas.js`.
- Pessoas e vendas são inventadas. Número de um banco real (limite, versão) entra com fonte.
- Comando usado no curso e ausente dos motores entra em `js/motor/` com a mesma resposta e a mesma mensagem de erro do banco oficial.

O currículo segue o [GDD do Pangolin.db](https://github.com/YUCAVALCANTE/code-fauna/blob/main/docs/gdd/pangolin-db.md).

Ao contribuir, você concorda em licenciar o código sob AGPL-3.0 e o conteúdo sob CC BY-NC-SA 4.0.
