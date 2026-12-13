# SPEC-events — Eventos e site

Versão 0.5 · proposta de especificação · 13/12/2026

## Objetivo
Criar e publicar um site privado, acessível e configurável.

## Estado observado da alpha
Um evento editável, seções textuais de identidade, traje, programação, estacionamento, história, contagem regressiva na interface, link de mapa e ICS com UTC-04 fixo; publicação comercial e fuso IANA pendentes.

## Escopo final (backlog)
Multi-evento; tipos de celebração; versões/rascunhos/publicação; história, agenda ICS, countdown, mapa, estacionamento, dress code, cardápio, transporte, hospedagem, homenagens, seções reordenáveis; idiomas; PIN, domínio e controle de indexação.

## Entidades e fronteiras
Event, event_settings, event_pages, page_versions, sections.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Dados publicados correspondem à versão aprovada; convidados não veem rascunhos; fuso explícito; site privado por padrão; edição e rollback testados; mobile e teclado utilizáveis.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.

## Delta verificado da alpha 0.5
Categoria e seções textuais de cardápio, transporte, FAQ e homenagens; snapshots locais após primeira publicação; calendário segue versão publicada. Veja evidências e critérios não atendidos na matriz.
