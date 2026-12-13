# SPEC-guests — Convidados e RSVP

Versão 0.5 · proposta de especificação · 13/12/2026

## Objetivo
Concentrar lista, famílias, respostas e quantidades para o buffet.

## Estado observado da alpha
Convites por grupo e limite, token individual do convite, busca, RSVP, importação em lote atômica, perguntas com respostas privadas, prazo/pausa e CSV na interface. Não há pessoas individualizadas por acompanhante.

## Escopo final (backlog)
Importação CSV/XLSX; deduplicação; nomes por pessoa; adultos/crianças/adolescentes; respostas individuais/parciais; alteração e prazo; acompanhante aprovado; formulários; alimentação e alergias com acesso restrito; histórico; relatórios e exportações; confirmação sem cadastro.

## Entidades e fronteiras
Guest group, guest person, invitation, token, response, question, answer, restrictions.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
Nunca exceder autorização; atualizações atômicas, inclusive simultâneas; total calculado por pessoa e não por resposta; prazo e revogação respeitados; exportação concilia com lista; nenhuma resposta revela outro convidado.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.

## Delta verificado da alpha 0.5
Nomes opcionais por pessoa confirmada, isolados por convite; revogação de token e códigos, contagem nominal e bloqueio de alteração após chegada. Veja evidências e critérios não atendidos na matriz.
