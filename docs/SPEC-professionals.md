# SPEC-professionals — Área profissional B2B

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Permitir cerimonialistas e fornecedores operarem diversos eventos com isolamento.

## Estado observado da alpha
Não implementado; um evento e um administrador local.

## Escopo final (backlog)
Multiempresa/multievento, papéis, white label, domínio, CRM, modelos reutilizáveis, permissões temporárias de fornecedores, portal de aprovação, pacotes de eventos, API, webhook, relatórios e colaboração.

## Entidades e fronteiras
Organization, membership, client, proposal, event assignment, white-label theme, API credential, webhook.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Tenant A nunca acessa tenant B; papéis mínimos e revogação; webhook assinado/retry; contrato B2B e franquia explícitos; teste com empresas independentes.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
