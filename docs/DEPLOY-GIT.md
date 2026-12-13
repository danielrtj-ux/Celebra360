# Repositório, CI e deploy seguro

## Destino
`https://github.com/danielrtj-ux/Celebra360` — repositório identificado como vazio e sem permissão de escrita na conexão disponível nesta sessão. Nenhum push foi efetuado. O bundle Git fornecido contém o histórico local; o ZIP contém a árvore de código e documentação. Não guardar o bundle ou ZIP dentro do repositório.

Para importar o bundle em máquina autorizada, **somente se o repositório remoto ainda estiver vazio**:

```bash
git clone -b main Celebra360_git_ready.bundle Celebra360
cd Celebra360
git remote set-url origin https://github.com/danielrtj-ux/Celebra360.git
git remote -v
git ls-remote origin
git push -u origin main
```

Se `git ls-remote origin` mostrar refs existentes, pare e compare a história antes de criar uma branch de importação e PR; não force push. Use autenticação normal do GitHub, sem colar tokens em chat ou arquivos. Se o usuário liberar acesso de escrita ao conector GitHub, o agente pode avaliar a publicação autorizada após conferir novamente a origem. Não use GitHub Pages para publicar este backend Python: hospeda conteúdo estático, não executa o servidor.

## CI proposta nesta entrega
`.github/workflows/ci.yml`: testes de API com banco temporário, sintaxe, matriz e browser. Permissão de leitura e sem secrets; nenhum deploy automático. A versão local da suíte (48 testes HTTP) foi executada; o workflow remoto ainda não. As ações estão fixadas em commits verificados dos repositórios oficiais. Após API e browser aprovados, o job package gera ZIP, COMMIT.txt e SHA256SUMS para o commit da main, sem publicar aplicação nem usar credenciais de deploy. Revisar dependências e SHAs periodicamente; depois proteger main e exigir checks/revisão. Preservar commits e usar PRs pequenas.

## Rota de produção (a implementar)
- Escolher provedor com uso comercial permitido e estimativa de custo. Não pressupor que um tier gratuito comporta vídeo/armazenamento/egress ou autoriza uso comercial.
- Validar TypeScript/Next.js (ou alternativa aprovada), PostgreSQL multiempresa com RLS, storage privado S3 compatível, fila e worker para mídia, auth, TLS, limites, backup e telemetria. Não reaproveitar o servidor HTTP de demonstração como produção.
- Criar staging isolado de dados reais; migrations versionadas, seeds fictícios, CI, E2E Android/iOS/desktop, testes de concorrência/isolamento/carga, revisão AppSec e revisão jurídica de menores e pagamentos.
- Somente após gates aprovados, configurar ambiente de deploy com secrets do provedor, aprovações manuais, release imutável identificada por commit, smoke test, rollback testado, observabilidade e orçamento/alerta. Nunca armazenar segredo no Git.
- Em incidente: pausar publicação, isolar dados, revogar acessos, restaurar com verificação, comunicar responsáveis conforme obrigações e registrar evidência.

**Estado: sem deploy e sem custo contratado.**

## Rotina de implantação futura (não configurada)

1. Escolher hospedagem comercial autorizada, capacidade e orçamento. Validar ADR de stack e ambiente staging antes de integrar.
2. GitHub Actions valida PRs; o deploy fica condicionado a checks e revisão. Usar ambiente `staging` e release identificado por SHA, com smoke test e rollback.
3. Somente após G0–G6 e aceite humano, configurar ambiente `production` com secrets no provedor, DB privado persistente, TLS, storage, worker, observabilidade e restauração testada. Main/tag aprovados alimentam o deploy; nunca usar demo como backend público.
4. Antes de ativar deploy automático, confirmar regras de proteção e de aprovação do provedor. Registrar hash, data, ambiente, resultado dos checks, healthcheck e procedimento de rollback.

## Homologação local em contêiner (opcional)

`Dockerfile.qa` é exclusivamente uma imagem de testes da alpha. Não publica portas e executa a suíte HTTP com banco temporário, usando usuário sem privilégios. Não é a imagem de produção nem um servidor remoto. A instalação das dependências requer rede no build; o teste executa sem rede externa. A disponibilidade de Docker precisa ser confirmada na máquina de destino.

```bash
docker build -f Dockerfile.qa -t celebra360-qa:alpha06 .
docker run --rm --network none celebra360-qa:alpha06
```

A imagem acima foi configurada, mas não foi construída neste ambiente (Docker indisponível). Os checks de Python e JS continuam sendo executados na CI, juntamente com o browser. Não use este Dockerfile para expor um evento real. Antes do deploy comercial, implemente M1–M17 conforme `EXECUCAO-PRODUCAO.md` e conclua os gates.
