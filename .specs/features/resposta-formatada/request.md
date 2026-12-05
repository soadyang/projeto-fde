# Request

Recebido em 2026-12-04. Texto do usuário, sem alteração. Nenhuma captura veio junto.

---

pode deixar de pé e seguir com o recomendado

---

Nota da sessão (não é texto do usuário): o pedido responde ao item 28 da "Próxima sessão" do `.specs/STATE.md`, achado (a). Com os modelos de verdade, os dois provedores (`local-qwen` e `strong-gemini`/`cheap-gemini`) respondem em Markdown, e `web/src/components/Turno.tsx:89` escreve a resposta como texto (`pre-wrap`), com `**`, `#` e `-` à vista, no chat e na leitura do gestor. A recomendação dada ao autor, e aceita com esta frase, foi mostrar a resposta formatada numa mudança pequena com o revisor. Sem porta sem volta e sem `plan.md`; este arquivo é a spec da revisão.

Escolha da sessão, com o motivo: nenhuma dependência nova. O antd não oferece leitor de Markdown, e uma biblioteca a mais muda a stack que o `CLAUDE.md` fixa (React + `antd` + `motion` + `@ant-design/charts`), o que é decisão do autor. A resposta é montada por um componente próprio que só cria elementos React e componentes do antd, sem `dangerouslySetInnerHTML`.

1. A resposta do turno, no chat e na leitura do gestor (`TurnoView`), sai formatada: `**negrito**` e `__negrito__` em negrito; `*itálico*` e `_itálico_` em itálico; `` `código` `` como código; linhas que começam com `#` a `######` como título; linhas `-`, `*` ou `+` como lista com marcadores; linhas `1.` como lista numerada, começando no número escrito; itens com recuo como lista dentro do item anterior; bloco entre ` ``` ` como código, sem formatar o que está dentro; `---` sozinho na linha como separador. Linha em branco separa parágrafos; quebra de linha simples dentro do parágrafo continua quebra de linha.
2. Nenhum caractere de marcação dos casos do item 1 fica à vista na resposta formatada. Texto que não é marcação (um `*` sozinho, `snake_case`, `2 * 3`) aparece como está.
3. Nenhum HTML vindo da resposta é interpretado: `<b>x</b>` ou `<script>` aparecem como texto. Link em Markdown `[texto](url)` aparece como texto, sem virar link clicável.
4. A pergunta da pessoa (`Pergunta`) continua como texto, sem formatação.
5. Os tokens do tema continuam: nada de cor solta; o título da resposta não é maior que o título da conversa; o código usa o estilo de código do antd.
6. Prova no browser, com o Compose e as respostas de verdade que já estão no banco da demo: as conversas da Carla Nunes (plano detalhado, análise de riscos, CPF, PDF) e a leitura do gestor do Jurídico, em 1440 px claro e escuro e em 390 px claro e escuro, sem `**` nem `#` à vista e sem erro no console. Nenhuma pergunta paga nova é feita para isso.
7. A regra das rotas, do limite, do registro e da frase de segurança não muda; o `switch` e os testes ficam fora do diff.

**Review:** sent at 5304cc9
**Fix pass:** done - o revisor deu "pronta, com três achados baixos" (`review.md`); os sete itens passavam, com as respostas de verdade em 1440 e 390 px, claro e escuro, no chat e na leitura do gestor. Os três achados foram corrigidos em `web/src/components/Resposta.tsx`: B1, `***x***` sai em negrito e itálico, sem asterisco à vista; B2, o parágrafo é formatado inteiro, e um negrito que atravessa a quebra de linha não deixa mais `**` à vista (a quebra continua quebra); B3, o `__` só abre fora de palavra e o conteúdo dele não contém outro `__`, então `window.__xss=1 e window.__xss=2` fica como está e só `__isto__` vira negrito. Verificado: `tsc -b` e o build passam; os três casos por stub no browser, primeiro no Vite e depois na imagem nova do `switch`; as respostas de verdade da Carla e a leitura do gestor de novo nos quatro modos, sem marcação à vista, sem link, sem HTML interpretado e sem erro; o turno de borda da rodada com os mesmos resultados. Ficaram como estavam, como o revisor anotou sem pedir correção: tabela em Markdown com as barras à vista, `#` sozinho na linha e `- ` sem texto. Continua sem teste automático: o `web/` não tem executor de teste, e adotar um (Vitest) é dependência nova, decisão do autor.
