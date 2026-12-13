# Celebra360 — Alpha 0.6

Plataforma brasileira de eventos: convite digital, RSVP, organização, recepção e memórias, com foco inicial em debutantes. Projeto independente. **Demonstração local, de um único evento, somente com dados fictícios. Não publicar na internet.**

## Executar

Python 3.10+ (ambiente virtual recomendado), dependências em `requirements.txt`:

```bash
python -m venv .venv
# Ative o ambiente virtual conforme seu sistema operacional.
python -m pip install -r requirements.txt
python server.py --demo
```

Abra `http://127.0.0.1:8765/` e use a senha temporária mostrada no terminal. `--port 8766` altera a porta; `--data CAMINHO` altera o armazenamento local. Ctrl+C encerra. Banco e fotos ficam em `data/` por padrão; preserve-os fora do Git. `CELEBRA_PASSWORD` é opcional para testes locais; nunca inclua senhas no repositório.

## O que experimentar

1. Edite evento, tema, monograma, layout e seções do convite. Publique uma versão para congelar o site do convidado; alterações posteriores são rascunhos até nova publicação. Restaure versões sem alterar o orçamento. Antes da primeira publicação, a edição automática legada é mantida na demonstração.
2. Cadastre famílias ou cole uma lista da planilha, defina limites, perguntas de RSVP e prazo. Abra o link individual, responda e exporte o CSV.
3. Organize mesas, orçamento, tarefas e fornecedores. No Orçamento, abra uma despesa para vincular categoria/fornecedor, indicar valor orçado, registrar parcelas, marcar pagamentos, acompanhar saldo e vencimentos e baixar CSV. No Checklist, aplique um modelo de festa e configure responsável, prazo e prioridade. O valor orçado por despesa sem detalhe é inicialmente igual ao valor contratado. Não há movimentação de dinheiro. Gere ingresso QR após confirmação; faça check-in pelo código e confirme que uma segunda leitura é recusada. Com nomes no RSVP, cada integrante recebe ingresso próprio e pode chegar separadamente. Revogar o link também revoga ingressos anteriores.
4. Em Álbum e câmera, gere um QR de envio independente. Envie JPEG/PNG pelo convite ou pela página de envio, modere, veja a galeria e o telão; pause/reabra envios, revogue o QR e baixe o ZIP de originais aprovados. A galeria usa versões sem EXIF. Limites desta alpha: 5 MB por foto e 100 MB por instalação. URLs locais não funcionam em outros aparelhos.
5. Na galeria, experimente curtidas e denúncias; revise as denúncias no painel. Em Recordações, baixe o HTML offline com mídias sanitizadas e o relatório agregado JSON.
6. Crie enquetes, missões fotográficas, presentes e homenagens. Troque o plano de demonstração para testar limites e pedidos de músicas. Não há checkout, compra, cobrança ou IA conectada.

## Verificar

```bash
python -m unittest discover -s tests -v
node --check public/app.js
python -m py_compile server.py tests/*.py
python scripts/check_parity.py
```

Node serve apenas para verificar a sintaxe. Teste integrado opcional: instale `requirements-dev.txt`, execute `python -m playwright install chromium` e `python tests/browser_check.py`. Também é possível indicar um navegador instalado com `CHROMIUM_PATH`. A navegação Playwright foi bloqueada neste ambiente (`ERR_BLOCKED_BY_ADMINISTRATOR`); não há aprovação E2E. A CI está configurada para executar as verificações em ambiente autorizado e empacotar o código exato do commit somente se API e navegador passarem; ainda não executou no GitHub. Não é um deploy de produção.

## Escopo e documentação

- [Plano Master](docs/PLANO-MASTER.md): visão, comercial, arquitetura, fases, critérios e limites.
- [Matriz de paridade funcional](docs/MATRIZ-PARIDADE.md): requisitos, status real, módulos e critérios de aceite; [fonte estruturada](docs/PARIDADE.json).
- [Mapa de engenharia e 17 SPECs](docs/README.md), [backlog](docs/BACKLOG.md), [contratos](docs/CONTRATOS.md), [planos](docs/PLANOS.md), [design](docs/DESIGN.md).
- [Segurança](docs/SEGURANCA.md), [evidências](docs/EVIDENCIAS.md), [referências competitivas](docs/REFERENCIAS-COMPETITIVAS.md).
- [Roteiro de execução e portões de aprovação](docs/EXECUCAO-PRODUCAO.md), [CHANGELOG](CHANGELOG.md).
- [Git, CI e publicação](docs/DEPLOY-GIT.md); [instruções de contribuição](AGENTS.md).

A alpha usa Python, SQLite, HTML/CSS/JS e bibliotecas de imagem/QR. Produção multiempresa, billing real, vídeo, editor livre, offline, IA, integrações e deploy permanecem planejados. A stack de produção proposta não foi implantada. Nenhuma alegação de superioridade ou paridade integral: o objetivo é construir capacidades equivalentes com design e código próprios, verificar diferenças em testes e não copiar ativos ou código alheios.
