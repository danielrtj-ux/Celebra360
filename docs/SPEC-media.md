# SPEC-media — Câmera, álbum e moderação

Versão 0.5 · proposta de especificação · 13/12/2026

## Objetivo
Reunir fotos e vídeos autorizados em galeria privada.

## Estado observado da alpha
JPEG/PNG até 5 MB e 100 MB local, validação por decodificação, originais administrativos e derivados de galeria sem EXIF; envio por convite e QR de upload independente/revogável, pausa/reabertura, aprovação, ZIP de aprovadas. Input capture e envio múltiplo no frontend aguardam E2E; não há vídeo nem câmera contínua.

## Escopo final (backlog)
Câmera integrada/frontal/traseira quando suportada; captura e upload múltiplo, vídeos/HEIC, retomada, fila local; original e derivados sanitizados; filtros, molduras, câmera surpresa, reveal, álbuns, curtidas, comentários moderados; autor, denúncia, janela de upload, ZIP, backup autorizado Google Drive, expiração e exclusão.

## Entidades e fronteiras
Album, asset, upload session, quota, moderation review, report, retention, derivative.

Consulte o mapa de dependências em `README.md`. O módulo responde por suas invariantes e disponibiliza contratos autorizados; não acesse diretamente tabelas de outro tenant/módulo sem política explícita. As interfaces e tipos finais serão versionados antes de implementação.

## Critérios de aceite de produção
MIME real/decodificação segura, quarentena, malware, decompression bombs e quotas atômicas; original privado e versão compartilhada sem GPS; somente aprovada e autorizada; revogação/expiração efetivas; iOS/Android/WhatsApp e internet instável testados.

## Verificação
Testes unitários de regras, integração com banco real de teste e E2E de estados normal/erro/limite. Módulos que manipulam dados, mídia ou dinheiro exigem testes de autorização, abuso, concorrência, auditoria e recuperação conforme aplicável. O critério acima é meta e não prova de aceite nesta alpha.

## Gate
Validar especificação, contrato, decisão de arquitetura e dependências antes da implementação; não ativar serviços pagos ou publicar sem autorização específica.

## Delta verificado da alpha 0.5
Curtidas idempotentes e denúncias privadas de fotos aprovadas com revisão do organizador; nomes de autores não são expostos em reações. Veja evidências e critérios não atendidos na matriz.
