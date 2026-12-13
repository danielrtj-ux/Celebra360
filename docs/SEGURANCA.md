# Revisão de segurança — alpha local

## Gate: BLOCKED para produção

Controles observados: servidor vinculado a 127.0.0.1; host e origem restritos, cookie HttpOnly/SameSite, validação de entradas, queries parametrizadas, tokens aleatórios, limite de upload e armazenamento, aprovação explícita antes de exibir mídia, CSP e no-referrer, sem logs de URLs/PII, proteção simples de CSV, transação de capacidade/check-in. Testes HTTP verificam controles selecionados, não cobertura total.

## Bloqueios materiais

| Severidade de produção | Lacuna | Correção antes de lançar |
|---|---|---|
| Crítica | Um evento e um segredo/sessão de administrador local, sem multiempresa/RLS, sem rotação/revogação individual persistente | Auth real, sessões por usuário, MFA, RBAC, RLS, testes cross-tenant, segredos em cofre |
| Alta | Token de convite não expira/revoga e permite acesso à galeria aprovada do mesmo evento | Token granular com expiração/revogação, controle de janela, autorização de cada recurso |
| Alta | Upload decodifica JPEG/PNG, limita pixels e remove EXIF dos derivados públicos locais; falta quarentena isolada, scanner de malware, análise de conteúdo e recuperação | Pipeline de quarentena, scanner, limite de pixels, sanitização e derivados privados; teste adversarial |
| Alta | SQLite e mídia local sem plano de backup criptografado e restauração, sem HA | Banco/storage comerciais privados e recuperação ensaiada |
| Alta | Não há rate limit, proteção contra abuso volumétrico, fila, auditoria de segurança ou TLS | Gateway TLS, rate limit, quotas atômicas, logs redigidos e monitoramento |
| Alta | Política LGPD e proteção de menores não implementadas (retenção, exclusão, supervisão e acesso) | Revisão jurídica, fluxos verificáveis de consentimento/base legal, moderação, portabilidade e descarte |
| Média | Check-in QR por grupo com teste concorrente local; sem entrada individual, reconciliação offline ou teste de carga | Ingressos individuais, idempotência, testes de concorrência e offline |
| Média | Planos simulados com gating local; nenhum checkout ou provedor | Implementar billing sandbox, webhook assinado e conciliação antes de vendas |

Não exponha a alpha à internet, não use dados reais, não use fotos de menores e não apresente o convite local como evento público. Sem deploy, sem integração com contas, sem despesas.

Alpha 0.3 acrescenta QR de álbum somente para envio, revogação do QR, pausa de uploads e perguntas privadas por convite. Os originais permanecem no armazenamento local administrativo; os derivados são gerados sob demanda. Ainda não há isolamento de worker, rate limit, avaliação independente, expiração geral de tokens nem proteção comercial multitenant.
