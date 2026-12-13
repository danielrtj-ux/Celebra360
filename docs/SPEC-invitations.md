# SPEC-invitations — Identidade visual e convites

Versão 0.5 · proposta de especificação · 13/12/2026

## Objetivo
Criar uma experiência visual original e coerente em todos os materiais.

## Estado observado da alpha
Três temas, layouts, acentos, monograma e seções persistentes; preview no código da interface. Sem canvas livre, animações ou exportação gráfica.

## Escopo final (backlog)
Editor arrastar/soltar, camadas, alinhamento, agrupamento, fontes licenciadas, cores, texturas, monogramas, histórico, desfazer/refazer, salvamento automático; PNG/JPG/PDF/Stories; Save the Date; vídeo, envelope, lacre e animação; preview responsivo; identidade aplicada a QR, site, ingresso, telão e agradecimentos.

## Entidades e fronteiras
Brand kit, template, asset, layer, revision, publication.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Exportações preservam texto e proporção; acessibilidade e movimento reduzido; nenhuma fonte/música sem licença; undo/redo e versões reproduzíveis; identidade sincronizada sem sobrescrever personalização.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.

## Delta verificado da alpha 0.5
Histórico local de publicação (até 100 versões) e restauração para rascunho. Editor livre, exportação de arte e autosave pendentes. Veja evidências e critérios não atendidos na matriz.
