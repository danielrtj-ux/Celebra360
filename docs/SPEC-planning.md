# SPEC-planning — Orçamento e planejamento

Versão 0.6 · proposta de especificação · 13/12/2026

## Objetivo
Acompanhar custos, tarefas e fornecedores com precisão.

## Estado observado da alpha
Orçamento em centavos, despesas, checklist e cadastro privado de fornecedores. Alpha 0.6 acrescenta categorias, orçamento por despesa, vínculo com fornecedor, parcelamento reconciliado, baixa parcial, vencimentos/atrasos, CSV financeiro, prazos, responsáveis e prioridades de tarefas e três modelos de checklist. Sem movimentação financeira. Parcelas já cadastradas não podem ser substituídas; comprovantes, dependências, contratos e alertas enviados continuam pendentes.

## Escopo final (backlog)
Fornecedores, propostas, contratos, parcelas, pagamentos e comprovantes; categorias; comparativo orçado/contratado/pago; cronograma, responsáveis, dependências; alertas; simulador de buffet por faixa etária e mínimos; exportação.

## Entidades e fronteiras
Budget, category, expense, installment, vendor, contract, task, attachment.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Valores monetários inteiros e regras explícitas; parcelas conciliam; acesso restrito a documentos; tarefa só muda por ação autorizada; exportação corresponde aos dados registrados.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.
