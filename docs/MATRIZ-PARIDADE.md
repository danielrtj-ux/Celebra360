# Matriz de paridade funcional — Celebra360

Escopo consolidado do levantamento anterior de 20 plataformas e do Plano Master. Não é uma auditoria atual de recursos/planos dos concorrentes. Nenhuma paridade integral ou superioridade está certificada.

**179 requisitos rastreados**: 40 com teste de API relacionado, 50 parciais/locais e 89 planejados. Um teste pode sustentar mais de um requisito; não confundir itens com número de testes.

API testada significa comportamento delimitado no servidor de demonstração, não funcionalidade comercial integral. Parcial/local significa trecho de código existente ou fluxo de interface ainda não homologado. Planejado significa não entregue. Toda a alpha está bloqueada para uso real e publicação.

Referências: [benchmark](REFERENCIAS-COMPETITIVAS.md), [Plano Master](PLANO-MASTER.md), [segurança](SEGURANCA.md), [evidências](EVIDENCIAS.md). A coluna de aceite descreve a meta e/ou o limite comprovado, não certificação.

## Identidade e permissões (`identity`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| IDENTITY-001 | Sessão local do organizador | API testada (alpha) | `test_admin_requires_session` — Painel e API administrativa recusam acesso sem sessão. |
| IDENTITY-002 | Cadastro, login individual e recuperação | Planejado | Contas distintas recuperam acesso sem revelar credenciais. |
| IDENTITY-003 | Organizações, múltiplos eventos e isolamento | Planejado | Dois tenants não leem nem alteram dados entre si. |
| IDENTITY-004 | Convite de membros, RBAC, MFA e sessões revogáveis | Planejado | Papéis mínimos e revogação imediata são testados. |
| IDENTITY-005 | Autenticação de convidados sem criar conta | API testada (alpha) | `test_guest_token_rsvp_limit_and_privacy` — Token válido retorna apenas o convite correspondente. |

## Eventos e site (`events`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| EVENTS-001 | Cadastro de evento, data, horário e local | API testada (alpha) | `test_event_persistence` — Alterações permanecem após recarregar. |
| EVENTS-002 | Site exclusivo e responsivo | Parcial/local | `public/app.js` — Convite local com link; validar publicação e mobile em E2E. |
| EVENTS-003 | Categorias: 15 anos, aniversário, casamento, bodas, formatura e corporativo | Parcial/local | `test_extra_sections_and_design_are_versioned` — Categoria selecionável e versionada; biblioteca de modelos específicos por categoria ainda pendente. |
| EVENTS-004 | Fuso horário IANA por evento | Parcial/local | `test_calendar_download_is_private_and_escaped` — Alpha usa UTC-04 fixo; produção deve suportar fusos e horários locais. |
| EVENTS-005 | Contagem regressiva | Parcial/local | `public/app.js` — Exibir dias até a data, sem contagem negativa. |
| EVENTS-006 | Localização e mapa | Parcial/local | `public/app.js` — Link de mapa codifica endereço; mapa integrado ainda não existe. |
| EVENTS-007 | Agenda de celular (ICS) | API testada (alpha) | `test_calendar_download_is_private_and_escaped` — ICS válido com data UTC, campos escapados e nenhum token. |
| EVENTS-008 | Estacionamento e informações de acesso | API testada (alpha) | `test_editor_fields_persist_without_admin_leak` — Seção persiste e aparece apenas no convite autorizado. |
| EVENTS-009 | Traje / dress code | API testada (alpha) | `test_editor_fields_persist_without_admin_leak` — Configuração persiste e é disponibilizada ao convidado. |
| EVENTS-010 | Referências visuais de vestimenta | Planejado | Anexar imagens autorizadas ao dress code. |
| EVENTS-011 | Programação e cronograma público | API testada (alpha) | `test_editor_fields_persist_without_admin_leak` — Programação textual persiste no convite. |
| EVENTS-012 | História e biografia da debutante | API testada (alpha) | `test_editor_fields_persist_without_admin_leak` — História textual editável persiste. |
| EVENTS-013 | Linha do tempo e homenagens a familiares e padrinhos | Parcial/local | `test_extra_sections_and_design_are_versioned` — Homenagens textuais no site; linha do tempo, mídia e seções específicas ainda pendentes. |
| EVENTS-014 | Galeria do ensaio da debutante | Planejado | Organizador seleciona fotos autorizadas para o site. |
| EVENTS-015 | Cardápio publicado, hospedagem e transporte | API testada (alpha) | `test_extra_sections_and_design_are_versioned` — Cardápio, transporte e hospedagem em seções textuais versionadas na alpha; integração externa não existe. |
| EVENTS-016 | FAQ e contatos autorizados | Parcial/local | `test_extra_sections_and_design_are_versioned` — Informações úteis/FAQ textual publicado; contatos estruturados, consentimentos e edição por item pendentes. |
| EVENTS-017 | Domínio/subdomínio, slug e domínio próprio | Planejado | Resolver domínio sem cruzar eventos; TLS e DNS validados. |
| EVENTS-018 | Português, espanhol e inglês | Planejado | Conteúdo e UI localizados, sem tradução de dados privados não autorizada. |
| EVENTS-019 | Rascunho, publicação, atualização em tempo real e versões | API testada (alpha) | `test_publish_snapshot_keeps_draft_private` — Publicação local separa rascunho, site e calendário; restauração de versão preserva orçamento; realtime comercial não existe. |
| EVENTS-020 | Ocultar, reorganizar seções e SEO condicional | Parcial/local | `public/app.js` — Seções textuais vazias são omitidas; ordenação, configuração independente e SEO condicional pendentes. |
| EVENTS-021 | PIN/senha, acesso granular, expiração e revogação | Parcial/local | `test_revoke_guest_link_and_ticket_preserves_confirmation` — Rotação de token e ingresso invalida os anteriores; PIN, expiração, escopos comerciais e tenant pendentes. |

## Convites e design (`invitations`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| INVITATIONS-001 | Biblioteca de temas e layouts autorais | Parcial/local | `public/app.js` — Três temas e três layouts; ampliar por ocasião e testar render. |
| INVITATIONS-002 | Editor de seções e preview | Parcial/local | `public/app.js` — Prévia reflete identidade; verificar navegador desktop/mobile. |
| INVITATIONS-003 | Arrastar e soltar, camadas, alinhamento, encaixe, agrupamento | Planejado | Editar canvas com alternativas acessíveis e sem perdas. |
| INVITATIONS-004 | Fontes licenciadas, tipografia, espaçamento | Planejado | Render e exportação preservam fontes e hierarquia. |
| INVITATIONS-005 | Paletas, cores, texturas e elementos gráficos | Parcial/local | `test_editor_fields_persist_without_admin_leak` — Cor e layout limitados; texturas e elementos livres pendentes. |
| INVITATIONS-006 | Monograma e brasão | Parcial/local | `test_editor_fields_persist_without_admin_leak` — Monograma textual disponível; designer de brasões pendente. |
| INVITATIONS-007 | Fotos, vídeo, fundos e música licenciada | Planejado | Anexar arquivos permitidos; playback opcional e licenças registradas. |
| INVITATIONS-008 | Envelope animado, lacre e transições | Planejado | Abertura acessível e respeita movimento reduzido. |
| INVITATIONS-009 | Save the Date | Planejado | Gerar versão separada com dados atualizados. |
| INVITATIONS-010 | Arte de WhatsApp e Stories | Planejado | Exportar formatos de mídia com qualidade e safe areas. |
| INVITATIONS-011 | Exportar PNG/JPG/PDF para impressão | Planejado | Arquivo reproduz preview, dimensões e texto sem cortes. |
| INVITATIONS-012 | Nome individual e número de acompanhantes | Parcial/local | `test_guest_token_rsvp_limit_and_privacy` — Convite identifica titular e limite do grupo; nomes por pessoa pendentes. |
| INVITATIONS-013 | Link individual e QR impresso do convite | Parcial/local | `public/app.js` — Link local existe; QR impresso de convite e URL pública pendentes. |
| INVITATIONS-014 | Duplicar modelos, histórico, undo/redo, autosave | Parcial/local | `test_restore_version_is_draft_only_and_preserves_budget` — Histórico de publicações e restauração em rascunho; duplicação de templates, undo/redo e autosave pendentes. |
| INVITATIONS-015 | Identidade visual sincronizada em site, ingresso, QR, telão, cartões e agradecimento | Planejado | Atualizar brand kit sem sobrescrever personalizações explícitas. |
| INVITATIONS-016 | Serviço de convite personalizado por designer | Planejado | Fluxo profissional de briefing, aprovação, revisão e entrega. |

## Convidados e RSVP (`guests`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| GUESTS-001 | Cadastro nominal por família/grupo | API testada (alpha) | `test_guest_token_rsvp_limit_and_privacy` — Convite tem titular, grupo e limite persistentes. |
| GUESTS-002 | Importação em lote e deduplicação | API testada (alpha) | `test_bulk_import_atomic_and_idempotent` — Até 500 linhas, validação integral e dedup nome/grupo/limite. |
| GUESTS-003 | Importação de arquivo CSV/XLSX e contatos autorizados | Parcial/local | `public/app.js` — Colagem tabulada ou ponto e vírgula; leitura de arquivos/contatos pendente. |
| GUESTS-004 | Titulares, acompanhantes e identificação individual | API testada (alpha) | `test_named_members_validation_and_privacy` — Nomes opcionais por pessoa confirmada, total validado e ingresso individual; aprovação de acompanhantes nominais extras pendente. |
| GUESTS-005 | Confirmar, recusar, status pendente e alterar resposta | API testada (alpha) | `test_guest_token_rsvp_limit_and_privacy` — Quantidade e status válidos, sem exceder limite. |
| GUESTS-006 | Confirmação parcial por integrante | Parcial/local | `test_named_ticket_rotation_and_response_changes` — Grupo confirma subconjunto de pessoas identificadas e altera lista antes de qualquer chegada; roster de todos os convidados e recusas individuais explícitas pendentes. |
| GUESTS-007 | Adultos, crianças, adolescentes e faixa etária | Planejado | Contagens e regras de buffet configuráveis, sem coletar excessos. |
| GUESTS-008 | Busca por telefone, PIN ou nome autorizado | Parcial/local | `public/app.js` — Busca administrativa por nome/grupo; recuperação segura por telefone pendente. |
| GUESTS-009 | Perguntas personalizadas opcionais/obrigatórias | API testada (alpha) | `test_questions_required_and_answers_private` — Validação de obrigatórias e acesso restrito a cada resposta. |
| GUESTS-010 | Escolha de refeição, preferências e alergias | Parcial/local | `test_questions_required_and_answers_private` — Perguntas livres suportam resposta; tipos estruturados e LGPD pendentes. |
| GUESTS-011 | Prazo de RSVP, fechamento e reabertura | API testada (alpha) | `test_rsvp_deadline_and_reopen` — Servidor rejeita após prazo e aceita reabertura autorizada. |
| GUESTS-012 | Painel e estatísticas em tempo real | Parcial/local | `public/app.js` — Totais locais após atualização; realtime e detalhes por pessoa pendentes. |
| GUESTS-013 | Busca, filtros por status, mesa e grupo | Parcial/local | `public/app.js` — Busca simples existente; filtros combinados pendentes. |
| GUESTS-014 | Exportação CSV para buffet e respostas | Parcial/local | `public/app.js` — CSV inclui perguntas e sanitização de fórmulas; browser não validado. |
| GUESTS-015 | Exportação Excel/PDF e lista de recepção | Planejado | Exportações batem com o total autorizado e filtros. |
| GUESTS-016 | Histórico de respostas, versão e responsável | Planejado | Auditar alterações sem expor dados desnecessários. |

## Comunicação (`communication`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| COMMUNICATION-001 | Copiar link individual | Parcial/local | `public/app.js` — Copiar link de demonstração com indicação de uso local. |
| COMMUNICATION-002 | Compartilhamento WhatsApp manual e mensagem pronta | Planejado | Organizador copia/abre canal oficial, sem envio automático. |
| COMMUNICATION-003 | E-mail, SMS/MMS e WhatsApp oficial automatizado | Planejado | Provedor aprovado, opt-in, opt-out, custo e idempotência. |
| COMMUNICATION-004 | Save the Date, convite, lembretes e agradecimentos agendados | Planejado | Agendar por segmento com revisão e registro de entrega. |
| COMMUNICATION-005 | Cobrança de pendentes e comunicados de alteração | Planejado | Selecionar status e evitar duplicidades/recusas. |
| COMMUNICATION-006 | Notificação de confirmações e visualizações | Planejado | Eventos e métricas respeitam privacidade e consentimento. |
| COMMUNICATION-007 | Mensagens dinâmicas por nome, mesa e horário | Planejado | Personalização usa dados autorizados e preview antes do envio. |
| COMMUNICATION-008 | Histórico, falhas, retentativas e frequência | Planejado | Reenvio idempotente, opt-out e limites verificados. |

## Planejamento e finanças (`planning`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| PLANNING-001 | Painel central de organização | Parcial/local | `public/app.js` — Painel do evento local; colaboração e operação multiusuário pendentes. |
| PLANNING-002 | Checklist e tarefas | Parcial/local | `test_task_deadline_owner_priority_and_legacy_completion` — Cadastro, conclusão, responsável, prazo, prioridade e indicação de atraso testados localmente; dependências, colaboração e notificações ainda pendentes. |
| PLANNING-003 | Modelos de checklist por evento | API testada (alpha) | `test_checklist_template_can_be_applied_without_duplication` — Modelos de 15 anos, aniversário e casamento adicionam tarefas ausentes com prazos relativos à data do evento; reaplicação não duplica tarefas nem altera as existentes. |
| PLANNING-004 | Orçamento total, despesas e saldo | API testada (alpha) | `test_budget_uses_integer_cents` — Valores em centavos inteiros sem erro de arredondamento. |
| PLANNING-005 | Fornecedores, categoria, contato e observações | API testada (alpha) | `test_vendors_private_and_persistent` — Persistir fornecedor sem exposição ao convidado. |
| PLANNING-006 | Categorias, orçado/contratado/realizado e parcelas | API testada (alpha) | `test_installment_schedule_reconciles_partial_payments` — Categoria, orçamento por despesa, vínculo opcional com fornecedor e parcelas em centavos; baixa parcial conciliada. Parcelamento já registrado não é substituível nesta alpha. |
| PLANNING-007 | Vencimentos, comprovantes, adiantamentos e alertas | Parcial/local | `test_installment_schedule_reconciles_partial_payments` — Vencimentos e valores atrasados calculados localmente; adiantamentos específicos, comprovantes, notificações automáticas e anexos ainda pendentes. |
| PLANNING-008 | Comparar propostas, contratos e documentos | Planejado | Versionar e aprovar documentos protegidos. |
| PLANNING-009 | Custo por convidado, mesa, categoria e simulação buffet | Planejado | Cálculo reproduzível por faixas e regras contratuais. |
| PLANNING-010 | Resumo financeiro, exportação e fluxo previsto | Parcial/local | `test_financial_export_is_private_and_safe_for_spreadsheets` — Relatório financeiro e CSV privado conciliam parcelas, pagamentos e saldo; exportação inclui proteção contra fórmulas. Fluxo de caixa temporal completo ainda pendente. |
| PLANNING-011 | Colaboração cerimonialista e responsáveis | Planejado | Papéis limitados por evento e histórico de alterações. |

## Mesas e salão (`seating`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| SEATING-001 | Mesas e capacidade | API testada (alpha) | `test_table_capacity` — Reserva concorrente não excede capacidade. |
| SEATING-002 | Distribuição de famílias e assentos | Parcial/local | `test_table_capacity` — Atribuir grupo à mesa; assento individual pendente. |
| SEATING-003 | Localizador da própria mesa | Parcial/local | `server.py` — Experiência do convidado expõe sua mesa, não as demais. |
| SEATING-004 | Planta interativa e mesas arrastar/soltar | Planejado | Layouts redondo/quadrado/retangular, áreas, lugares e zoom. |
| SEATING-005 | Regras de proximidade, acessibilidade e sugestão automática | Planejado | Sugestão determinística, revisável e respeita capacidade/restrições. |
| SEATING-006 | Mapa impresso, placas e cartões | Planejado | Exportar plano de salão e material com identidade visual. |
| SEATING-007 | Indicadores de vagas, completos e não alocados | Parcial/local | `public/app.js` — Capacidade exibida; visão espacial e indicadores completos pendentes. |

## Recepção (`checkin`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| CHECKIN-001 | Ingresso digital QR vinculado ao convite | API testada (alpha) | `test_ticket_requires_confirmation_and_scan_requires_admin` — Emitir somente confirmado e código não revela token de convite. |
| CHECKIN-002 | Validação por código e check-in por grupo | API testada (alpha) | `test_ticket_requires_confirmation_and_scan_requires_admin` — Rejeitar inválido, não autorizado ou duplicado. |
| CHECKIN-003 | Concorrência de check-in conectado | API testada (alpha) | `test_concurrent_ticket_scan` — Duas leituras simultâneas: uma aceita e outra conflito. |
| CHECKIN-004 | Leitor pela câmera do navegador | Parcial/local | `public/app.js` — Fallback manual; BarcodeDetector exige teste em aparelhos compatíveis. |
| CHECKIN-005 | Busca manual e lista de presença | Parcial/local | `public/app.js` — Recepção lista confirmados e registra entrada; E2E pendente. |
| CHECKIN-006 | Entrada individual e controle de acesso por horário | Parcial/local | `test_personal_ticket_and_partial_checkin` — Ingresso individual e contagem parcial comprovados; janela de acesso por horário e dispositivos pendentes. |
| CHECKIN-007 | Recepcionista, exceções autorizadas e vários dispositivos | Planejado | Papéis mínimos e registro de exceção e dispositivo. |
| CHECKIN-008 | Fila offline e reconciliação | Planejado | Preservar registros, detectar conflito após retorno da rede. |
| CHECKIN-009 | Indicadores e orientação para a mesa | Parcial/local | `test_personal_ticket_and_partial_checkin` — Totais incluem entradas individuais; orientação operacional, indicadores por porta e realtime ainda pendentes. |
| CHECKIN-010 | Envio de ingresso por WhatsApp | Planejado | Compartilhar por canal autorizado sem revelar outros convites. |

## Câmera e álbum (`media`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| MEDIA-001 | Álbum colaborativo por token individual | API testada (alpha) | `test_upload_moderation` — Foto entra pendente e só fica visível após aprovação. |
| MEDIA-002 | QR Code independente para mesa e envio sem cadastro | API testada (alpha) | `test_album_qr_is_upload_only_and_rotatable` — Token de envio não permite lista ou galeria; QR antigo revogado. |
| MEDIA-003 | Câmera nativa do aparelho / seleção no navegador | Parcial/local | `public/app.js` — Input capture e seletor; não é câmera PWA integrada contínua. |
| MEDIA-004 | Upload múltiplo | Parcial/local | `public/app.js` — Até 20 arquivos em sequência; falha parcial informa quantos enviados. |
| MEDIA-005 | Vídeos, HEIC, WebP e formatos adicionais | Planejado | Validar MIME, duração, tamanho, codec e processamento. |
| MEDIA-006 | Câmera integrada, frontal/traseira, flash quando suportado | Planejado | Captura contínua autorizada e fallback seguro em iOS/Android. |
| MEDIA-007 | Upload retomável, fila offline e sincronização | Planejado | Reconectar sem duplicar, corromper ou perder arquivo. |
| MEDIA-008 | Original protegido e download individual | API testada (alpha) | `test_gallery_derivative_strips_exif_preserves_original` — Admin obtém original byte a byte, galeria recebe derivado. |
| MEDIA-009 | Derivado sem EXIF/localização e limite de pixels | API testada (alpha) | `test_gallery_derivative_strips_exif_preserves_original` — Metadados privados não chegam à galeria e resolução derivada é limitada. |
| MEDIA-010 | Validação real JPEG/PNG | API testada (alpha) | `test_fake_jpeg_rejected` — Arquivo falso com assinatura JPEG não é aceito. |
| MEDIA-011 | Filtros retrô, molduras e câmera descartável | Planejado | Aplicar efeitos em derivado sem modificar original. |
| MEDIA-012 | Revelação programada / câmera surpresa | Planejado | Conteúdo fica oculto até prazo definido e moderação. |
| MEDIA-013 | Álbuns temáticos, cronologia e autor do envio | Parcial/local | `server.py` — Ordem e vínculo por convite; QR comum anônimo e subálbuns pendentes. |
| MEDIA-014 | Galeria atualizada e visualização ao vivo | Parcial/local | `public/app.js` — Exibir aprovadas; realtime independente e paginação pendentes. |
| MEDIA-015 | Curtidas, comentários moderados e denúncias | Parcial/local | `test_media_reports_private_and_resolvable` — Curtidas idempotentes e denúncia moderada; comentários, trilha completa e proteção antiabuso comercial pendentes. |
| MEDIA-016 | Moderação antes de publicação | API testada (alpha) | `test_upload_moderation` — Pendente/oculta não aparece em galeria pública por token. |
| MEDIA-017 | Pausa/reabertura e revogação de QR | API testada (alpha) | `test_pause_all_uploads_preserves_approved_content` — Pausa bloqueia ambos os caminhos sem remover aprovadas. |
| MEDIA-018 | Janela de upload com datas e expiração | Planejado | Validar servidor e aviso de encerramento. |
| MEDIA-019 | Quotas de arquivo e armazenamento | Parcial/local | `server.py` — 5 MB/arquivo, 100 MB total local; quotas comerciais e reserva distribuída pendentes. |
| MEDIA-020 | Quarentena, malware e processamento seguro | Planejado | Scanner e workers isolados com teste de carga/adversarial. |
| MEDIA-021 | Download ZIP dos originais aprovados | API testada (alpha) | `test_album_zip_only_approved_admin` — ZIP inclui apenas aprovadas; rota exige sessão admin. |
| MEDIA-022 | Backup e exportação Google Drive autorizada | Planejado | OAuth mínimo, consentimento, revogação e manifesto de backup. |
| MEDIA-023 | Retenção, expiração, descarte e portabilidade | Planejado | Prazo por plano, avisos, exclusão verificável e recuperação. |
| MEDIA-024 | QR e cartão personalizado por mesa ou ambiente | Parcial/local | `public/app.js` — PNG de QR compartilhado local; QR por mesa e arte personalizada pendentes. |

## Telão (`live`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| LIVE-001 | Telão slideshow de fotos aprovadas | Parcial/local | `public/app.js` — Polling local; validar atualização e ausência de pendentes em E2E. |
| LIVE-002 | Mural de mensagens e homenagens aprovadas | Parcial/local | `public/app.js` — Telão incorpora recados aprovados; controle operacional pendente. |
| LIVE-003 | Mosaico, transições e temas sincronizados | Planejado | Layouts responsivos sem interferir no painel. |
| LIVE-004 | QR permanente no telão | Planejado | QR revogável de envio, atualização sem expor admin. |
| LIVE-005 | Cronograma, contagem de entrada/valsa e apresentações | Planejado | Operador controla próximo conteúdo e apresentação preparada. |
| LIVE-006 | Controle remoto autorizado e emergência | Planejado | Pausar/ocultar imediatamente; acesso de operador granular. |
| LIVE-007 | Telão independente, realtime e fallback offline | Planejado | Nenhuma sessão administrativa exposta; tela segura em desconexão. |

## Entretenimento e DJ (`entertainment`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| ENTERTAINMENT-001 | Enquetes, opções e votação única | API testada (alpha) | `test_poll_vote_unique_and_closed` — Voto único por convite confirmado, opção válida e encerramento. |
| ENTERTAINMENT-002 | Missões fotográficas | API testada (alpha) | `test_mission_requires_own_approved_photo` — Missão conta somente mídia própria aprovada. |
| ENTERTAINMENT-003 | Bingo, caça ao tesouro e desafios por mesa | Planejado | Regras, progresso, conclusão e moderação verificáveis. |
| ENTERTAINMENT-004 | Quiz da debutante, adivinhações e jogos customizados | Planejado | Editor de questões, score idempotente e feedback adequado à idade. |
| ENTERTAINMENT-005 | Ranking, pódio, equipes, pontos e certificados | Planejado | Competição opcional sem ranking de aparência ou exposição de menores. |
| ENTERTAINMENT-006 | Concurso de legendas e votação de fotos | Planejado | Aprovação e proteção contra abuso antes de divulgar. |
| ENTERTAINMENT-007 | Histórias ao vivo, chat e mural social | Planejado | Moderação, denúncias, anti-spam e controles de responsável. |
| ENTERTAINMENT-008 | Pedidos ao DJ e aprovação | API testada (alpha) | `test_plan_is_demo_and_gate_server_side` — Pedido somente confirmado e plano habilitado; aprovação privada. |
| ENTERTAINMENT-009 | Fila DJ, filtros, votos musicais e prioridades | Parcial/local | `public/app.js` — Lista e aprovação básicas; ordenação, votação e filtros pendentes. |
| ENTERTAINMENT-010 | Playlist Spotify/links e momentos especiais | Planejado | Integração autorizada e respeito às licenças de reprodução. |
| ENTERTAINMENT-011 | Integração Instagram por hashtag | Planejado | Somente via API/consentimento permitido; não prometer recurso descontinuado. |
| ENTERTAINMENT-012 | Sugestões de desafios por IA | Planejado | Conteúdo adequado à idade, revisão humana e orçamento. |

## Presentes e homenagens (`gifts`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| GIFTS-001 | Lista de presentes e reserva sem duplicidade | API testada (alpha) | `test_message_moderation_and_gift_reservation` — Reserva exclusiva; cancelamento apenas pelo titular autorizado. |
| GIFTS-002 | Categorias, prioridades e links de lojas | Planejado | Organizador edita itens e URLs seguras. |
| GIFTS-003 | Pix direto, QR, presentes simbólicos e cartão | Planejado | Provedor aprovado, sem custódia; confirmação real e conciliação. |
| GIFTS-004 | Presentes internacionais | Planejado | Moeda, provedor e regras aplicáveis aprovados antes de venda. |
| GIFTS-005 | Mural/livro de visitas e mensagens de texto | API testada (alpha) | `test_message_moderation_and_gift_reservation` — Mensagem só aparece após aprovação. |
| GIFTS-006 | Mensagens de voz, vídeo e foto de homenagem | Planejado | Upload privado, limite, moderação e exclusão. |
| GIFTS-007 | Cápsula do tempo e homenagens programadas | Planejado | Conteúdo oculto até liberação autorizada. |
| GIFTS-008 | Agradecimentos personalizados e livro para impressão | Planejado | Gerar e revisar materiais, exportar em formato legível. |

## Recordações (`memories`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| MEMORIES-001 | Exportação de originais do álbum | API testada (alpha) | `test_album_zip_only_approved_admin` — ZIP protegido e íntegro com arquivos aprovados. |
| MEMORIES-002 | Retrospectiva automática e curadoria | Planejado | Selecionar, ordenar, gerar vídeo com mídia licenciada e revisão. |
| MEMORIES-003 | Stories pós-evento e melhores momentos | Planejado | Exportar composições sem dados privados extras. |
| MEMORIES-004 | Fotolivro e livro de mensagens | Parcial/local | `test_memories_zip_only_approved_sanitized_assets` — Recados aprovados em HTML offline; diagramação, fotolivro e PDF pendentes. |
| MEMORIES-005 | Recordação offline do site | API testada (alpha) | `test_memories_zip_only_approved_sanitized_assets` — Recordação HTML offline com fotos sanitizadas e recados aprovados, sem tokens; não é cópia integral de todas as seções. |
| MEMORIES-006 | Relatório final, arquivo e renovação de retenção | Parcial/local | `test_event_report_only_aggregate_and_admin` — Relatório agregado de presença, orçamento e participação; renovação, arquivo integral e retenção automatizada pendentes. |

## Planos e cobrança (`billing`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| BILLING-001 | Catálogo Free, Essencial, Completo, Luxo e Professional/Enterprise | Parcial/local | `public/app.js` — Planos de hipótese visíveis; nenhum checkout/assinatura real. |
| BILLING-002 | Direitos por plano no servidor | API testada (alpha) | `test_plan_is_demo_and_gate_server_side` — Simulação local bloqueia DJ no Free; entitlements comerciais pendentes. |
| BILLING-003 | Checkout Pix/cartão, evento avulso e assinatura | Planejado | Pagamento sandbox, verificação de webhook e sem cobrança duplicada. |
| BILLING-004 | Upgrade, downgrade, cancelamento, cupom, reembolso e estorno | Planejado | Mudança reconciliada e downgrade sem exclusão silenciosa. |
| BILLING-005 | Quotas por plano, alertas de consumo e retenção | Planejado | Reserva concorrente, ledger e previsão de custo; proteger Free básico. |
| BILLING-006 | Créditos de WhatsApp, IA, armazenamento e extensões | Planejado | Créditos com custo explícito e sem gasto automático. |
| BILLING-007 | Conciliação, impostos, invoices e margem por evento | Planejado | Relatório de receita e custo por evento, com estornos. |

## Assistentes de IA (`ai`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| AI-001 | Geração de texto e convite, paleta e identidade | Planejado | Sugestões revisadas; fontes e imagens licenciadas. |
| AI-002 | Assistente de site por conversa e cerimonial | Planejado | Rascunho de seções e cronograma com aprovação. |
| AI-003 | Planejamento de orçamento e mesas | Planejado | Cálculo determinístico, sugestão revisável sem alterar dados sozinho. |
| AI-004 | Curadoria, duplicados, qualidade técnica e retrospectiva | Planejado | Não biométrica; opt-in, avaliação, custo e revisão. |
| AI-005 | Quizzes, missões, agradecimentos e atendimento | Planejado | Respostas autorizadas e adequadas à idade, com limites. |
| AI-006 | Roteamento, integrações e proteção contra injeção | Planejado | Fallback, quota, auditoria; sem treinamento com dados privados. |

## Área profissional (`professionals`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| PROFESSIONALS-001 | Multiempresa e gestão multieventos | Planejado | Separação por organização/evento e teste cross-tenant. |
| PROFESSIONALS-002 | Equipe, delegação temporária e portal cliente | Planejado | Permissões por função, expiração e aprovação de artes. |
| PROFESSIONALS-003 | White label e domínios próprios | Planejado | Marca e domínio isolados sem vazamento de dados. |
| PROFESSIONALS-004 | CRM, propostas, modelos reutilizáveis e créditos | Planejado | Operação por cliente com trilha e contratos autorizados. |
| PROFESSIONALS-005 | API e webhooks de RSVP, check-in e pagamento | Planejado | Escopos, assinatura, idempotência, rate limit e revogação. |
| PROFESSIONALS-006 | Relatórios e indicadores profissionais | Planejado | Receita, custo e uso com definição de período e denominador. |

## Administração e operação (`administration`)

| ID | Requisito | Estado | Evidência / aceite |
|---|---|---|---|
| ADMINISTRATION-001 | Painel de usuário, suporte e suspensão | Planejado | Acesso excepcional auditado; sem acesso irrestrito a fotos. |
| ADMINISTRATION-002 | Gestão de planos, cupons, cobrança e financeiro | Planejado | Configuração versionada e autorizada; sem alteração silenciosa. |
| ADMINISTRATION-003 | Gestão de armazenamento, moderação e denúncias | Parcial/local | `server.py` — Moderação local; operação multiempresa, denúncia e auditoria pendentes. |
| ADMINISTRATION-004 | Licenças, modelos, base de conhecimento e suporte | Planejado | Registrar licença e versões, chamados e privilégios mínimos. |
| ADMINISTRATION-005 | Analytics, feature flags, observabilidade e incidentes | Planejado | Métricas sem PII e rollback comprovado. |
| ADMINISTRATION-006 | Backup/restore, LGPD, proteção de menores e exclusão | Planejado | Restauração ensaiada, fluxo de titulares e avaliação jurídica. |
| ADMINISTRATION-007 | App administrativo Android/iOS/PWA | Planejado | Experiência autorizada e acessível com testes de dispositivos. |
| ADMINISTRATION-008 | CI/CD, segurança, revisão e testes de carga | Parcial/local | `.github/workflows/ci.yml` — CI configurada; execução remota, carga, E2E e produção pendentes. |
| ADMINISTRATION-009 | Remoção de marca da plataforma e suporte premium | Planejado | Entitlement comercial validado com UI e exportações. |
