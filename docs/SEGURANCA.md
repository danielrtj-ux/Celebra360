# Revisão de segurança — alpha local

## Gate: BLOCKED para produção

Controles observados: servidor vinculado a 127.0.0.1; host e origem restritos, cookie HttpOnly/SameSite, validação de entradas, queries parametrizadas, tokens aleatórios, limite de upload e armazenamento, aprovação explícita antes de exibir mídia, CSP e no-referrer, sem logs de URLs/PII, proteção simples de CSV, transação de capacidade/check-in. Testes HTTP verificam controles selecionados, não cobertura total.

## Bloqueios materiais

| Severidade de produção | Lacuna | Correção antes de lançar |
|---|---|---|
| Crítica | Um evento e um segredo/sessão de administrador local, sem multiempresa/RLS, sem rotação/revogação individual persistente | Auth real, sessões por usuário, MFA, RBAC, RLS, testes cross-tenant, segredos em cofre |
| Alta | Token de convite não expira/revoga e permite acesso à galeria aprovada do mesmo evento | Token granular com expiração/revogação, controle de janela, autorização de cada recurso |
| Alta | Upload verifica assinatura básica JPEG/PNG, não decodificação completa, malware, conteúdo, EXIF/GPS nem bombas de decompression | Pipeline de quarentena, scanner, limite de pixels, sanitização e derivados privados; teste adversarial |
| Alta | SQLite e mídia local sem plano de backup criptografado e restauração, sem HA | Banco/storage comerciais privados e recuperação ensaiada |
| Alta | Não há rate limit, proteção contra abuso volumétrico, fila, auditoria de segurança ou TLS | Gateway TLS, rate limit, quotas atômicas, logs redigidos e monitoramento |
| Alta | Política LGPD e proteção de menores não implementadas (retenção, exclusão, supervisão e acesso) | Revisão jurídica, fluxos verificáveis de consentimento/base legal, moderação, portabilidade e descarte |
| Média | Check-in por grupo, sem QR ou reconciliação offline; teste de carga ausente | Ingressos individuais, idempotência, testes de concorrência e offline |
| Média | Planos apenas ilustrativos; nenhum checkout ou provedor | Implementar billing sandbox, webhook assinado e conciliação antes de vendas |

Não exponha a alpha à internet, não use dados reais, não use fotos de menores e não apresente o convite local como evento público. Sem deploy, sem integração com contas, sem despesas.
