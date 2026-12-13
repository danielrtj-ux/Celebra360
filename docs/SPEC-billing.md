# SPEC-billing — Planos, cobrança e quotas

Versão 0.3 · proposta de especificação · 13/12/2026

## Objetivo
Garantir Free útil e monetização sustentável, com limites no servidor.

## Estado observado da alpha
Catálogo de hipóteses, seleção administrativa de plano de demonstração e limites server-side para enquetes, missões e DJ. Upload tem limites locais fixos; nenhum pagamento real.

## Escopo final (backlog)
Checkout via provedor regularizado; Pix/cartão; evento avulso e assinatura B2B; upgrade/downgrade, cupom, estorno, cancelamento e reconciliação; franquia de armazenamento, mensagens e IA; alertas; contabilidade de custos e limites configuráveis.

## Entidades e fronteiras
Plan/version, entitlement, order, subscription, invoice, payment event, quota reservation, usage record, credit ledger.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Webhook com assinatura e idempotência; direito nasce após confirmação real; quota concorrente sem exceder; preço/termos claros; reembolso consistente; Free mantém RSVP e exportação de dados; nenhuma transação real em testes.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
