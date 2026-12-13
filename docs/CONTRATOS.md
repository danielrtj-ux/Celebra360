# Contratos técnicos v0.5

## API implementada local (JSON)

Base `http://127.0.0.1:8765`. Mutations com `Origin` de mesma origem. Cookie HTTP-only local. GET protegido por sessão, exceto convite por token e arquivos estáticos. HTTP 400 validação, 401 sessão, 403 origem/host, 404 inexistente, 409 conflito, 413 tamanho, 415 formato.

| Método e rota | Entrada | Efeito |
|---|---|---|
| POST /api/login | password | Cookie de sessão local |
| POST /api/logout | {} | Limpa cookie |
| GET /api/state | — | Evento, convidados, mesas, despesas, tarefas, mídias |
| PUT /api/event | title,date,time,venue,message,budget (centavos),theme | Edição de evento |
| POST /api/guests | name,group,limit (1–50) | Cria convite com token aleatório |
| GET /api/invite/:token | — | Evento e somente o convite autorizado |
| POST /api/invite/:token | status,count | Confirma/recusa até limite; não altera após check-in |
| POST /api/tables | name,capacity | Cria mesa |
| POST /api/seat | id,table_id (vazio remove) | Reserva capacidade atomicamente |
| POST /api/checkin | id | Registra entrada de convite confirmado, impede repetição |
| POST /api/expenses | name,cents,paid | Registra despesa |
| POST /api/tasks | name | Adiciona tarefa |
| PUT /api/task | id,done | Atualiza checklist |
| POST /api/invite/:token/media | data (data URL JPEG/PNG) | Salva foto pendente de moderação |
| GET /api/invite/:token/gallery | — | Lista somente aprovadas |
| GET /api/invite/:token/media/:id | — | Retorna somente foto aprovada |
| GET /media/:id | — | Foto para administrador |
| POST /api/moderate | id,status | Aprova/oculta foto |

## Rotas adicionais da alpha 0.2–0.3

| Método e rota | Entrada | Efeito |
|---|---|---|
| PUT /api/design | monogram,subtitle,dress,schedule,parking,story,layout,accent | Personalização do convite |
| GET /api/invite/:token/experience | — | Seções, mesa e interações autorizadas |
| GET /api/invite/:token/ticket | — | QR somente para confirmado |
| POST /api/qr-checkin | code | Registra entrada de grupo, rejeita duplicidade |
| POST /api/demo-plan | plan | Simula direitos, sem pagamento |
| POST /api/polls; POST /api/poll-close | question,options; id | Enquete e encerramento |
| POST /api/invite/:token/vote | id,option | Voto único |
| POST /api/missions | title | Missão fotográfica |
| POST /api/invite/:token/media | data, mission_id opcional | Envio para moderação |
| POST /api/invite/:token/song; POST /api/song-status | title,artist; id,status | Pedido de música e aprovação |
| POST /api/invite/:token/message; POST /api/message-status | text; id,status | Mural moderado |
| POST /api/gifts; POST /api/invite/:token/reserve | name; id,reserve | Reserva e cancelamento exclusivo |
| POST /api/vendors | name,category,contact,notes | Cadastro privado |
| POST /api/guest-import | rows: [{name,group,limit}] | Lote atômico (1–500), ignora repetição exata normalizada |
| PUT /api/rsvp-settings | deadline,open | Prazo em UTC-04 e abertura |
| POST /api/rsvp-questions | prompt,required | Perguntas (máx. 10) |
| POST /api/invite/:token | status,count,answers opcional | Validação de prazo, quantidade, respostas e privacidade |
| GET /api/invite/:token/calendar | — | Download ICS, sem token no conteúdo |
| GET /api/album-link | — | QR e link administrativo de upload |
| GET /api/album-access/:token | — | Título e estado de envio; sem galeria nem convidados |
| POST /api/album-access/:token | data | Foto pendente de aprovação |
| PUT /api/album-settings | open | Pausa/reabre todos os uploads |
| POST /api/album-rotate | {} | Revoga token do QR anterior |
| GET /api/album.zip | — | ZIP dos originais aprovados, somente admin |

Todas as rotas administrativas exigem sessão. Rotas de convidado e álbum usam tokens distintos e ações específicas. A galeria serve derivados sem EXIF; o administrador obtém o original. A alpha segue local e não é contrato comercial.

## Rotas adicionais da alpha 0.4–0.5

| Método e rota | Entrada | Efeito |
|---|---|---|
| PUT /api/site-sections | category,menu,travel,faq,tributes | Salva seções no rascunho |
| POST /api/publish | {} | Snapshot do evento e design público; retorna id; sem mudanças retorna mesma versão |
| POST /api/publish-restore | id | Restaura rascunho, preserva orçamento e versão publicada |
| POST /api/invite-rotate | id | Revoga token e todos os códigos de entrada do convite, preserva resposta e chegada |
| POST /api/invite/:token | status,count,answers,members (opcional, lista de nomes) | Se nomes fornecidos, um por pessoa confirmada; bloqueia alteração após qualquer chegada |
| GET /api/invite/:token/ticket | — | kind=group: code/qr/count; kind=individual: members com nome, QR e código, sem QR de grupo |
| POST /api/qr-checkin | code | C360: grupo legado; C360M: pessoa; nunca aceita código de grupo quando há integrantes nominais |
| POST /api/member-checkin | id | Check-in nominal manual; transação impede repetição |
| POST /api/invite/:token/reaction | id,liked | Curtida idempotente somente em foto aprovada, por convite confirmado |
| POST /api/invite/:token/report | id,reason (privacy/inappropriate/other) | Denúncia única de foto aprovada, por convite válido mesmo pendente |
| POST /api/report-resolve | id,hide | Revisão admin; opcionalmente retira a foto da galeria |
| GET /api/event-report | — | Indicadores agregados, sem nomes/token de convidados |
| GET /api/memories.zip | — | HTML offline e derivados aprovados sem EXIF, recados escapados; acesso administrativo |

`/api/state` inclui `publication`, `media_reports` e lista nominal/checked_count em convidados (sem códigos individuais). A versão publicada é a fonte do site, design e calendário do convidado. RSVP, mídia, orçamento e interações permanecem dados operacionais atuais. O RSVP antigo continua válido sem nomes em convites legados; não se pode omitir os nomes em nova confirmação de grupo já nominal.

## Alpha 0.6 — planejamento financeiro e tarefas

| Rota autenticada | Dados | Regra |
|---|---|---|
| GET /api/planning | — | Despesas, parcelas, categorias, tarefas e totais, com data de referência local |
| PUT /api/expense-details | id, category, planned_cents, vendor_id opcional, installments opcional | Valores em centavos; fornecedor existente; soma das parcelas igual à despesa; até 60 parcelas; proíbe substituir plano já cadastrado ou parcelar despesa quitada |
| PUT /api/installment | id, paid booleano | Atualiza parcela e quitação da despesa em uma transação; repetição do mesmo estado não duplica valor |
| PUT /api/expense-payment | id, paid booleano | Atualiza despesa sem parcelas; rejeita bypass de parcelamento |
| PUT /api/task-details | id, due, owner, priority | Prazo ISO ou vazio; prioridade low/normal/high |
| POST /api/checklist-template | kind | quinceanera, birthday, wedding; cria tarefas ausentes sem sobrescrever as existentes |
| GET /api/planning.csv | — | CSV administrativo, uma linha por parcela ou despesa avulsa, em centavos; conteúdo textual protegido contra fórmulas |

`/api/state` acrescenta `planning`; `/api/event-report` calcula total pago a partir das parcelas quando existem, preservando o comportamento antigo para despesas à vista. Despesa sem detalhe assume inicialmente orçado igual a contratado. Atrasado significa parcela/tarefa não concluída com data anterior ao dia local; despesas sem vencimento são totalizadas separadamente. Nenhuma rota efetua pagamento, envia alerta externo ou comprova transação bancária. Todas usam a sessão local do organizador, nunca o link de convidado.

## Invariantes e contratos futuros

- Tenant e evento resolvidos de sessão/credencial de recurso, nunca do corpo fornecido sem autorização. Todas as tabelas de domínio vinculadas ao tenant/evento; FKs compostas para evitar referências cruzadas. RLS deny-by-default e testes com dois tenants.
- Uma pessoa = um guest_person; convite = agrupamento autorizado. Respostas versionadas por pessoa, check-ins idempotentes por ticket, assentos exclusivos por evento. Sem entrada duplicada no modo conectado; modo offline exige reconciliação.
- Dados financeiros em centavos inteiros e moeda; valores definidos pelo servidor, estado de pagamentos confirmado por integração assinada. Idempotency key, outbox e unicidade nos eventos externos.
- Storage privado, uploads diretos por URL temporária com reserva de quota, confirmação de tamanho/hash e tipo real; quarentena antes de gerar versões sanitizadas; somente aprovado em galeria/telão. Nenhum original público.
- Estados de mídia: reserved → uploaded → quarantined → scanned → pending_review → approved/rejected → archived/deleted. Versões compartilhadas sem metadados GPS; original restrito ao responsável autorizado.
- Eventos internos versionados (ex.: `guest.rsvp.updated.v1`, `checkin.recorded.v1`, `media.approved.v1`, `billing.entitlement.changed.v1`), com id, tenant_id, event_id, timestamp e referência mínima. Deduplicação e sem PII desnecessária.
- API pública de produção versionada `/v1`, contratos OpenAPI gerados a partir de schemas validados, paginação, idempotência, limites, tratamento de erros, autorização de cada rota e assinatura de webhooks. Não confundir a API da alpha com essa API futura.

## Modelo relacional proposto (produção)

`organizations` 1:N `memberships` / `events`; `events` 1:N `invitations`, `guest_groups`, `guest_persons`, `rsvp_responses`, `tables`, `seat_assignments`, `tickets`, `checkin_events`, `expenses`, `tasks`, `vendors`, `media_assets`, `game_sessions`, `gift_lists`, `guestbook_entries`. `plans` 1:N `plan_versions`, `entitlements`; `orders`, `subscriptions`, `payment_events`, `usage_records`, `quota_reservations` vinculados ao tenant/evento. `media_assets` 1:N `media_derivatives`, `moderation_reviews`; `audit_logs` append-only, acesso mínimo. O schema físico final depende da aprovação e modelagem com migrations reversíveis. A alpha utiliza o schema SQLite de `server.py`, não essas tabelas ainda.
