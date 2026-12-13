# SPEC-entertainment — Jogos, missões e DJ

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Criar participação lúdica adequada à idade.

## Estado observado da alpha
Enquetes com voto único por convite confirmado, fechamento, missões fotográficas com aprovação, pedido de música e aprovação do DJ, gating simulado por plano. Sem jogos avançados, streaming ou integração musical.

## Escopo final (backlog)
Missões fotográficas, caça ao tesouro, bingo, quiz, enquetes, legendas, adivinhações, equipes, ranking opcional, pódio e certificados; jogos customizados, votos, desafios assistidos; pedidos de músicas, aprovação DJ, filtros, playlists autorizadas, trilha de momentos especiais.

## Entidades e fronteiras
Game, question, session, answer, score, challenge, team, song request, queue.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Sessão e votos isolados; respostas/score idempotentes, antiabuso e moderação; nenhum ranking de aparência, aposta ou exposição indevida; DJ aprova conteúdo; sem distribuição de música sem licença.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
