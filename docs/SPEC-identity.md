# SPEC-identity — Identidade e isolamento

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Autenticar organizadores e colaboradores sem exigir conta dos convidados.

## Estado observado da alpha
Sessão administrativa local e acesso a convite por token; sem contas individuais, RBAC ou multiempresa.

## Escopo final (backlog)
Cadastro/login/recuperação; MFA para privilegiados; RBAC; RLS; sessão individual revogável; convite de equipe; autorização temporal; isolamento por tenant/evento.

## Entidades e fronteiras
Usuário, organização, membership, evento, papel e sessão.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Dois tenants não conseguem acessar registros, arquivos ou canais em comum; revogação é imediata; logs não contêm segredo; tokens expiram e podem ser rotacionados.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
