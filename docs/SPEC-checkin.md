# SPEC-checkin — Recepção e check-in

Versão 0.5 · proposta de especificação · 13/12/2026

## Objetivo
Registrar chegada com ingresso individual e operação resiliente.

## Estado observado da alpha
QR por convite confirmado, código e leitor BarcodeDetector no frontend com fallback manual, bloqueio de duplicidade e teste de duas leituras simultâneas. E2E da câmera ainda não homologado; sem entrada individual/offline.

## Escopo final (backlog)
QR revogável e exclusivo, scanner, entradas parciais, busca, permissões temporárias, vários dispositivos, offline com fila, conflitos explícitos, localização de mesa e histórico.

## Entidades e fronteiras
Ticket, device, checkin event, override, reconciliation queue.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Ticket inválido/revogado/outro evento negado; duas leituras online resultam em uma entrada; offline detecta conflito na reconciliação; exceção exige responsável; carga de 10 recepções testada.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.

## Delta verificado da alpha 0.5
QR individual por nome, chegada parcial, validação manual e concorrência; grupo legado preservado. Sem regras de janela, dispositivo ou offline. Veja evidências e critérios não atendidos na matriz.
