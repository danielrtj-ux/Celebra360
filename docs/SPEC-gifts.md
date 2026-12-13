# SPEC-gifts — Presentes e homenagens

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Organizar contribuições e mensagens sem custodiar dinheiro inicialmente.

## Estado observado da alpha
Lista e reserva exclusiva/cancelamento pelo titular, mural textual com aprovação. Sem Pix, checkout ou contribuição financeira.

## Escopo final (backlog)
Produtos/links, reserva e cancelamento, Pix direto adulto, presentes simbólicos, cartão via provedor regularizado, mensagens texto/foto/voz/vídeo, aprovação, cápsula do tempo, homenagens e agradecimento.

## Entidades e fronteiras
Gift list, item, reservation, beneficiary, tribute, guestbook entry, report.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Reserva concorrente não duplica; Pix exibe beneficiário autorizado e não simula confirmação; nenhuma custódia na V1; mensagens privadas e moderadas; LGPD e direitos autorais revisados.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
