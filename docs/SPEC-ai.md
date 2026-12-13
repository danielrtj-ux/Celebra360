# SPEC-ai — Assistente de IA

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Ajudar sem substituir autorização ou cálculo determinístico.

## Estado observado da alpha
Não implementado; nenhum serviço de IA chamado.

## Escopo final (backlog)
Sugestões de design/textos, paletas e cronograma; orçamento determinístico; curadoria sem biometria, duplicatas, quiz, desafios, FAQ de informações permitidas e copiloto; fallback sem IA, limites de custo, aprovação de ações e revisão.

## Entidades e fronteiras
AI request, model policy, prompt version, usage, evaluation, draft.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Isolamento de dados, prompt injection e ferramentas testados; não publica/envia/paga sem autorização; sem treino com dados privados sem base legal; custo limitado por conta/evento; fallback funcional.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
