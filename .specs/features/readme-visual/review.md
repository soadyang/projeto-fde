# Revisão: README visual

Revisor: subagente novo (Opus 5.5), que não escreveu o código. Data: 15/12/2026. Escopo: os commits `a419538`, `02793e8` e `6989db9` (S1 a S3), sem o `f0bd937`, que é de outra sessão. A S4 (descrição e tópicos do repositório) ainda não tinha sido feita.

## Veredito

**Aprovado com ressalvas.** Um achado importante e cinco nits. O importante e quatro nits foram corrigidos no passe de correção; um nit fica como está.

## O que o revisor rodou

- `python -m pytest -q tests/test_readme.py`: 19 passed.
- Leu o diff, abriu as duas PNG (1440x900, sem metadado além de IHDR/IDAT/IEND) e o código dos dois SVGs; comparou com `switch/router.py`, `litellm/config.yaml`, `docker-compose.yml` e o schema em `switch/store.py`.
- Passou os links de `docs/README.md` por um parser CommonMark: os 21 destinos saem bem formados, inclusive os nomes com espaço, acento e `·`.

Só deduzido, sem rodar: a renderização no próprio GitHub; a medida do texto dentro das caixas dos SVGs (foi conta à mão).

## Achados

| # | Severidade | Onde | Achado | Passe de correção |
| --- | --- | --- | --- | --- |
| 1 | importante | `docs/diagramas/arquitetura.svg`, caixa SQLite | O subtítulo "registro sem o texto" dava a entender que o banco não guarda texto; a tabela `turns` guarda pergunta, resposta e anexo, e só o registro (`usage_events`) fica sem texto | corrigido: "conversas e registro", conferido no navegador |
| 2 | nit | `tests/test_readme.py`, critério 11 | Só três arquivos tinham o grupo conferido, e uma linha sem descrição passava | corrigido: "Entrega da banca" e "Processo" conferidos por inteiro, e linha sem "O que é" falha |
| 3 | nit | README, critério 5 | Nenhum teste conferia o texto alternativo; `![](...)` passava | corrigido: `test_every_image_in_the_readme_has_alt_text` exige as quatro imagens com texto de cinco palavras ou mais |
| 4 | nit | `tests/test_readme.py`, critérios 2 e 8 | Os testes procuravam só `](caminho)`, e um link comum no lugar da imagem passava; o "logo depois" do critério 2 não era conferido | corrigido: as seções precisam ter exatamente as imagens locais esperadas, e entre o selo e a nota de dados fictícios só pode haver as duas imagens |
| 5 | nit | README, texto alternativo do chat | O texto dizia "visto por uma colaboradora", mas a captura mostra a faixa da administradora usando "Trocar de pessoa"; o título da conversa sai cortado na tela | corrigido no texto alternativo; o título cortado é como a tela mostra e fica |
| 6 | nit | `imagens_que_faltam` | No Windows, `Path.is_file()` não diferencia maiúscula de minúscula | fica: o CI roda no Linux e pega o erro |

Sobre a S4, o revisor lembrou que `gh repo edit` muda a página do repositório e pede um sim para aquele ato. O sim está no item 163 do STATE e no pedido desta sessão.

## Conferido sem achado

Critérios 1, 2, 3 (fora o achado 1), 4, 7, 8, 9, 10, 11, 12, 13 e 14. `rotas.svg` segue a ordem de `decide()` e os modelos batem com `litellm/config.yaml`. O índice cobre os 20 arquivos que o git leva em `docs/`, um por grupo, e as descrições batem com o começo de cada arquivo. Nenhum nome de terceiro no diff.
