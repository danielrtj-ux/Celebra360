# Backlog de desenvolvimento e gates

A alpha é um protótipo técnico de um evento, não uma publicação. O desenvolvimento produtivo será incremental; os módulos referenciam suas SPECs. Cada tarefa exige teste de falha, implementação mínima e verificação positiva; cada fase preserva funcionalidades anteriores.

| Fase | Fatias de implementação | Verificação | Estado |
|---|---|---|---|
| 0 | Mapa, specs, direção de design, contrato e alpha | Revisar escopo e evidência local | Parcial entregue |
| 1 | Repo independente; decidir stack/host; CI; migrations; identity, events, RBAC/RLS; audit log | Isolamento com 2 tenants, sessão, restauração | Planejado |
| 2 | Brand kit; modelo/template; publicação versionada; editor de seções; convite/RSVP; acessibilidade; importação/exports | E2E de convite/RSVP; regressões de layout e limites | Alpha parcial |
| 3 | billing; entitlements; checkout sandbox; webhook; limites de custo; cobrança idempotente | Teste provedor sandbox, reconciliação e estornos | Planejado |
| 4 | planning; despesas/parcelas; fornecedores; tarefas; buffet; seating/planta; importação e exports | Conciliar orçamento e assentos, concorrência | Alpha parcial |
| 5 | checkin; QR; scanner; dispositivo; fila offline; recepção; comunicação manual e API oficial autorizada | Dois scanners, tickets inválidos e rede instável | Alpha parcial |
| 6 | media; reserva de quota; upload direto; scanner de arquivo; sanitização; moderação; álbum; ZIP/retention; câmera PWA | Segurança de mídia, 5.000 uploads em carga, teste Android/iOS | Alpha parcial |
| 7 | live; canal tempo real; modo offline; controle remoto; entretenimento; DJ | Carga, latência, conteúdo aprovado e falhas | Alpha parcial (telão, enquetes, missões, DJ) |
| 8 | gifts; homenagens; memories; exportação integral; retrospectiva, livros | Concorrência, manifestos, privacidade e licenças | Alpha parcial: reservas, mural, HTML offline e relatório |
| 9 | ai; limites e avaliação, revisão humana e fallback | Custo, injeção, isolamento, relevância | Planejado |
| 10 | professionals; administration; integração de parceiros; API, suporte e white label | Multiempresa, privilégio mínimo, operações | Planejado |
| 11 | Piloto autorizado, observabilidade, backup/restore, incidentes, performance, segurança e requisitos legais | Gate de produção, rollout e rollback | Bloqueado |

## Critérios de sucesso (metas, não resultados)

- Convite LCP p75 ≤2,5s, INP p75 ≤200ms e CLS p75 ≤0,1; testar em celular e rede limitada.
- Criação simples até 3 min; RSVP até 20 s em teste de usabilidade.
- Check-in online p95 ≤1 s; telão após aprovação p95 ≤3 s; 500 participantes, 10 recepções e 5.000 uploads em teste de carga inicial.
- Disponibilidade alvo 99,9%; zero falhas de isolamento nos testes e zero vulnerabilidades críticas conhecidas abertas antes de lançamento.
- Métricas: ativação, conversão, CAC, receita e margem por evento, retenção profissional, uso de álbum, satisfação e incidentes por evento. Metas comerciais após piloto.

## Gates

G0 escopo aprovado; G1 lint/tipos/testes/build; G2 integração e concorrência; G3 UX/mobile/acessibilidade; G4 AppSec/LGPD; G5 carga, recuperação e custos; G6 revisão de produção, deploy identificado, observabilidade e rollback. Nenhum gate de produção foi liberado nesta alpha.

## Decisões em aberto

Nome e marca (pesquisa de disponibilidade e INPI antes de publicação), stack final, hospedagem comercial, gateway de pagamentos, storage e custos, licenças de mídia, obrigações jurídicas de menores, franquias Free e preço, regras de acesso e retenção, canal de suporte e SLA. Não contratar sem aprovação.

## Alpha 0.3 e rastreabilidade

Baseline 0.1/0.2 preservada, 25 testes HTTP aprovados nesta sessão. A [matriz](MATRIZ-PARIDADE.md) contém o escopo rastreado, a evidência por requisito e as lacunas. O teste integrado no navegador continua bloqueado pelo ambiente. Próxima fundação comercial: ADR de stack, autenticação, tenants e isolamento; não publicar o servidor alpha.

## Alpha 0.4–0.5 e próxima etapa

- Publicação versionada, novas seções, rotação de link/ingresso, curtidas, denúncias, relatório agregado e lembranças HTML.
- RSVP com nomes opcionais e check-in individual: migração aditiva, grupo legado preservado, concorrência e contagem parcial testadas.
- 39 testes HTTP aprovados; 179 requisitos: 38 API, 49 parciais e 92 planejados. Nenhum marco de produção promovido.
- O roteiro [EXECUCAO-PRODUCAO.md](EXECUCAO-PRODUCAO.md) define a execução restante e deve orientar os próximos PRs; a matriz é a lista canônica de requisitos e não pode ser reduzida para facilitar o aceite.

## Alpha 0.6 — planejamento

- Gestão de despesas por categoria e fornecedor, orçamento em centavos, parcelas, vencimento, pagamentos manuais parciais, reconciliação do relatório e exportação CSV.
- Checklist com responsáveis, prazos, prioridades e três modelos idempotentes. Pendentes: dependências entre tarefas, colaboração, alertas automáticos, comprovantes, comparação de contratos, cálculo de buffet e fluxo de caixa por mês.
- 48 testes HTTP passaram; os 179 IDs originais foram preservados. Esta entrega avança parte do marco M7 em modo local sem desbloquear os marcos comerciais M0–M6.
- Próxima fatia local independente proposta: planta/assentos e distribuição revisável, ou comunicação manual personalizada. Prioridade de produção continua M0 (permissão de escrita e CI), M1 (ADR de stack/hospedagem) e M2 (isolamento/auth real), conforme roteiro de produção. Não usar o servidor alpha em produção.
