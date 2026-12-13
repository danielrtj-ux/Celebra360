# Roteiro de conclusão — do alpha ao SaaS comercial

**Estado de partida: Alpha 0.6.** Protótipo local de um evento. Esta é a sequência executável proposta para as funcionalidades não concluídas, não uma afirmação de que estejam implementadas. O escopo canônico completo é `PARIDADE.json` (179 IDs) com critérios e status por item, `PLANO-MASTER.md` e as 17 SPECs. Cada PR seleciona IDs e testa as invariantes. Nenhum ID pode ser retirado sem decisão registrada. Requisitos que já têm teste local devem ganhar teste equivalente na stack final antes de substituir a alpha.

## 1. Contrato de execução e decisões

- Destino exclusivo: `danielrtj-ux/Celebra360`. Não modificar Xavier ou Machadão. Branch curta por fatia, PR revisável, main protegida. CI em cada PR, sem deploy produtivo automático. Primeiro push depende de permissão de escrita; confira novamente o remoto antes de importar.
- A0 coordena decisões e integra os resultados; A1 executa engenharia; A2 custos e analytics; A3 posicionamento e aquisição; A4 evidência e referências; A5 auditoria funcional/AppSec; A6 design. São responsabilidades previstas, não agentes remotamente executados. Usar especialistas distintos onde agreguem valor, sem duplicação de donos.
- Preservar funcionalidades e exportações existentes, preços propostos como hipóteses, privacidade, aprovação de mídia, RSVP gratuito, código original, segregação de eventos e zero gasto não autorizado. Não copiar código, artes, marcas, dados ou ativos proprietários de referências.
- Decisões ainda abertas (ADRs): stack e hospedagem comercial, auth e tenants, storage/worker, gateway e modelo de cobrança, política de retenção, enquadramento jurídico de menores e licenças, custo por evento. A aprovação do desenvolvimento não autoriza gastos, publicação de dados ou alteração de permissões. Validar documentação e versões no momento da escolha.

## 2. Entregas ordenadas

| Marco / dono | Módulos e trabalho de implementação | Critério de aceite e dependência |
|---|---|---|
| M0 Baseline / A1+A5 | Importar histórico, checks, testes reproduzíveis, inventário dos 179 requisitos e matriz de regressão | Clone limpo, suite completa; CI remoto observado, main protegida. Sem deploy. |
| M1 Arquitetura / A1+A4+A5 | ADRs de Next/TS ou alternativa, PostgreSQL, storage S3, fila/worker, runtime, CI e ambientes; modelo relacional, contratos OpenAPI | Spike sem despesas, isolamento, segurança e viabilidade demonstrados; ADR aprovado. M0. |
| M2 Identidade / A1+A5 | IDENTITY: contas, recuperação, MFA, organização, associação/papéis, convites de equipe, revogação de sessão, RLS, auditoria e limites | Dois tenants não acessam dados alheios nem usando identificadores alterados; sessão expirada/revogada negada; migrations e rollback ensaiados. M1. |
| M3 Eventos / A1+A6 | EVENTS: tipos, fuso IANA, slug, seções, publicação imutável, SEO condicional, mapas, localização, agenda, privacidade e multilíngue | Criação, prévia/publicação/reversão, testes de timezone e links, site privado não indexável e sem vazamento. M2. |
| M4 Editor / A1+A6 | INVITATIONS: esquema versionado de layout, templates próprios, drag/drop, teclado, undo/redo, autosave, mídia licenciada, envelope, música/vídeo, exports PNG/PDF/Stories, kit de identidade compartilhado | Fluxo criar/personalizar/publicar/exportar; restauração após falha, precisão visual mobile/desktop, assets com licença e acessibilidade. M3. |
| M5 Convidados / A1+A5 | GUESTS: roster autorizado por pessoa, respostas individuais/por família, categorias e buffet, perguntas, prazo, histórico, importação CSV/XLSX, relatórios e filtros | Total não excede capacidade; concorrência e respostas parciais consistentes; dados de alimentação/contato mínimos e privados; CSV seguro, exports reconciliados. M3. |
| M6 Planos / A1+A2+A5 | BILLING: catálogo versionado, entitlements e quotas no servidor, ledger, pagamentos sandbox, webhooks assinados/idempotentes, estorno, reembolso, downgrade, créditos e custos | Não aceitar preço do cliente; evento duplicado sem cobrança duplicada; reconciliação, limites atômicos, acesso gratuito e segurança preservados. Gateway e gastos precisam de aprovação. M2–M5. |
| M7 Planejamento / A1+A2+A6 | PLANNING + SEATING: orçamento em centavos, categorias/parcelas, contratos, tarefas, cronograma, fornecedores, buffet, planta/arrastar, capacidade e lugares, impressão | Valores e assentos conciliados; distribuição com regras, conflitos de edição tratados; acessibilidade por teclado. M5. |
| M8 Recepção / A1+A5 | CHECKIN: QR por pessoa e janela, dispositivo/papel mínimo, check-in/manual, busca de mesa, múltiplas portas, offline/reconciliação, trilha de exceções | Dois scanners concorrentes, ticket revogado/duplicado/inválido negado; teste offline e conflito posterior; QR não contém PII. M5–M7. |
| M9 Comunicação / A1+A3+A5 | COMMUNICATION: WhatsApp manual, templates segmentados, e-mail e API oficial WhatsApp/SMS só autorizados, agendamento, opt-out, delivery logs e retentativas | Consentimentos, destinatário correto, idempotência, limite de custo e falhas; sem spam nem envio automático sem regra autorizada. M5–M6. |
| M10 Mídia / A1+A5+A6 | MEDIA: upload direto/resumível com quota reservada, processamento isolado de JPEG/PNG/HEIC/vídeo, câmera PWA, filtros, molduras, álbuns, QR por ambiente, moderação, comentários/denúncias, revelação e expiração, Drive opt-in | Quarentena e autenticação; formatos/limites e derivados sanitizados; reconectar sem duplicar; somente aprovadas; original privado; teste de carga com 5.000 uploads e teste Android/iOS. M2–M6. |
| M11 Ao vivo / A1+A6+A5 | LIVE + ENTERTAINMENT: sessão de telão separada, realtime, QR e controles, cache/fallback, missões, bingo, quiz, equipes, votos, DJ/fila, placar, jogos customizados, regras de idade | Participantes simultâneos, votos únicos, retirada de conteúdo imediata, nenhuma exposição de dados internos; tela de emergência; latência alvo e segurança de menores. M8/M10. |
| M12 Presentes / A1+A5 | GIFTS: lista, reservas, links, Pix direto, integração de cartão autorizada, recados, voz/vídeo, aprovação, agradecimento | Reserva concorrente consistente, nenhum dinheiro custodiado sem projeto legal, webhook autêntico quando aplicável; moderação e autorização. M5–M6/M10. |
| M13 Memórias / A1+A6+A5 | MEMORIES: export jobs, originais, manifesto/hash, backup Drive autorizado, fotolivro e livro de mensagens, Stories, retrospectiva, site offline integral, retenção, avisos, exclusão | Exportação conferida/retomável, arquivos privados e expirados, nenhum token em recordação; licenças; restauração e descarte testados. M10–M12. |
| M14 IA / A1+A4+A5+A6 | AI: texto, design, roteiro, mesas, curadoria não biométrica, missões e assistente; roteamento e fallback, quota, opt-in, avaliação e aprovação | Operação sem IA; dados não vazam; testes de injeção, autorização determinística, qualidade e custo; sem publicação/envio/cobrança autônoma. M3–M13. |
| M15 Profissionais / A1+A2+A6+A5 | PROFESSIONALS: multiempresa, carteira de clientes, equipe, domínio/white label, modelos, delegação, API/webhooks e relatórios | Isolamento multiempresa, permissões mínimas, revogação, limites e identidade por tenant. M2–M14. |
| M16 Operação / A1+A2+A5 | ADMINISTRATION: suporte, catálogo/feature flags, quotas, moderação e LGPD, gestão de incidentes, logs, telemetria, backup/restore, métricas de negócio e custos | Sem acesso irrestrito; trilha e minimização; alarmes, restauração, export/exclusão e orçamento verificados. Transversal desde M2, gate final em M16. |
| M17 Piloto e lançamento / A0–A6 | Homologação, acessibilidade, E2E, AppSec, jurídica, custos, piloto autorizado, release, smoke, rollback e suporte | Gates G0–G6 com evidência independente; aprovar host/planos, publicação, operação de dados e orçamento. Nenhum lançamento antes disso. M0–M16. |

## 3. Próximos PRs (ordem de fundação)

1. `chore/repository-ci` — importar a versão Alpha 0.6 e provar CI remoto. Não avançar para deployment do app se a CI ou permissão não estiver aprovada.
2. `docs/adr-production-stack` — comparar provedores e runtime comercial; prova mínima reproduzível e estimativa de custo (sem contratar); decisão de arquitetura. Especificar configuração de staging e contrato de migração.
3. `feat/identity-tenancy` — criar vertical slice de auth + tenant + evento, com migrations e testes de isolamento em banco de teste. Primeiro teste demonstra acesso indevido negado; nenhum dado real.
4. `feat/event-publication-contract` — portar snapshots, versão, token revogável e site privado, depois RSVP nominal e tickets; paridade com os testes atuais. Usar flags para separar funcionalidades incompletas.
5. `feat/media-private-storage` — armazenamento e moderação com quota, segurança, fila e recuperação; só depois disponibilizar telão e mídia remota. O QR de envio não concede leitura de álbum nem acesso administrativo.

Os demais PRs devem ser divididos em fatias independentes por IDs de requisito, seguindo M4–M17; não converter os 17 marcos em uma única alteração. O próximo responsável deve ler a matriz e o delta atual, em vez de reconstruir do zero. A ordem acima mantém segurança e fundação antes de efeitos externos e permite UX/editor ser trabalhado em branch isolada, sem cruzar escrita.

## 4. Critérios de conclusão e evidência

Para cada ID: regra, ator, permissões, entradas, estados, efeitos, falhas, dados persistidos, teste red/green, regressão, UX acessível e referência. Um teste de API local não equivale a feature comercial pronta. Anexar log do comando, versão e commit; distinguir CONFIGURADO, FUNCIONANDO, TESTADO e SEGURO. Aplicar revisão independente quando houver auth, pagamento, menores, mídia, integrações e deploy. Se ambiente bloquear navegador, não promover gate G3. Se não houver credenciais aprovadas, parar apenas a integração externa e concluir o trabalho local independente.

## 5. Produção e custo

Publicação via Git após staging e gate humano. Provedor ainda não escolhido. Não usar GitHub Pages para backend, não usar plano não comercial para SaaS. Precisará de HTTPS, credenciais em cofre, storage privado, banco persistente, migrações não destrutivas, healthcheck, backup/restore, observabilidade, quotas e alertas. Definir release pelo SHA e plano de rollback antes da publicação. A alpha HTTP local não é candidato a hospedagem pública. Nenhuma assinatura ou cobrança foi ativada.

## 6. Matriz e encerramento

`python scripts/check_parity.py` confere os 179 IDs e a existência das provas de API indicadas. A matriz não comprova execução dos testes: rode a suite. As lacunas ficam com estado P ou L até aceite real. Em cada fase, compare também requisitos dos concorrentes com documentação oficial atual, custo total e testes comparativos, preservando o escopo já identificado. O objetivo de superar todos só pode ser declarado com medição reproduzível após o lançamento autorizado.
