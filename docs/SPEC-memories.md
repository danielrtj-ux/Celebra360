# SPEC-memories — Pós-evento e recordações

Versão 0.5 · proposta de especificação · 13/12/2026

## Objetivo
Devolver a memória digital ao responsável, com portabilidade.

## Estado observado da alpha
Download individual do original e ZIP administrativo de aprovadas; pausa de novos envios. Sem retrospectiva, fotolivro, backup externo ou retenção automatizada.

## Escopo final (backlog)
ZIP integral, site estático offline, livro de visitas e fotolivro, retrospectivas, Stories, seleção de melhores fotos sem biometria, relatório de participação/despesas, bloqueio de novos envios, extensão de retenção e exclusão.

## Entidades e fronteiras
Archive, export job, media manifest, book project, story, retention request.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Manifesto/checksums comprovam exportação; jobs retomáveis; arquivos privados e expiram; não perde fotos sem aviso; descarte e restauração de teste documentados.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.

## Delta verificado da alpha 0.5
HTML offline com fotos sanitizadas e recados aprovados, relatório agregado JSON; não é exportação integral nem política de retenção. Veja evidências e critérios não atendidos na matriz.
