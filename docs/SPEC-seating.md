# SPEC-seating — Mesas e salão

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Distribuir convidados respeitando capacidade e preferências.

## Estado observado da alpha
Mesas, capacidade e alocação de grupos; localização da própria mesa no convite; sem planta visual ou assentos individuais.

## Escopo final (backlog)
Planta interativa, formatos de mesa, cadeiras, palco/buffet/pista, regras familiares, acessibilidade, sugestão automática, impressão e localizador privado; congelamento da planta aprovada.

## Entidades e fronteiras
Floor plan, zone, table, seat, assignment, rule.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Sem sobrelotação sob concorrência; no máximo um assento por pessoa; resposta altera disponibilidade com regra definida; conflito exige resolução; mudança pós-aprovação não é silenciosa.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
