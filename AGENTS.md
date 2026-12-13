# Celebra360 — instruções de contribuição

## Identidade
Projeto independente, repositório pretendido `danielrtj-ux/Celebra360`. Não altere outros repositórios, sistemas, contas ou infraestrutura. Alpha 0.5: servidor local de demonstração, um evento, dados fictícios. A arquitetura comercial é uma proposta em `docs/PLANO-MASTER.md`.

## Procedimento
1. Leia o README, `docs/MATRIZ-PARIDADE.md`, `docs/BACKLOG.md`, `docs/EXECUCAO-PRODUCAO.md` e as SPECs afetadas. Escolha uma fatia vertical pequena com ID de requisito e critério de aceite. Preserve APIs, dados e os casos de regressão. Não confunda plano com código entregue.
2. Crie uma branch curta a partir da base atualizada. Registre baseline e mudanças. Teste primeiro a regra que falha, implemente o mínimo e verifique a regressão; nenhuma migração destrutiva sem aprovação, backup e ensaio.
3. Validar entradas e autorização no servidor, parametrizar SQL, limitar recursos, preservar privacidade. Proibido publicar fotos ou dados de menores, segredos, tokens, dumps ou dados reais. Não copiar código, marcas, textos, artes, modelos, mídia ou bases dos concorrentes sem licença; reproduzir comportamentos por especificação própria.
4. Rodar `python -m unittest discover -s tests -v`, `node --check public/app.js`, `python scripts/check_parity.py`; testar navegador e acessibilidade quando autorizado. Não mascarar falha nem transformar teste bloqueado em aprovado.
5. Atualizar status, evidências, SPEC, contrato e matriz no mesmo PR. Para regenerar a matriz após editar sua fonte: `python scripts/check_parity.py --write`.
6. Não fazer merge, lançamento, alteração de credenciais, uso de provedor pago ou publicação sem autorização específica. Revisar condições atuais de licenças, segurança de dependências, domínio, custo e privacidade antes de produção.

## Responsabilidades sugeridas (não implica execução de agentes remotos)
A0 coordena produto e escopo; A1 engenharia, arquitetura, implementação, CI e operação; A2 dados, custos e métricas; A3 marketing e crescimento; A4 pesquisa, benchmark e documentação oficial; A5 qualidade, regressão, AppSec e gates; A6 design e UX. Um responsável por fatia, revisão independente em superfícies sensíveis. Preferir skills existentes de engenharia, UX, pesquisa, auditoria de software e AppSec.

## Definição de pronto
Uma fatia só pode passar de planejada a verificada com implementação, teste reproduzível e evidência registrada. Browser aprovado não substitui autorização, segurança, teste de carga ou piloto. O gate de produção permanece BLOCKED até o atendimento de `docs/SEGURANCA.md` e `docs/DEPLOY-GIT.md`.
