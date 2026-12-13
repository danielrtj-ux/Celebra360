# Celebra360 — alpha 0.1

Primeira fatia executável do plano master para um SaaS de eventos, inicialmente festas de 15 anos. Projeto independente, sem serviços pagos, sem bibliotecas obrigatórias e sem publicação externa. **Somente demonstração local com dados fictícios.**

## Como iniciar (Windows, macOS ou Linux)

1. Extraia o ZIP. Instale Python 3.10+ se ainda não tiver.
2. Abra o terminal dentro da pasta `celebra360`.
3. Execute:

```bash
python server.py --demo
```

No Windows pode usar `py server.py --demo`. Abra `http://127.0.0.1:8765/` e use a senha temporária que o terminal exibirá. Para alterar a porta use `--port 8766`. Para sair, Ctrl+C. O banco e as fotos ficam na pasta `data/` criada em execução. A senha temporária é gerada novamente a cada reinício; use `CELEBRA_PASSWORD` localmente se necessário. Não inclua senha ou pasta `data/` em Git.

## Fluxo para testar

- Edite o evento e troque entre três temas do convite.
- Adicione um convidado ou família, determine a quantidade autorizada e abra o link individual (funciona apenas no computador local).
- Confirme a presença pelo convite; volte ao painel e clique em Atualizar.
- Cadastre mesas, distribua os grupos e registre despesas e tarefas.
- Registre check-in manual do grupo confirmado.
- Pelo convite local, selecione uma foto fictícia JPEG/PNG de até 5 MB. No painel Álbum e câmera, atualize e aprove. A galeria exibe somente as fotos aprovadas. O telão mostra fotos aprovadas em ciclos de 4 segundos.
- Consulte os planos propostos. Não há compra real.

## Testes

```bash
python -m unittest discover -s tests -v
node --check public/app.js
```

`node` é usado apenas para verificação de sintaxe, não para rodar a aplicação. O teste de navegador opcional `python tests/browser_check.py` exige Playwright + Chromium instalados (defina `CHROMIUM_PATH` se necessário). Esse teste foi bloqueado pela política de navegação do ambiente em que a alpha foi criada; não foi aprovado. Não use o protótipo para eventos reais.

## O que existe e o que falta

Existe backend HTTP local com SQLite, painel web, RSVP com links secretos, exportação CSV, orçamento em centavos, tarefas, mesas, check-in manual, upload/galeria moderada e telão por polling. A versão ainda não tem contas reais/multiempresa, QR de recepção, editor livre, vídeo, câmera PWA contínua, checkout, integração Drive, jogos, DJ, IA ou deploy. A tabela de planos é ilustrativa, e as quotas locais são diferentes das propostas comerciais.

Leia `docs/README.md` para o mapa de 17 capacidades técnicas (derivadas dos 16 módulos do master), especificações, contrato de API, backlog, plano comercial, design, segurança e evidência. A stack Python/SQLite foi escolhida apenas para a primeira prova sem custos; o plano de produção mantém TypeScript/PostgreSQL como proposta a validar. Nenhum agente remoto foi acionado para desenvolver código, nenhum repositório remoto criado e nenhuma credencial/infra foi alterada.
