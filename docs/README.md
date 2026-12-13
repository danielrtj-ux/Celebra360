# Plano de engenharia — Celebra360

**Estado:** alpha local 0.5 + proposta técnica. A aprovação do plano master permite iniciar o trabalho; as especificações abaixo são propostas versionáveis, não uma certificação de produção.

## Contrato da entrega

- Objetivo: provar o fluxo do evento, convite, RSVP, planejamento, recepção e álbum moderado com persistência local.
- Artefato: novo projeto independente; não altera Xavier, Machadão, contas ou repositórios existentes.
- Escopo agora: um evento de demonstração, um papel administrativo, URLs locais, fotos JPEG/PNG até 5 MB e 100 MB por instalação, telão por consulta periódica. Sem cobrança, sem serviço externo, sem comunicação automatizada.
- Escopo final: os 16 módulos do plano master, com lançamento inicialmente para debutantes e expansão por tipo de evento.
- Evidência exigida: testes HTTP com banco temporário, validação de JavaScript, teste de navegador e auditoria de segurança. Gates de produção continuam bloqueados.
- Reversão: remover apenas o diretório de teste, preservando ou exportando a pasta `data/` se necessário. Nenhuma alteração remota.

## Mapa de capacidades e dependências

| ID estável | Responsabilidade | Dependências | Estado alpha |
|---|---|---|---|
| identity | Usuário, organização, autorização | — | Sessão local de um administrador |
| events | Evento, site, configuração | identity | Um evento editável, categorias e publicação versionada |
| invitations | Editor, identidade, publicação | events | 3 temas, layouts, seções e versões |
| guests | Lista, famílias e RSVP | events | Cadastro, lote, token, confirmação, perguntas, prazo, nomes, rotação de link e exportação |
| billing | Planos, direitos, pagamentos e quotas | identity, events | Catálogo e direitos simulados |
| communication | Mensagens, lembretes e entregas | guests, billing | Copiar link local |
| planning | Orçamento, fornecedores, contratos e tarefas | events | Despesas, fornecedores e checklist |
| seating | Lugares e planta do salão | guests | Mesa e capacidade |
| checkin | Entradas e recepção | guests, seating | QR e registro manual por pessoa ou grupo legado |
| media | Captura, upload, álbuns e moderação | guests, billing | Fotos locais moderadas, QR de envio, derivados, curtidas e denúncias |
| live | Exibição aprovada e controle remoto | media | Slideshow local e mensagens |
| entertainment | Missões, jogos, quizzes, DJ | live, guests | Enquetes, missões e pedidos de música |
| gifts | Presentes, recados e homenagens | events, guests | Reservas e mural moderado |
| memories | Arquivo, exportações, retrospectivas | media, gifts | Download individual, ZIP, HTML offline e relatório |
| ai | Assistência controlada | invitations, planning, media, entertainment | Planejado |
| professionals | Multiempresa, equipe, CRM, API | identity, billing, checkin, planning | Planejado |
| administration | Suporte, moderação, operações, telemetria | identity, billing, media | Planejado |

Os IDs detalham as 16 áreas do plano inicial: identidade e billing são fundações explícitas; DJ foi agrupado com entretenimento e o backoffice está em administração. Não há dependência circular.

## Ordem de implementação

1. Fundação de produção: identidade, events, contratos de domínio, RLS, migrations e testes de isolamento.
2. Convite + RSVP + billing/entitlements: primeiro fluxo vendável, sempre com plano Free real.
3. Planejamento, mesas, check-in e comunicação autorizada.
4. Media (quarentena, moderação, acesso e quotas) antes de live; experiência de câmera e upload retomável.
5. Entretenimento, DJ, presentes e recordações.
6. IA com limites determinísticos; professional e administração completa.
7. Auditoria, piloto controlado, recuperação, testes de capacidade e lançamento.

## Escopo técnico

A alpha deliberadamente usa Python, SQLite, HTML, CSS, JavaScript, Pillow e qrcode para rodar localmente sem contratar serviços. Não é a stack final do plano. Produção: React/TypeScript/Next.js ou alternativa validada, PostgreSQL, storage privado S3 compatível, filas, worker de mídia, API modular e CI/CD. Nenhum provedor ou versão foi contratado/validado nesta entrega.

## Aprovação e regras

Sempre: validar entrada no servidor, aplicar autorização, manter migrations/testes e preservar o contrato; evidência de testes antes de concluir.
Consultar/aprovar: alteração de escopo, stack e quotas comerciais; migrações destrutivas, fornecedores pagos, deploy externo, uso de dados reais, campanhas ou pagamentos.
Nunca: segredo no código, acesso cruzado entre tenants, dados de menores públicos por padrão, dados privados em logs, bypass de moderação, cobrança simulada tratada como real.

## Arquivos

- `SPEC-*.md`: especificações por módulo; os critérios propostos devem ser refinados/aprovados antes de implementação produtiva.
- `PLANOS.md`: direitos e custos comerciais, ainda não validados.
- `CONTRATOS.md`: fronteiras, invariantes e modelo de dados de produção.
- `BACKLOG.md`: fases e gates verificáveis.
- `DESIGN.md`: direção visual.
- `SEGURANCA.md`: bloqueios de produção e controles.
- `EVIDENCIAS.md`: resultados observados nesta entrega.

- `PLANO-MASTER.md`: visão consolidada do produto e arquitetura.
- `PARIDADE.json` / `MATRIZ-PARIDADE.md`: requisitos rastreados e evidência delimitada.
- `DEPLOY-GIT.md`: CI, importação Git e gates de publicação.

- `EXECUCAO-PRODUCAO.md`: fatias de entrega e condições de aceite, do estado atual até o lançamento.
