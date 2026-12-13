# Evidências — alpha 0.6

## Execução observada (13/12/2026)

- Baseline alpha 0.1: 8 testes aprovados; alpha 0.2: 17 testes aprovados. Ambas preservadas no histórico local.
- Alpha 0.3: 8 novos testes inicialmente falharam por comportamentos ausentes; após a implementação a suíte completa passou: **25 testes HTTP, zero falhas/erros**, com SQLite temporário e servidor real em loopback. Abrange importação atômica/deduplicação, respostas privadas, prazo de RSVP, QR de álbum com revogação, pausa de envios, ICS, validação JPEG e remoção de EXIF de derivado; mantém os testes de QR check-in concorrente, moderação, plano simulado, enquetes, missões, presentes, fornecedores, sessão e controles anteriores.
- `node --check public/app.js` e `python -m py_compile server.py`: aprovados.
- `python scripts/check_parity.py`: 179 requisitos, 34 com teste de API relacionado, 41 parciais/locais e 104 planejados. A contagem não equivale a funcionalidades comerciais prontas.
- **Browser E2E bloqueado**: Chromium retornou `net::ERR_BLOCKED_BY_ADMINISTRATOR` no primeiro acesso ao servidor local; o script inclui fluxos anteriores e novos, mas suas asserções não foram concluídas. Não houve tentativa de contornar a política. CI declarada, sem execução remota comprovada.
- Segurança: BLOCKED para produção. Sem teste de carga, auditoria independente, homologação de dispositivos, checkout, deploy ou piloto real.

A alpha é local, um evento, dados fictícios. O GitHub indicado não recebeu push por falta de permissão de escrita. Nenhum serviço pago contratado. O histórico da evidência original da alpha 0.1 permanece nos commits anteriores.

## Incrementos 0.4–0.5 — 13/12/2026

- Alpha 0.4: oito testes novos falharam antes da implementação (rotas/comportamentos ausentes) e passaram depois; teste adicional de denúncia por convite pendente reproduziu 403 e passou após correção.
- Alpha 0.5: cinco testes novos reproduziram ausência de roster, ingresso individual e contabilização parcial; passaram após a implementação. Suíte completa: **39 testes HTTP, zero falhas/erros**. Preservados todos os 25 testes da 0.3.
- Evidência inclui snapshot separado, restauração sem alterar orçamento, revogação de convite e códigos, curtidas idempotentes, denúncia privada, exportação sanitizada, relatório agregado, validação de nomes, congelamento do RSVP após chegada, check-in parcial e concorrência.
- `node --check public/app.js`, compilação Python e `scripts/check_parity.py` verificados; 179 IDs rastreados (38 API, 49 parciais, 92 planejados).
- O roteiro restante está em `EXECUCAO-PRODUCAO.md`. O teste browser foi ampliado; nova execução `CHROMIUM_PATH=/usr/bin/chromium python tests/browser_check.py` falhou no primeiro `page.goto` com `net::ERR_BLOCKED_BY_ADMINISTRATOR`. As novas asserções E2E não foram executadas. Não houve revisão independente nem gate comercial, CI remota, push ou deploy.

## Incremento 0.6 — 13/12/2026

- Baseline isolada: commit `e984452bc16e46be78817c68e8915b560523ac2d` do bundle 0.5, sem sobrescrever o checkout anterior. Todos os 39 testes da baseline passaram antes da implementação.
- Sete testes novos falharam por ausência das rotas. Após implementação, passaram. Teste adicional de pagamento à vista falhou (404) e passou depois; teste de fornecedor/categoria confirmou validação e relatório. Suíte final: **48 testes HTTP, zero falhas ou erros**, servidor local e SQLite temporário.
- Verificados: reconciliação de valores em centavos, pagamento parcial e reversão manual, rejeição de soma/data inválida, bloqueio de sobrescrita de parcelamento, atualização simultânea idempotente, preservação do pagamento legado, validação de fornecedor, prazo/prioridade de tarefa, reaplicação de modelo sem duplicar e CSV privado com neutralização de fórmula.
- `node --check public/app.js`, `python -m py_compile server.py tests/*.py`, `python scripts/check_parity.py` e `git diff --check`: aprovados. Matriz: 179 IDs (40 API, 50 parciais, 89 planejados).
- E2E ampliado com parcelamento, baixa, download CSV e checklist; `CHROMIUM_PATH=/usr/bin/chromium python tests/browser_check.py` retornou `ERR_BLOCKED_BY_ADMINISTRATOR` na primeira navegação. Nenhuma asserção E2E concluída. Não houve tentativa de contorno da política.
- Revisão local pelo próprio implementador (sem revisor independente). GitHub confirmado vazio, permissão de escrita ausente; sem push, CI remota, deploy, contratação ou custo externo. Gate comercial BLOCKED.

## Preparacao para Git e homologacao

- Baseline de codigo `fb37274` (alpha 0.6) revalidada nesta sessao: 48 testes HTTP aprovados, 0 falhas/erros. Codigo executavel preservado.
- CI fixada por SHAs de actions; job de artefato depende dos jobs API e browser e registra commit e checksum. Validacao local da estrutura YAML e das dependencias do job aprovada. CI remota ainda nao executada.
- Dockerfile.qa somente para teste local, usuario sem privilegios e sem portas publicadas. Build Docker nao executado: runtime Docker indisponivel. Sem deploy, sem custo e sem dados reais.
- Compilacao Python, sintaxe JS, matriz (179 IDs: 40 API, 50 locais/parciais, 89 planejados) e diff-check aprovados. Gate de producao permanece BLOCKED.
- Repositorio remoto publico, vazio e conexao GitHub com permissao pull=true, push=false. Nenhuma escrita remota foi realizada.
