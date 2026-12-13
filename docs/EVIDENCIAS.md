# Evidências — alpha 0.3

## Execução observada (13/12/2026)

- Baseline alpha 0.1: 8 testes aprovados; alpha 0.2: 17 testes aprovados. Ambas preservadas no histórico local.
- Alpha 0.3: 8 novos testes inicialmente falharam por comportamentos ausentes; após a implementação a suíte completa passou: **25 testes HTTP, zero falhas/erros**, com SQLite temporário e servidor real em loopback. Abrange importação atômica/deduplicação, respostas privadas, prazo de RSVP, QR de álbum com revogação, pausa de envios, ICS, validação JPEG e remoção de EXIF de derivado; mantém os testes de QR check-in concorrente, moderação, plano simulado, enquetes, missões, presentes, fornecedores, sessão e controles anteriores.
- `node --check public/app.js` e `python -m py_compile server.py`: aprovados.
- `python scripts/check_parity.py`: 179 requisitos, 34 com teste de API relacionado, 41 parciais/locais e 104 planejados. A contagem não equivale a funcionalidades comerciais prontas.
- **Browser E2E bloqueado**: Chromium retornou `net::ERR_BLOCKED_BY_ADMINISTRATOR` no primeiro acesso ao servidor local; o script inclui fluxos anteriores e novos, mas suas asserções não foram concluídas. Não houve tentativa de contornar a política. CI declarada, sem execução remota comprovada.
- Segurança: BLOCKED para produção. Sem teste de carga, auditoria independente, homologação de dispositivos, checkout, deploy ou piloto real.

A alpha é local, um evento, dados fictícios. O GitHub indicado não recebeu push por falta de permissão de escrita. Nenhum serviço pago contratado. O histórico da evidência original da alpha 0.1 permanece nos commits anteriores.
