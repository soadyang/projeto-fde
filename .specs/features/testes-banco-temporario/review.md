# Review - testes-banco-temporario

Revisor: subagente novo, modelo forte (Fable 5.2), em 08/12/2026. Não escreveu o código. Revisado: o que está fora do commit sobre `75fcb23` (`tests/conftest.py`, `tests/test_limits.py`, `tests/test_banco_da_suite.py` e o `request.md`); não há commit depois de `75fcb23`. A spec é o `request.md`, sem plano. Nenhum código, teste ou dado do repositório foi alterado nesta revisão; o único arquivo escrito é este.

## Veredito

**Aprovado, com ressalvas. Nenhum bloqueador.**

A mudança faz o que o pedido pede: o `tests/conftest.py` aponta `SWITCH_DB_PATH` para um arquivo temporário antes de qualquer importação de `switch.api`, o teste novo falha em `75fcb23` e passa com a mudança, e a suíte inteira, rodada numa cópia com um registro de toda abertura de arquivo, não abre `data/switch.db` nenhuma vez (antes abria três). A suíte passa com 526 testes.

Ficam dois achados baixos de teste (B1 e B2: duas regras que a mudança cumpre mas que nenhum teste segura numa rodada comum) e as saídas ainda por escrever (O1 e O2).

## Como foi conferido

Tudo rodado em cópias descartáveis no scratchpad (`git archive HEAD` mais os três arquivos de teste fora do commit, conferidos por hash contra os do repositório), com `TEMP` apontado para uma pasta do scratchpad fora da cópia. Nada foi rodado no repositório, `data/switch.db` não foi aberto, lido nem consultado, e nenhuma cópia tinha esse arquivo no começo (ele está no `.gitignore`).

- Cópias: `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\492807336659\scratchpad\rev\base` (o `75fcb23` mais só o teste novo), `C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\492807336659\scratchpad\rev\novo` (com a mudança) e `mutB`, `mutC`, `mutD` na mesma pasta (mutantes).
- Registro de abertura: um plugin de pytest só da revisão (`C:\Users\Yang Oliveira\AppData\Local\Temp\claude\s\492807336659\scratchpad\rev\plug\auditoria.py`, carregado com `-p auditoria`, antes do `conftest.py`) que usa `sys.addaudithook` e anota todo `open` e todo `sqlite3.connect` cujo caminho, resolvido, é o `data/switch.db` da cópia.

| Rodada | Resultado | `data/switch.db` na cópia | Aberturas registradas |
| --- | --- | --- | --- |
| `base`, suíte inteira | 1 falha (o teste novo), 525 passam | criado (57 344 bytes) | 3: uma na importação de `switch.api` (`store.py:42`, durante a coleta) e duas em `test_migration_keeps_the_four_real_events` (`test_limits.py:151` e `:202` do `75fcb23`) |
| `novo`, suíte inteira | 526 passam | não existe | nenhuma |
| `novo`, `test_banco_da_suite.py` e `test_limits.py`, com `SWITCH_DB_PATH=data/switch.db` vindo de fora | 13 passam | não existe | não medido com o plugin |

A pasta temporária do `conftest.py` (`switch-suite-*`) não sobrou em `TEMP` depois de nenhuma rodada: o `atexit` apagou, também no Windows.

## O pedido, frase a frase

- "em .specs/features/testes-banco-temporario/, com o request.md primeiro": o arquivo existe, com o texto do autor e o achado de origem. A ordem em que foi escrito não dá para conferir, porque nada está commitado. Inferido.
- "sem plan.md (até três arquivos)": são quatro arquivos. O `request.md` registra a pergunta e a resposta do autor ("Tirar essa parte (Recomendado)"), com o quarto arquivo dito na recomendação. Aceito como decisão do autor (O3).
- "O tests/conftest.py passa a apontar SWITCH_DB_PATH para um arquivo temporário antes de qualquer importação de switch.api": feito, `tests/conftest.py:10-12`, antes do `import pytest` e dos `import switch.*` do próprio arquivo. Verificado: na cópia `novo` o app da importação usa o arquivo temporário e a suíte não cria `data/switch.db`.
- "para que python -m pytest não abra data/switch.db": verificado na tabela acima, pelos dois caminhos que existiam (a importação e o teste da migração).
- "Comece por um teste que falha hoje": `tests/test_banco_da_suite.py` falha em `75fcb23` (`assert caminho != BANCO_DA_DEMO`) e passa com a mudança. Verificado. Que ele foi escrito antes do `conftest.py` não dá para conferir.
- "prove que a suíte deixou de abrir o banco da demo": a prova não está escrita em arquivo nenhum da rodada (O1). A que esta revisão rodou está acima.
- "Não toque em data/switch.db, no Compose nem na porta 8000", "não faça pergunta paga a modelo", "a regra das rotas, do limite, do registro e da frase de segurança não se reabre", "dado de pessoa é sintético": o diff só mexe em `tests/`. `switch/` não muda. Do `test_limits.py` saíram só as três passagens que liam o banco da máquina; a migração continua provada na cópia de `tmp_path` com as quatro linhas (367, 375, 675, 733), o `CHECK` novo e as colunas. Nenhuma asserção de limite saiu. Os dados são os de `empresa.ficticia`.
- "Depois mande a revisão a um subagente novo no Fable 5.2, com o request.md como única spec": é esta.
- "as linhas **Fix pass:** e **Review:** nos arquivos de cada rodada e um item novo na 'Próxima sessão' do STATE.md": a `**Review:**` está escrita; a `**Fix pass:**` está vazia, como se espera antes do passe; o item do `STATE.md` ainda não existe (O2).
- Nomes da origem: a procura do `CLAUDE.local.md` nos quatro arquivos não achou nada.

## Cada regra e o teste dela

| Regra da spec | Teste | Falha se a regra estiver errada? |
| --- | --- | --- |
| O app montado na importação de `switch.api` não usa `data/switch.db` | `test_o_app_da_importacao_nao_usa_o_banco_da_demo` | Sim. Falha no `75fcb23` (`base`) e no mutante `mutD` (um `import switch.api` no `conftest.py` antes da atribuição). |
| A atribuição vale "sempre, mesmo que a variável já venha definida de fora" | o mesmo | Só se alguém rodar com a variável apontada para o banco da demo. Numa rodada comum, não (B1). |
| A suíte não abre `data/switch.db` por nenhum outro caminho | nenhum | Não (B2). |
| A pasta temporária é apagada no fim do processo | nenhum | Não há teste; conferido à mão nas rodadas. Não peço teste para isso. |

## Achados

### B1 (baixa, teste): a regra "mesmo que a variável venha de fora" não tem teste que falhe numa rodada comum

- Spec, decisão de execução: o `conftest.py` aponta `SWITCH_DB_PATH` para o temporário "sempre, mesmo que a variável já venha definida de fora: assim nem um `SWITCH_DB_PATH=data/switch.db` no terminal faz a suíte abrir o banco da demo".
- Mutante `mutB`: `os.environ["SWITCH_DB_PATH"] = ...` trocado por `os.environ.setdefault("SWITCH_DB_PATH", ...)` em `tests/conftest.py:11`. Sem variável de fora, `tests/test_banco_da_suite.py` passa (1 passed). O mutante só cai quando a rodada vem com `SWITCH_DB_PATH=data/switch.db` (1 failed, e o arquivo é criado na cópia).
- O teste afirma onde o banco não está (`!= BANCO_DA_DEMO`, fora da raiz). Com `setdefault` e a variável apontada para um arquivo qualquer fora do repositório, como as rodadas desta sessão faziam com o scratchpad, ele também passa.
- Sugestão: o teste afirmar também onde o banco está, por exemplo que a pasta do arquivo é a que o `conftest.py` criou (o nome começa com `switch-suite-`, ou o caminho é igual a `os.environ["SWITCH_DB_PATH"]` e está sob `tempfile.gettempdir()`). Assim o mutante cai sempre que houver variável de fora, não só quando ela aponta para o banco da demo. Cabe no mesmo arquivo.

### B2 (baixa, teste): nenhum teste segura o segundo caminho, o de um teste que lê `data/switch.db` direto

- O pedido é que `python -m pytest` não abra `data/switch.db`. A resposta do autor no meio do caminho tirou o segundo caminho (`LIVE` em `test_limits.py`), e a rodada `novo` mostra que ele saiu. Mas o teste novo só olha o app da importação.
- Mutante `mutC`: o `test_limits.py` do `75fcb23` de volta, com o `conftest.py` novo. Na cópia sem `data/switch.db`, o teste da migração quebra (`no such table: usage_events`), que foi como o construtor achou o caminho. Com um `data/switch.db` sintético de quatro eventos na cópia, que é a situação da máquina do autor, passam os 13 testes de `test_banco_da_suite.py` e `test_limits.py`, e o plugin registra duas aberturas do arquivo. Ou seja: na máquina onde o banco existe, uma leitura dessas volta sem nenhum teste avisar.
- Hoje não há essa leitura: a procura por `data/` e `switch.db` em `tests/` só acha `tests/test_medicao.py:134`, que monta o caminho depois de `monkeypatch.chdir(tmp_path)` e portanto cai em `tmp_path` (confirmado pelo registro: nenhuma abertura).
- Sugestão, para o autor decidir: (a) deixar como está e registrar que a garantia do segundo caminho é a rodada com registro de abertura, não um teste; ou (b) uma guarda no `conftest.py` com `sys.addaudithook` que falha quando um `sqlite3.connect` ou `open` aponta para `data/switch.db` da raiz. A (b) é mais código de teste do que o pedido descreve; recomendo a (a) agora e a (b) junto da decisão do banco da demo (item 28 (c) citado no `request.md`).

## Observações

- **O1. A prova pedida não está escrita.** O pedido diz "prove que a suíte deixou de abrir o banco da demo". O `request.md` conta que a suíte rodou numa cópia sem `data/switch.db`, mas não traz o resultado depois da mudança (quantos passam, que o arquivo não foi criado). A linha `**Fix pass:**` é o lugar para isso; os números desta revisão podem ser citados.
- **O2. Saídas ainda por escrever.** A `**Fix pass:**` do `request.md` e o item novo da "Próxima sessão" do `.specs/STATE.md` (o último é o 49). O M1 de origem também sugeria registrar no `STATE.md` que as rodadas anteriores abriram o banco da demo, contra o que os itens 46 a 48 dizem; isso continua sem registro.
- **O3. Quatro arquivos sem `plan.md`.** O limite do `CLAUDE.md` é três. A exceção está escrita no `request.md` com a resposta do autor. Registro, sem pedir mudança.
- **O4. `test_migration_keeps_the_four_real_events`** continua com "real" no nome, embora agora só use a cópia sintética. É nome vizinho à mudança; fica como está.
- **O5.** A pasta temporária é criada na importação do `conftest.py`, portanto também num `--collect-only`, e some no fim do processo. Sem efeito conhecido.
- **O6.** O comentário de `tests/conftest.py:7-9` e a docstring do teste novo dizem o motivo e não citam nome da origem.

## O que não foi verificado

- Nada foi rodado no repositório em si, por regra desta revisão. As cópias têm os mesmos arquivos (hash conferido nos três de teste), mas não têm `data/switch.db`; o caso "o arquivo existe" foi simulado só no `mutC`, com um banco sintético.
- O estado atual de `data/switch.db` (data de modificação, colunas) não foi olhado.
- A Parte 1 do pedido (`75fcb23`) está fora desta revisão.
- O registro de abertura cobre `open` e `sqlite3.connect`. Um `os.stat` ou `Path.is_file()` no arquivo não gera evento e não apareceria; nenhum dos dois abre o banco.
