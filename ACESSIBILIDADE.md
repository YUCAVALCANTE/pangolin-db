# Acessibilidade · Pangolin.db

Meta: WCAG 2.2 nível AA no jogo, na ementa, nas aulas e na página 404. Este documento conta o que foi conferido e o que falta. **Não é uma declaração de conformidade.**

## Conferido em 02/01/2027

- **Teste automático** (`testes/acessibilidade.mjs`, em todo pull request): axe-core com as regras WCAG 2.0 a 2.2, A e AA, mais boas práticas, em computador (1280 × 900), iPhone 13 emulado e 320 px, em português (com movimento reduzido) e inglês. Passa por início, mundo, caderno, selos, oficina, fontes, certificado, revisão, projeto e cada tipo de pergunta (montar, esteira, grafo, bancada e código incluídos), antes de responder, com aviso e com acerto. Resultado: zero problemas.
- O mesmo teste reprova rolagem lateral e alvo de toque menor que 24 × 24 px.
- **Jogo inteiro** (`testes/jogo.mjs`): as 37 missões, o projeto, a oficina e as falhas de rede com "Tentar de novo".

## O que o jogo faz

- Tudo funciona por teclado; nada exige arrastar. A ordem se muda com botões Subir e Descer.
- As tabelas são tabelas de verdade, com cabeçalho. Valor ausente aparece escrito, `null`.
- O medidor diz em texto quantos documentos foram lidos. Cada grafo tem "Ver como lista", e a simulação das cidades, "Ver como texto". Cada tipo de nó tem forma própria, além da cor.
- O editor é um campo de texto comum: Tab sai do campo.
- Os nós do grafo recebem foco e respondem a Enter e Espaço.
- O texto fica sobre pedra lisa; o mosaico é moldura.
- Acerto, erro e meta cumprida têm símbolo e texto, além da cor.
- Texto maior, mais contraste, animações e sons nos ajustes. "Reduzir movimento" do sistema é respeitado.
- Sem tempo, ranking ou perda por ficar dias sem jogar.
- As aulas funcionam sem JavaScript.

## Falta

- Testar com leitores de tela de verdade (NVDA, VoiceOver e TalkBack).
- Testar com pessoas do público e em celulares reais, com zoom de 200%.

Encontrou uma barreira? Abra uma issue contando o aparelho, o navegador e a tela.
