# Revisão: case-pdf-20261214

Revisor: subagente novo, que não escreveu a mudança. Commit revisado: `cae6a1e` (pai `d75e9ad`, tag `v1.0`). Branch em que o commit está: `entrada-showcase` (só local; `main` e `origin/main` continuam em `d75e9ad`).

## Veredito

**Aprovado, com observações.** O pedido ("gera de novo o docs/06-case.pdf") foi cumprido: o PDF novo tem as duas frases que faltavam, o texto bate com o `docs/06-case.md`, o layout segue o do PDF anterior e não há caminho local nem nome de terceiro. Nenhum achado bloqueia. Os achados abaixo são baixos ou informativos.

## O que foi rodado

Arquivos temporários em `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\003605215739\scratchpad\revisor\`.

- `git show d75e9ad:docs/06-case.pdf` e `git show cae6a1e:docs/06-case.pdf` extraídos; o PDF do commit é idêntico (`cmp`) ao da árvore de trabalho.
- pypdf: texto do PDF novo contra o `.md`, palavra a palavra (razão 0,9975; as únicas diferenças são artefato da minha normalização de pontuação em volta de `v1.0,` e `maquina.md.`). A quebra `gemini-4-` / `carbon` existe nos dois PDFs.
- pypdf: texto do PDF antigo contra o novo. Entram as frases da seção 6 ("Com o servidor do resultado, são 105 pessoas (52,5%): a T4 reservada da meta de ROI, abaixo.") e da seção 7 (T4 reservada a R$ 2.183,76 (US$ 385,17), ROI de 12,7%, payback no 9º mês, "se uma T4 bastar, o que não foi medido", e a menção a `docs/pesquisa-custo-maquina.md`). Sai o cabeçalho "Premissa Valor Tipo" repetido no topo da página 3. O resto é só reflow de linhas.
- Espaço não separável: o PDF novo tem 28 NBSP (15 depois de "R$", 13 depois de "US$") e nenhum "R$ " ou "US$ " com espaço comum; nenhuma linha termina em "R$" ou "US$". O PDF antigo não tinha nenhum NBSP e tinha uma linha terminada em "= R$" (seção 1).
- Metadados: Title "Case", Creator Edge 159 headless, Producer Skia/PDF m159, datas de 14/12. Bytes brutos e streams descomprimidos sem `Users`, `file:`, `Temp`, `scratchpad`, `C:\`, `C:/`, `Yang`, `Oliveira` nem `http`. Nenhuma anotação de link (link impresso como texto, igual ao anterior).
- Layout: 3 páginas nos dois, A4 (595 × 841,9 pt), margem esquerda em 51 pt (18 mm), as mesmas três fontes (Segoe UI, Segoe UI Bold, Consolas) e os mesmos tamanhos (10,5; 9,5 nas tabelas; 13 e 18 nos títulos; 9 no código), entrelinha de 15 pt. As páginas começam nos mesmos blocos ("Papel Quem" na 2, "Premissa Valor Tipo" na 3). Diferenças pequenas: o título está 6 pt mais alto na página 1 e as linhas cabem um pouco mais de texto, o que muda algumas quebras.
- `git show cae6a1e` procurado pelos termos da origem listados nas instruções locais do autor: nenhum.
- `python -m pytest tests/test_entregas.py tests/test_readme.py tests/test_relatorio_impacto.py tests/test_docs_tag.py -q`: 55 passed, 1 warning. Bate com o item 127.

## O que foi só lido

`CLAUDE.md`, `.claude/skills/tlc-spec-lean/references/review.md`, `request.md`, os itens 89 e 127 do `.specs/STATE.md`, a mensagem do commit e os testes que citam o case. O PDF não foi aberto visualmente (não há renderizador de PDF instalado); a comparação de layout foi feita pelas posições, fontes e tamanhos que o pypdf lê.

## Achados

1. **Baixa. `request.md` sem a linha `**Review:**`.** Onde: `.specs/features/case-pdf-20261214/request.md`. O `references/review.md` pede essa linha no `request.md` quando a rodada pula o plano, e a rodada anterior do mesmo tipo (`case-arredondamento/request.md:9`) tem. Correção: acrescentar `**Review:** sent at cae6a1e; aprovado com observações, em review.md` e, depois do passe, a linha `**Fix pass:**`.

2. **Baixa. Nenhum teste prende o PDF ao `.md`.** Onde: `tests/test_entregas.py:101`, que só confere os bytes `%PDF-`. Foi essa lacuna que deixou o PDF da `v1.0` sem as duas frases (problema 6 da revisão de 13/12), e nada impede que aconteça de novo na próxima mudança do `.md`. Correção sugerida, para uma rodada própria (sai do escopo deste pedido): um teste que extrai o texto do PDF e confere frases-chave do `.md`, ou o texto inteiro normalizado. O pypdf teria de entrar como dependência de teste; isso é decisão do autor.

3. **Baixa. O registro no item 127 diz menos do que mudou.** Onde: `.specs/STATE.md`, item 127, "só as duas frases novas e o cabeçalho de tabela". Em palavras isso é verdade, mas o PDF novo também corrige o espaço não separável: o da `v1.0` não tinha nenhum e quebrava a linha em "= R$" / "34.017,60", ao contrário do que o item 89 registra. Correção: uma frase no item 127 dizendo que o PDF da `v1.0` não tinha o espaço não separável e que este tem (28 ocorrências, nenhuma linha terminada em moeda).

4. **Informativo. Frase sobre a assinatura.** Onde: item 127, "A assinatura do autor vale para este PDF". Lida sozinha, parece afirmar que o autor já assinou. Se o sentido é "este é o PDF a assinar", vale escrever assim, como no item 89.

5. **Informativo. Branch.** O commit está só em `entrada-showcase`, local; `main` está em `d75e9ad`. Mover a tag `v1.0` para `cae6a1e` sem trazer o `main` junto deixa a tag fora do `main`. Como `main..cae6a1e` é só este commit, o `main` avança sem merge. Isso fica para o mesmo sim do autor que move a tag (AD-097). O prompt de revisão citava a branch `vitrine-camadas`; o commit não está nela.

6. **Informativo. Diferença de layout pequena.** Título 6 pt mais alto e linhas um pouco mais longas que no PDF anterior; fontes, tamanhos, entrelinha, margem, número de páginas e quebras de página iguais. Não pede correção.
