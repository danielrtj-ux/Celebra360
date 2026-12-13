# SPEC-administration — Backoffice e operações

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Operar o SaaS com observabilidade, suporte e responsabilidade.

## Estado observado da alpha
Painel local e moderação, CI declarada mas ainda não executada remotamente. Backoffice comercial, suporte e operação multiempresa pendentes.

## Escopo final (backlog)
Gestão de usuários, planos, cupons, conciliação, utilização, moderação, biblioteca/licenças, suporte, incidentes, logs, monitoramento, feature flags, analytics de conversão e retenção; gestão de solicitações de privacidade.

## Entidades e fronteiras
Support ticket, audit log, flag, incident, metric, content report, privacy request.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Acesso excepcional auditado e mínimo; alertas e restauração testados; dados de menores fora de analytics de marketing; não expor segredos; rollout e rollback verificáveis.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
