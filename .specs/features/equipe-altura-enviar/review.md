# Revisão: equipe-altura-enviar

Revisor: subagente novo (Opus 5.5), que não escreveu o código. Escopo: `1e132a6` (depois de `02fd560`) e o que estava sem commit (só a linha `**Review:** sent at 1e132a6` do `request.md`). Não há `plan.md`; a régua é o `request.md` e o item 101 do `STATE.md`, pontos 4 e 5.

## Veredito

**Aprovado.** Os três critérios passam no browser, nos dois produtos, claro e escuro, 1440×900 e 390×844. Há dois achados baixos, e nenhum muda resultado: o `STATE.md` ainda dá as duas pendências como abertas, e nenhum teste automático guarda as duas regras.

## O que foi rodado

- `python -m pytest` na raiz: 1037 passed (4min38s). Mesmo número do passe de correção da R3c, como esperado: nenhum arquivo de backend ou de teste mudou.
- `cd web && npm run typecheck` (`tsc -b`): sem erro.
- O `web/dist` servido nas portas 8030 e 8031 (`index-BbbOa2nP.js`, gerado às 21:49) já tem as duas mudanças: a string `calc(100dvh - 64px - … - 66px - var(--faixa-exemplo, 0px) - var(--faixa-troca, 0px))` aparece no bundle, e o botão se comporta como o código manda (abaixo).
- Browser: Playwright em Python com o Chromium do cache. Scripts e capturas ficaram em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\542902127722\scratchpad\`, fora do repositório. Não houve stub de resposta nem cópia de banco. A única escrita nos bancos descartáveis das 8030/8031 foram as sessões de login e as trocas de pessoa da Renata para o Otávio Reis (Gestor · Financeiro) na 8031. Como o script foi importado por outro, rodou duas vezes, então houve mais trocas do que o necessário. Nenhuma pergunta foi enviada ao chat. As portas 8000/8001, o `data/switch.db` e o `.env` não foram tocados.

## Capturas

O pedido não traz captura. A comparação foi feita contra os números do item 101 (antes) e contra o produto medido na 8030 (a altura de referência).

## Critérios, um a um

Medidas: `scrollHeight` do documento contra `innerHeight`, a altura do `Flex` da tela (o de `minHeight: 460`) e os valores de `--faixa-exemplo` e `--faixa-troca` no `html`.

| Produto | Troca | Tamanho | Claro | Escuro | Flex | Faixas |
| --- | --- | --- | --- | --- | --- | --- |
| 8030 medido | não | 1440×900 | 900/900 | 900/900 | 706 | — |
| 8030 medido | não | 390×844 | 844/844 | 844/844 | 662 | — |
| 8031 exemplo | não (Otávio direto) | 1440×900 | 900/900 | 900/900 | 668 | 38 |
| 8031 exemplo | não | 390×844 | 844/844 | 844/844 | 602 | 60 |
| 8031 exemplo | sim (Renata → Otávio) | 1440×900 | 900/900 | 900/900 | 628 | 38 + 40 |
| 8031 exemplo | sim | 390×844 | 844/844 | 844/844 | 498 | 60 + 104 |

1. **Ok.** No exemplo, com e sem troca, a página não passa da janela em nenhum dos oito casos. Antes, o item 101 media 938/900 e 904/844 sem troca, e 978/900 e 1008/844 com troca. A conta bate: a fórmula antiga dava 706 e 662, e com as faixas por cima a página passava exatamente esses 38+0, 60+0, 38+40 e 60+104 px. Depois de escolher uma pessoa (lista e conversas abertas no computador, gaveta no celular), a página segue em 900/900 e 844/844. O fim do bloco fica em 852 (1440) e 804 (390) nos três cenários, com a mesma margem de baixo do medido. As capturas `et-dark-390.png` e `eq-aberta-step1-1440.png` mostram o layout inteiro, sem corte.
2. **Ok.** Em 390 px (claro e escuro), o botão tem `aria-label="Enviar"`. A árvore de acessibilidade mostra `button "Enviar"`, e `getByRole("button", { name: "Enviar", exact: true })` acha um. O botão fica habilitado depois de digitar. Em 1440 não há `aria-label`, e o texto visível "Enviar" continua (ver a observação 1).
3. **Ok.** Na 8030, sem faixas, o `Flex` tem 706 px (1440×900) e 662 px (390×844). São os valores exatos da fórmula de antes (`100dvh − 194` e `100dvh − 182`), porque `var(--…, 0px)` cai em 0 quando a variável não existe (`fe` e `ft` vazios na 8030).

## Pedido, frase por frase

- "no exemplo, "Equipe" passa da janela … porque `Equipe.tsx:188` não desconta `--faixa-exemplo` nem `--faixa-troca`": corrigido em `web/src/pages/Equipe.tsx:188-190`, nos dois ramos (celular e computador), do mesmo jeito que `web/src/pages/Chat.tsx:463`, como a decisão do `request.md` pede. Medido no browser (tabela acima).
- "no celular, o botão de enviar do chat só tem o ícone, sem nome acessível": corrigido em `web/src/pages/Chat.tsx:619`, com `aria-label={mobile ? "Enviar" : undefined}`, preso à mesma variável `mobile` que esconde o texto. A regra "o nome só no celular" da decisão é cumprida.
- "Mudança de dois arquivos, sem porta sem volta: sem `plan.md`": confere. O commit mexe em `Chat.tsx`, `Equipe.tsx` e no `request.md`. É uma mudança cirúrgica: fora as linhas da regra, só o comentário de `Equipe.tsx:187`, que passou a citar as faixas.
- O revisor rodou, que é o que o CLAUDE.md exige mesmo sem `plan.md`.

## Testes: falhariam se a regra estivesse errada?

Nenhum teste cobre as duas regras. A suíte é Python, e o front não tem script de teste (`web/package.json` só tem `dev`, `build`, `typecheck` e `preview`). Nenhum arquivo em `tests/` cita `Equipe.tsx`, `Chat.tsx`, `--faixa-exemplo` ou `--faixa-troca`. Se alguém tirasse o desconto ou o `aria-label`, os 1037 testes continuariam passando. A única prova é o uso no browser, feito acima. É o mesmo nível de garantia que o chat já tinha para `--faixa-*` desde a AD-074, então não é uma regressão desta rodada. Fica como achado 2.

## Achados

1. **Baixo: o `STATE.md` não registra a rodada.** O item 101, pontos (4) e (5), ainda lista as duas pendências como abertas, e não há item novo dizendo que `1e132a6` as fechou, o que foi rodado e o que ficou sem verificar. O CLAUDE.md ("Fim da sessão") pede isso no `plan.md`, no `review.md` ou no `STATE.md`. Este `review.md` registra a verificação, mas a próxima sessão que ler o `STATE.md` vai achar as duas como abertas.
2. **Baixo: sem teste automático para as duas regras.** Evidência na seção acima. Se a pendência voltar (por exemplo, numa tela nova com altura fixa que não desconta as faixas), só o uso no browser vai pegar. Não precisa de conserto nesta rodada. Se o autor quiser essa guarda, ela vive num teste de browser, e isso é uma decisão dele.

## Observações (fora do pedido, não são achados desta rodada)

1. Em 1440, o nome acessível do botão é "send Enviar", não "Enviar": o ícone do `@ant-design/icons` entra com `role="img"` e `aria-label="send"`, e o leitor de tela lê os dois. A decisão do `request.md` ("no computador o texto visível já dá o nome") vale, porque o nome contém o rótulo visível, mas o "send" em inglês vem de antes e aparece em todo botão com ícone e texto.
2. O `minHeight: 460` de `Equipe.tsx:225` ainda faz a página passar da janela em celular mais baixo. Em 390×667 no exemplo sem troca, o `scrollHeight` deu 702/667 (o Flex parou nos 460). No medido, deu 667/667. Isso fica fora dos tamanhos do critério 1 (844) e vem de antes.
3. Os comentários de `web/src/components/Shell.tsx:72` e `web/src/components/Exemplo.tsx:18` ainda dizem que só "o chat" (e a casca) desconta as faixas. Agora a "Equipe" também desconta. O commit não mexeu neles, o que está de acordo com a regra da mudança cirúrgica.

## Sem verificar

- Firefox, WebKit e um leitor de tela de verdade (só a árvore de acessibilidade do Chromium).
- O botão em `loading` (pergunta pendente), porque nenhuma pergunta foi enviada. Pelo código, o `aria-label` não depende de `loading` e continua lá.
- Larguras entre 390 e 1440 (o ponto de quebra `lg`). Pelo código, o `aria-label` e o texto usam a mesma variável `mobile`, então não há largura em que o botão fique sem nome.
