# Segurança

Encontrou uma falha? Não abra uma issue pública. Use **Security → Report a vulnerability** neste repositório (aviso privado).

## O que o jogo faz para se proteger

- **Conta a partir da segunda missão.** Sem conta, o progresso fica só no navegador (`pangolin-db:v1`) e nada de login é carregado. Com conta (Supabase, PKCE), cada pessoa só lê e grava a própria linha em `progresso_nosql` (RLS). O jogo nunca grava antes de conseguir ler o que já estava na conta.
- **A consulta da pessoa não sai do aparelho.** Os quatro bancos são motores pequenos em JavaScript, com um leitor próprio para cada linguagem: nada do que se escreve vira código do navegador (sem `eval`).
- **Nenhum banco de verdade por trás.** O jogo não se conecta a servidor de dados nenhum; os dados de exemplo são inventados.
- **Certificado conferido no servidor**: o código `CF-PNG-…` exige as 37 missões e o projeto final (mínimo 38).
- **Métricas anônimas**: só eventos, nunca o que a pessoa digita. Dá para desligar; Do Not Track e Global Privacy Control são respeitados.
- **Content Security Policy** em todas as páginas, sem script ou estilo inline. `eval` fica proibido.
- **Biblioteca de login versionada** e conferida por SHA-256 no CI.
- **CI só de leitura**, com o teste de segurança comum da Code Fauna.
