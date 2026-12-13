# Revisão de segurança — alpha local

## Gate: BLOCKED para produção

Controles observados: servidor vinculado a 127.0.0.1; host e origem restritos, cookie HttpOnly/SameSite, validação de entradas, queries parametrizadas, tokens aleatórios, limite de upload e armazenamento, aprovação explícita antes de exibir mídia, CSP e no-referrer, sem logs de URLs/PII, proteção simples de CSV, transação de capacidade/check-in. Testes HTTP verificam controles selecionados, não cobertura total.

## Bloqueios materiais

| Severidade de produção | Lacuna | Correção antes de lançar |
|---|---|---|
| Crítica | Um evento e um segredo/sessão de administrador local, sem multiempresa/RLS, sem rotação/revogação individual persistente | Auth real, sessões por usuário, MFA, RBAC, RLS, testes cross-tenant, segredos em cofre |
| Alta | Token de convite é revogável localmente, mas não expira e permite acesso à galeria aprovada do mesmo evento | Token granular com expiração/revogação, controle de janela, autorização de cada recurso |
| Alta | Upload decodifica JPEG/PNG, limita pixels e remove EXIF dos derivados públicos locais; falta quarentena isolada, scanner de malware, análise de conteúdo e recuperação | Pipeline de quarentena, scanner, limite de pixels, sanitização e derivados privados; teste adversarial |
| Alta | SQLite e mídia local sem plano de backup criptografado e restauração, sem HA | Banco/storage comerciais privados e recuperação ensaiada |
| Alta | Não há rate limit, proteção contra abuso volumétrico, fila, auditoria de segurança ou TLS | Gateway TLS, rate limit, quotas atômicas, logs redigidos e monitoramento |
| Alta | Política LGPD e proteção de menores não implementadas (retenção, exclusão, supervisão e acesso) | Revisão jurídica, fluxos verificáveis de consentimento/base legal, moderação, portabilidade e descarte |
| Média | Check-in individual e por grupo legado com teste concorrente local; sem reconciliação offline, autorização por recepcionista ou teste de carga | Ingressos individuais, idempotência, testes de concorrência e offline |
| Média | Planos simulados com gating local; nenhum checkout ou provedor | Implementar billing sandbox, webhook assinado e conciliação antes de vendas |

Não exponha a alpha à internet, não use dados reais, não use fotos de menores e não apresente o convite local como evento público. Sem deploy, sem integração com contas, sem despesas.

Alpha 0.3 acrescenta QR de álbum somente para envio, revogação do QR, pausa de uploads e perguntas privadas por convite. Os originais permanecem no armazenamento local administrativo; os derivados são gerados sob demanda. Ainda não há isolamento de worker, rate limit, avaliação independente, expiração geral de tokens nem proteção comercial multitenant.

Alpha 0.5 acrescenta publicação congelada após primeira versão, rotação de tokens e códigos, entrada individual, curtidas e denúncias privadas, exportação sanitizada de recordações e relatório agregado. Risco residual: primeiro modo legado expõe as alterações salvas ao convite; o controle de versões só começa após primeira publicação. Links individuais ainda funcionam como credenciais portadoras, e todas as fotos aprovadas ficam disponíveis a qualquer titular de convite válido. Exportações contêm imagens/recados que podem identificar pessoas e devem permanecer privadas. Não há expiração, política de autorização comercial, teste de abuso de volume, revisão independente ou validação jurídica. Gate de produção permanece BLOCKED.

## Alpha 0.6 — revisão delimitada

Rotas novas de planejamento são administrativas, herdam validação de Host/Origin e sessão, usam SQL parametrizado, limites de valores e transações SQLite. O convidado não recebe dados financeiros/tarefas. O CSV neutraliza fórmulas nos campos textuais; os testes exercitam acesso negado, validação, conciliação, concorrência e exportação. Não há integração bancária ou autorização de cobrança. Ainda faltam histórico auditável de pagamentos, perfis de equipe, segregação de tenants, anexos privados, revisão independente e E2E. A contabilização é declaração manual do organizador, não confirmação financeira externa. Gate comercial permanece BLOCKED.
