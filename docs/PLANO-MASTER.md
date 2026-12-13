# Celebra360 — Plano Master de Produto e Engenharia

Versão de planejamento 0.6 · 13/12/2026 · foco inicial: festas de 15 anos no Brasil.

## 1. Objetivo e posicionamento

Um ambiente único para criar convites e microsites, convidar famílias, gerir confirmação e acompanhantes, organizar fornecedores/mesas/orçamento, receber pessoas, captar fotos e vídeos, interagir ao vivo e preservar lembranças. Depois, ampliar para casamentos, aniversários, formaturas, eventos corporativos e profissionais. A promessa de produto deve ser validada com pilotos; não alegar ser superior nem equivalente a todos os concorrentes antes de provas.

Personas: responsável pela festa; debutante e familiares; convidado sem necessidade de conta; recepcionista; cerimonialista; fotógrafo; DJ; agência/fornecedor; administrador da plataforma. Jornada: criar → personalizar → importar → convidar → confirmar → organizar → recepcionar → interagir → moderar → exportar/arquivar.

## 2. Escopo de funcionalidades

| Módulo | Experiência e entregáveis de produção |
|---|---|
| 1. Identidade e organizações | Conta, recuperação, sessão, organização/evento, convites de equipe, papéis, permissões, MFA, auditoria, portabilidade |
| 2. Eventos e site | Tipo, data e fuso IANA, local/mapa, contagem regressiva, traje, história, programação, FAQ, galeria, calendário, publicação versionada, SEO quando pública e privacidade quando restrita |
| 3. Convites e design | Templates autorais, editor drag-and-drop, seções, tipografia, cores, fotos, envelope/animação, trilha licenciada, vídeo, capa, monograma, preview responsivo, personalização nominal, links e QR; exportar PNG/PDF |
| 4. Convidados e RSVP | Importar CSV/XLSX, grupos/pessoas, crianças/adultos, acompanhante autorizado, confirmação parcial/nominal, perguntas, escolhas de refeição, prazo, histórico, status, busca, relatórios/CSV e revogação |
| 5. Comunicação | Texto e link compartilháveis, mensagens por segmento, lembretes, e-mail e WhatsApp oficial autorizado, opt-out, histórico, falhas e reenvio idempotente |
| 6. Planejamento | Cronograma e checklist, orçamento, categorias, parcelas, pagamento, fornecedores/contratos, buffet/quantidades, painel de pendências e relatórios |
| 7. Mesas e recepção | Planta, capacidade/assentos, drag-and-drop e alternativa acessível, mapa individual, ingresso QR, leitura rápida, entradas por pessoa, busca, múltiplas portas, fila offline e reconciliação |
| 8. Câmera e álbum | QR específico para mesa, captura móvel, upload múltiplo/retomável, fotos/HEIC/vídeos, original protegido, derivados, filtros, molduras, câmera surpresa, revelação, álbuns, reações e comentários moderados, denúncia, quota, pausa/revogação, ZIP, backup autorizado e expiração |
| 9. Telão | Projeção responsiva sem painel administrativo, slideshow, mosaico, QR, mensagens aprovadas, controle remoto, transições, filtros e fail-safe de desconexão |
| 10. Jogos e DJ | Missões fotográficas, bingo, caça ao tesouro, quiz, enquetes, adivinhações, times, pontos, pódio, certificados, regras adequadas à idade, pedidos de música, fila e aprovação pelo DJ, playlists autorizadas |
| 11. Presentes e homenagens | Lista e reserva sem duplicidade, links, Pix direto, recados, mural, mensagens aprovadas, agradecimento, registro e privacidade |
| 12. Memórias | Download individual, exportação íntegra em lote, arquivo pós-evento, retrospectivas, fotolivro, retenção e exclusão verificáveis |
| 13. Planos e billing | Free e upgrades, entitlements versionados no servidor, quotas, checkout sandbox, pagamentos/webhooks idempotentes, invoices, reembolso, estorno, downgrade não destrutivo, custos e conciliação |
| 14. IA | Assistência de texto/design/planejamento, sugestões de missões, organização de mídia e retrospectiva, revisão humana, opt-in, limites, fallback e avaliação de segurança |
| 15. Profissionais | Multiempresa, múltiplos eventos/clientes, equipe, CRM de eventos, marca branca, domínio, API/webhook, papéis e métricas por cliente |
| 16. Administração e operação | Suporte, moderação, auditoria, abuse reports, monitoramento, quotas, backups, incidentes, solicitações LGPD, acessibilidade, métricas de ativação e receita |

O roteiro `EXECUCAO-PRODUCAO.md` organiza o restante por marcos verificáveis. O mapa técnico usa 17 SPECs ao separar check-in e seating. A [matriz de paridade](MATRIZ-PARIDADE.md) detalha funcionalidades atômicas, inclusive lacunas. Os [20 serviços pesquisados](REFERENCIAS-COMPETITIVAS.md) são referências, não prova de disponibilidade comercial atual nem autorização de cópia de ativos.

## 3. Comercial

Preços de hipótese: Free R$0 (1 GB/30 dias); Essencial R$39,90/evento (5 GB/90 dias); Completo R$89,90/evento (15 GB/180 dias); Luxo R$149,90/evento (30 GB/365 dias); Professional R$149,90/mês com franquia a validar; Enterprise sob contrato. Consulte `PLANOS.md`. Definir quotas por consumo e custo real; não bloquear segurança, direitos LGPD e RSVP básico. Sem venda ou ativação automática de gastos. A alpha tem limites físicos menores e seleção de planos simulada, não comercial.

Modelo de custos: receita líquida menos pagamento, armazenamento, egress, transcodificação, IA, mensagens, antifraude, suporte e impostos variáveis. Medir custo por evento e por participante ativo, cenários base/pico/perda, taxa de upgrade, CAC, margem, churn B2B e incidentes antes de fixar preços. Monetização adicional: capacidade/prazo, domínio, personalização e serviço profissional, opcionais transparentes. Pix de presente direto ao responsável, sujeito a desenho jurídico e integração aprovada.

## 4. Arquitetura, contratos e operação

Alpha: Python + SQLite + HTML/CSS/JS, Pillow e qrcode, servidor loopback, um evento, dados de demonstração, polling do telão, sem APIs externas pagas. Candidato de produção: frontend React/TypeScript, backend modular, banco PostgreSQL com tenancy/RLS, storage privado com signed URLs, worker e fila para mídia, realtime, eventos internos idempotentes, auth com sessão segura e MFA, billing isolado, trilhas de auditoria, telemetria, backups. Validar stack e custo em ADR antes da migração. Ver `CONTRATOS.md` e `SEGURANCA.md`.

Fronteiras: eventos/identidade → convites e convidados → planejamento/check-in/billing → mídia privada → live/jogos → presentes/memórias → IA e profissional. Sem dependências cíclicas. Entidades isoladas por tenant/evento; integridade por FK, transações, concorrência, versionamento e autorização. Observabilidade redigida; nunca incluir contatos, links secretos ou fotos em logs. Dados de menores por padrão restritos; não implementar biometria ou reconhecimento facial sem decisão específica e avaliação jurídica.

## 5. Sequência de entrega

| Fase | Resultado verificável |
|---|---|
| Alpha 0.1–0.6 | Validação local de domínio, convites, gestão, check-in, interações e mídia; preservação da baseline e CI proposta |
| 1 — Fundação comercial | Auth, tenants, RLS, migrations, staging, testes cross-tenant, ADRs e secrets |
| 2 — Núcleo vendável | Editor e site, RSVP por pessoa, publicação e quotas, checkout sandbox, cobrança reconciliada |
| 3 — Organização e recepção | Finanças, fornecedor, mesas/planta, entrada individual, dispositivos, fila offline e comunicação autorizada |
| 4 — Mídia resiliente | Upload direto/retomável, processamento, quarentena, vídeo, acesso granular, moderação, retenção e recuperação |
| 5 — Experiência ao vivo | Telão independente, controle remoto, realtime, jogos/quiz/DJ e presentes |
| 6 — Retenção e B2B | Memórias, IA opt-in, profissionais, administração e operação |
| 7 — Piloto e lançamento | E2E, acessibilidade, carga, AppSec, revisão jurídica, custo, recuperação, aprovação, deploy e rollback |

Cada fatia deve ter ID da matriz, regra/invariante, critérios de aceite, teste, implementação, revisão e atualização de docs. Não prometer data sem estimativa de capacidade real da equipe. Não pular fundação de segurança por pressão de release.

## 6. Qualidade, gates e métricas

Metas de produto a medir, não resultados: LCP p75 até 2,5 s, INP p75 até 200 ms, CLS p75 até 0,1; convite simples em até 3 min, RSVP até 20 s; check-in online p95 até 1 s, atualização do telão p95 até 3 s. Cenário inicial de carga: 500 participantes, 10 recepções e 5.000 uploads. Testar falhas, baixa conexão, teclado, contraste WCAG 2.2 AA como meta, iOS/Android/desktop, navegadores e WhatsApp in-app, concorrência, backups e restauração. Nenhuma falha crítica conhecida e nenhuma violação de isolamento nos testes antes de piloto. SLA 99,9% é meta, não garantia.

Gate G0 escopo; G1 código/testes; G2 integração e concorrência; G3 UX e acessibilidade; G4 AppSec/LGPD; G5 carga/recuperação/custos; G6 produção e rollback. Revisão independente em auth, pagamentos, mídia e multitenancy. Ver `BACKLOG.md`, `EVIDENCIAS.md` e `DEPLOY-GIT.md`.

## 7. Estratégia competitiva e go-to-market

Comparar fluxos com tarefas reproduzíveis (tempo, erros, passos, acessibilidade, preço total, qualidade da memória e privacidade). Referências atuais do produto são o levantamento de 20 plataformas documentado. Validar recursos/plano/licenças diretamente antes de material publicitário. Posicionamento inicial: festa de 15 anos com organização e experiência integrada, plano Free útil, UX móvel em português e exportação de memórias. Fazer piloto com responsáveis autorizados depois dos gates; entrevistas, funil de ativação, feedback de convidados e profissionais. Landing pages autorais, conteúdo, indicação de parceiros e CRM com consentimento/opt-out. Nada de campanhas pagas, scraping privado ou envio sem aprovação.

## 8. Estado desta entrega

Alpha local 0.6: 48 testes HTTP aprovados; teste integrado de browser bloqueado no ambiente. Não há paridade total, conta multiempresa, infraestrutura pública, checkout, IA conectada, domínio nem deploy. A matriz marca o que existe, o que é parcial e o que falta. Repositório remoto ainda não recebeu push; usar procedimento Git após autorização de escrita. Preços, stack de produção, nome/marca, provedor, SLA e prazo ainda precisam de validação.
