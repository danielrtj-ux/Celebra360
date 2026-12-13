# SPEC-live — Telão e operação ao vivo

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Exibir somente mídia autorizada, com controle rápido.

## Estado observado da alpha
Slideshow em aba autenticada com polling a cada 4 s e mensagens aprovadas no código; teste integrado bloqueado. Não há telão independente nem realtime.

## Escopo final (backlog)
Mosaico, transições, slideshow, QR permanente, recados, cronograma, contagem, ensaio, controle remoto limitado, pausa, tela de segurança, fallback offline de conteúdo aprovado.

## Entidades e fronteiras
Screen session, display playlist, presentation, moderation event.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Mídia não aprovada nunca exibida; revogação/ocultação chega em prazo definido; papel de operador sem acesso administrativo; recuperação após queda; meta p95 de atualização 3 s verificada.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
