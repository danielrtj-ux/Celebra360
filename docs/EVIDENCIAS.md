# Evidências — alpha 0.1

## Verificações realizadas

- `python -m unittest discover -s tests -v`: 8 testes passaram, 0 falhas, 0 erros na última execução. Exercitam servidor HTTP real em loopback e SQLite temporário: sessão administrativa obrigatória, persistência do evento, limite/privacidade do RSVP, check-in duplicado, capacidade de mesa, centavos inteiros, upload/moderação e origem indevida. O primeiro run anterior à implementação falhou por módulo inexistente (projeto novo); a suite passou após implementar a API. Não é cobertura TDD integral de cada função/UI.
- `node --check public/app.js`: saída 0.
- `python -m py_compile server.py tests/test_api.py tests/browser_check.py`: saída 0.
- Teste Playwright de fluxo integrado: **BLOQUEADO**, `net::ERR_BLOCKED_BY_ADMINISTRATOR` ao navegar para o servidor local no Chromium desta sessão. O teste está preservado em `tests/browser_check.py`, mas suas asserções não foram executadas além da navegação. Não afirmar E2E aprovado.
- Prévia estática gerada da mesma função de render do dashboard com dados fictícios, renderizada por Chromium sem rede: overflow horizontal falso em 1440 px e 390 px. Screenshot inspecionado visualmente. Não equivale a teste de navegação, responsividade de todas as telas ou acessibilidade completa.
- Revisão de segurança: BLOCKED para produção; ver `SEGURANCA.md`. Não há teste de carga, auditoria independente, deploy ou homologação externa.

## Limites do resultado

**Alpha local, não SaaS comercial concluído.** Use dados fictícios. A interface pública, a lista e o álbum existem no código; a API foi exercitada via HTTP, mas o fluxo integrado em navegador ainda precisa ser testado em ambiente permitido. Billing, multiempresa, QR, moderação robusta, vídeo, IA e os demais recursos de produção permanecem no backlog. Nenhum serviço pago, conta, domínio ou repositório remoto foi criado.
