# Contratos técnicos v0.1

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
