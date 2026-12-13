# Direção visual — Celebra360 v0.2

Substitui a v0.1 (papel creme + vinho + Georgia), que funcionava mas tinha a aparência padrão de interface gerada: fundo creme, serifada de sistema, rótulos em caixa alta espaçada, cartões idênticos e um "hero" de marketing dentro do painel. Proposta de design; decisões de produto continuam com o responsável pelo projeto.

## Tese

**Bastidor neutro, palco com a cor da festa.** O painel é a coxia de quem organiza: calmo, legível, denso o suficiente para trabalhar. A identidade forte fica onde o convidado olha — convite, galeria e telão. A cor de destaque do painel não é da marca: é a do tema escolhido para o evento, então trocar o tema do convite muda o acento do painel inteiro.

Referência de material: convite impresso — papel perolado frio, tinta azul-noite, um único detalhe em hot stamping. Nada de creme, nada de terracota.

## Assinatura: o anel 360

O único elemento memorável do painel. Um anel SVG em que 360° = todos os lugares convidados, dividido em confirmados, pendentes e recusados, com a contagem regressiva no centro ("faltam 188 dias"). Responde de uma vez à pergunta que traz a pessoa ao painel: *como está a minha festa?* O mesmo anel, reduzido, é o símbolo da marca e reaparece na recepção (presentes × esperados). Não usar anéis decorativos em outros lugares.

## Cores

Neutros do sistema (fixos):

| Token | Hex | Uso |
|---|---|---|
| `--perola` | `#F2F4F7` | fundo do painel |
| `--papel` | `#FFFFFF` | superfícies |
| `--tinta` | `#16213A` | texto, ícones (azul-noite, não preto) |
| `--tinta-2` | `#566079` | texto secundário (≥ 4.5:1 sobre `--papel`) |
| `--fio` | `#D9DEE7` | divisórias e bordas |
| `--sim` / `--talvez` / `--nao` | `#1B7A55` / `#96600A` / `#B3322F` | confirmado / pendente / recusado (sempre com texto, nunca só cor) |

Acento por tema do evento (`data-theme` em `<html>`; valores do banco não mudam):

| Tema (`theme`) | Acento no painel | Convite: papel / tinta / detalhe |
|---|---|---|
| `rose` — Rosé | `#C4215E` | `#FBEEF1` / `#5A1730` / `#C4215E` |
| `green` — Jardim | `#2A7A4B` | `#EEF3E6` / `#1F3D2B` / `#2A7A4B` |
| `night` — Noite dourada | `#8A6516` | `#141A33` / `#F3E6C8` / `#C9A24B` |

Sem gradientes decorativos. Sombra só em elementos que flutuam de fato (menu, aviso, cartão do convite). Raio: 6px em controles, 12px em superfícies, 0 no convite.

## Tipografia

Duas famílias, hospedadas no próprio projeto (`public/fonts`, licença OFL, sem chamada externa em tempo de execução — muda a regra "nenhum download de fonte" da v0.1, mantendo custo zero):

- **Figtree** (variável) — toda a interface: navegação, formulários, tabelas, títulos de seção do painel. Numerais tabulares em valores e contagens.
- **Bodoni Moda** (variável, com itálico) — só onde há cerimônia: nome do evento no topo do painel, convite, telão. Nunca em títulos de seção, botões ou dados.

Escala (base 15px no painel, 17px no convite): 12 · 13 · 15 · 18 · 24 · 36 · 56 · 88. Linha 1.5 em texto, 1.05–1.15 em display. Frase em caixa normal em todos os rótulos; sem caixa alta espaçada, sem "A · B · C", sem "↗", sem ✦.

## Painel

```
┌────────┬─────────────────────────────────────────────────┐
│ ◯ cele │ 15 anos da Isabela                [Ver convite] │
│ bra360 │ sábado, 19 de junho de 2027, às 19h, Espaço …   │
│        ├──────────────────────────┬──────────────────────┤
│ Antes  │        ╭───────╮         │ Pede atenção         │
│  Início│       ╱ faltam  ╲        │ 2 convites sem resp. │
│  …     │      │ 188 dias  │       │ R$ 9.000 a pagar     │
│ No dia │       ╲         ╱        │ 3 tarefas abertas    │
│  …     │        ╰───────╯         │                      │
│ Depois │ 6 confirmados 4 pend. 2… │                      │
│        ├──────────────────────────┴──────────────────────┤
│        │ Convidados (lista)        │ Orçamento (barra)   │
└────────┴─────────────────────────────────────────────────┘
```

- Alinhamento à esquerda em tudo; centralizado só dentro do anel e no convite.
- A "Visão geral" não vende o produto para quem já está usando: sai o banner com slogan, entram o anel e a lista "Pede atenção", em que cada linha é um link para a tela que resolve.
- Números em uma faixa única com divisórias (registro), não em quatro cartões iguais.
- Navegação agrupada pelo tempo da festa: Antes, No dia, Depois/Conta. No celular vira barra inferior com 4 destinos + "Mais".
- Estados vazios dizem o próximo passo e trazem o botão que o executa.

## Convite (convidado, celular primeiro)

Cada tema é uma composição, não uma troca de cor:

- **Rosé** — capa de revista: um "15" didone enorme e vazado atrás do nome em itálico.
- **Jardim** — moldura em arco, traço botânico em SVG de linha, nome em romano.
- **Noite dourada** — azul-noite com um anel de pontos dourados (as velas) em volta do nome.

O número e os pontos derivam do título quando houver um número nele; sem número, a composição usa só o nome. Fluxo: convite → resposta em dois botões grandes ("Vou" / "Não vou poder") + contador de pessoas → enviar foto → galeria. Um único movimento orquestrado: a revelação do convite ao abrir. `prefers-reduced-motion` desliga.

## Telão

Tela cheia azul-noite, foto em `contain` com transição cruzada, nome do evento em Bodoni no rodapé. Controles só aparecem com movimento do mouse. Não redesenha o DOM inteiro a cada ciclo.

## Piso de qualidade

Foco visível, rótulos em todos os campos, alvo de toque ≥ 44px, contraste AA em texto, estados de erro e vazio escritos, sem rolagem horizontal de 360px a 1440px, `prefers-reduced-motion` respeitado. WCAG 2.2 AA é alvo, não certificação. A CSP do servidor proíbe estilo inline: valores dinâmicos vão por atributo SVG ou CSSOM, nunca `style=""`.
