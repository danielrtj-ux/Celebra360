# SPEC-communication — Comunicação

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Enviar convites, lembretes e avisos de maneira autorizada.

## Estado observado da alpha
Copiar link local no painel; nenhuma automação ou entrega externa.

## Escopo final (backlog)
WhatsApp manual, API oficial com créditos, e-mail, SMS, web push autorizados; mensagens dinâmicas; segmentação; agendamento; histórico, falhas, retries; opt-out, limite de frequência; métricas realmente fornecidas por canal.

## Entidades e fronteiras
Template, campaign, recipient, message, consent, delivery, outbox.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Nunca enviar sem autorização; opt-out impede envio; retries não duplicam; dados sensíveis não expostos; falha explícita e rastreável; sem automação não oficial de WhatsApp.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
