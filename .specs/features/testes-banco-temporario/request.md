# Request - testes-banco-temporario

Recebido em 2026-12-08, numa sessão com o modelo padrão (Opus 5.5). O pedido do autor cobre duas partes; esta mudança é a Parte 2. Texto do autor, sem alteração.

---

> /tlc-spec-lean
>
> Passe de correção do cadastro de pessoas (.specs/features/cadastro-pessoas/) e, em seguida, uma mudança pequena à parte. Rode no Opus 5.5, pela AD-004: é execução. Se a sessão abriu no Fable 5.2, avise antes de começar. O main está em daf4c41, igual ao GitHub, com a árvore limpa.
>
> Leia o .specs/STATE.md (AD-004, AD-040, AD-041, AD-050, AD-051, AD-052 e o item 49 da "Próxima sessão"), o CLAUDE.md, e o request.md, o plan.md (as linhas **Settled mid-build:** e **Review:**) e o review.md da feature.
>
> Parte 1, o passe de correção, um só, sem segunda revisão:
> - B1: tests/test_pessoas.py:237-242 passa a desativar a pessoa antes de tentar criar outra com o mesmo e-mail. Prove que o teste falha com a mutação do review.md (a checagem de repetido ignorando desativadas) numa cópia no scratchpad, e passa sem ela.
> - B2: o cabeçalho da conversa aberta em "Conversas da equipe" (web/src/pages/Equipe.tsx:161) mostra a marca MarcaDesativada, só no front, com a lista de GET /api/equipe que a tela já carregou. Use a tela no browser em 1440 e 390 px, claro e escuro.
> - B3 e o critério 34 já estão decididos e escritos no plano; não mexa neles. As observações O1 a O7 do review.md ficam como estão.
> - Escreva a linha **Fix pass:** do plan.md e faça o commit.
>
> Parte 2, mudança à parte, sem plan.md (até três arquivos), em .specs/features/testes-banco-temporario/, com o request.md primeiro: o M1 do review.md. O tests/conftest.py passa a apontar SWITCH_DB_PATH para um arquivo temporário antes de qualquer importação de switch.api, para que python -m pytest não abra data/switch.db. Comece por um teste que falha hoje e prove que a suíte deixou de abrir o banco da demo. Depois mande a revisão a um subagente novo no Fable 5.2, com o request.md como única spec, e faça o passe de correção dela.
>
> Restrições: não faça pergunta paga a modelo. Não toque em data/switch.db, no Compose nem na porta 8000; até a Parte 2 fechar, rode a suíte com SWITCH_DB_PATH apontado para um arquivo no scratchpad. A regra das rotas, do limite, do registro e da frase de segurança não se reabre. Dado de pessoa é sintético. Toda pergunta para mim vem com a sua recomendação e o motivo.
>
> Saída: as linhas **Fix pass:** e **Review:** nos arquivos de cada rodada e um item novo na "Próxima sessão" do STATE.md. Commit e push seguem a AD-040, um commit por parte, com a mensagem em pt-BR passada pela humanizer e a procura dos nomes da origem no stage. Nada de tag, pull request ou deploy sem um sim para aquele ato.
>
> Ao terminar, diga os próximos passos: o que depende de mim, o que vem em seguida e em qual modelo.

## O achado de origem

M1 do `.specs/features/cadastro-pessoas/review.md`: `switch/api.py` monta `app = create_app(db_path=os.environ.get("SWITCH_DB_PATH", "data/switch.db"), ...)` na importação do módulo, e `create_app` chama `store.init()` e `store.seed_passwords(...)` na hora. Todo arquivo de teste importa `switch.api`, e `tests/conftest.py` não definia `SWITCH_DB_PATH`; então cada `python -m pytest` na raiz abria e inicializava o banco da demo.

## Decisões de produto

Nenhuma aberta. A decisão de fazer a mudança, como mudança à parte e fora do plano do cadastro, é do autor em 08/12/2026 ("vamos seguir com seu recomendado.", na linha **Settled mid-build:** de `.specs/features/cadastro-pessoas/plan.md`, ponto M1). O resto é de execução e ficou assim:

- O `tests/conftest.py` cria uma pasta temporária e aponta `SWITCH_DB_PATH` para um arquivo dentro dela sempre, mesmo que a variável já venha definida de fora: assim nem um `SWITCH_DB_PATH=data/switch.db` no terminal faz a suíte abrir o banco da demo. A pasta é apagada quando o processo do pytest termina.
- `switch/api.py` não muda.

## Resposta do autor no meio do caminho

Em 08/12/2026, depois do `conftest.py`, a suíte inteira numa cópia sem `data/switch.db` mostrou um segundo caminho até o banco da demo: `tests/test_limits.py::test_migration_keeps_the_four_real_events` lê `data/switch.db` de propósito (`LIVE`), confere que os quatro primeiros eventos têm 367, 375, 675 e 733 tokens e, no fim, que não mudaram; sem o arquivo, o `sqlite3.connect` cria um banco vazio e o teste quebra. A migração em si já é provada numa cópia com as mesmas quatro linhas. Perguntado o que fazer com a parte que lê o banco da demo, com três opções e a recomendação de tirá-la (o teste segue provando a migração na cópia, a suíte para de abrir o banco de vez, e a conferência do dado da máquina fica para a decisão do banco da demo, item 28 (c); são quatro arquivos, um a mais que o limite de três), o autor respondeu: "Tirar essa parte (Recomendado)".

**Review:** sent at 75fcb23, com a mudança ainda fora do commit (`tests/conftest.py`, `tests/test_banco_da_suite.py`, `tests/test_limits.py` e este arquivo), para a Parte 2 sair num commit só. Em 08/12/2026, subagente novo no Fable 5.2, com este arquivo como única spec: aprovado, com ressalvas, nenhum bloqueador; relatório em `review.md`. A suíte com a mudança passa e não abre `data/switch.db` nenhuma vez, contra três aberturas no `75fcb23` (uma na importação de `switch.api`, duas em `test_migration_keeps_the_four_real_events`), medidas por ele numa cópia com `sys.addaudithook`. Achados: B1 (baixa) a regra "mesmo que a variável venha de fora" não tinha teste que falhasse numa rodada comum (o mutante `setdefault` sobrevivia); B2 (baixa) nenhum teste segura um teste futuro que volte a ler `data/switch.db` direto, com a recomendação de deixar e registrar agora e decidir uma guarda no `conftest.py` junto do banco da demo (item 28 (c)); O1 e O2, a prova e o item do `STATE.md` por escrever; O3 e O4 sem correção pedida.
**Fix pass:** done - em 08/12/2026, no Opus 5.5. B1: `tests/test_banco_da_suite.py` ganhou `test_o_conftest_aponta_para_a_pasta_dele_mesmo_com_a_variavel_de_fora`, que afirma que o `app` usa o `SWITCH_DB_PATH` do processo e que a pasta é a `switch-suite-*` do `conftest.py`. Ele cai com o mutante `setdefault` e a variável vinda de fora, e passa sem o mutante. Ao rodar a suíte inteira, esse teste achou um defeito da própria mudança: `tests/test_pessoas.py` e `tests/test_session.py` fazem `from tests.conftest import FROZEN_NOW`, o que executa o `conftest.py` de novo com outro nome de módulo, cria uma segunda pasta e troca a variável depois de o `app` estar montado (as duas pastas eram temporárias e apagadas, então o banco da demo seguia fora). O bloco do `conftest.py` passou a valer uma vez por processo, marcado por `SWITCH_SUITE_PID`; os dois arquivos que importam não mudaram. B2: sem mudança no código, pela recomendação do revisor; a guarda com `sys.addaudithook` fica como opção para o autor junto do item 28 (c). O3 e O4 ficaram como estão. A prova (O1): numa cópia do repositório no scratchpad sem `data/switch.db`, o primeiro teste falhava em `75fcb23` e a cópia ganhava um `data/switch.db` só pela importação; com a mudança, `python -m pytest` passa com 527 sem a variável e com `SWITCH_DB_PATH=data/switch.db` vindo de fora, sem criar `data/switch.db` e sem deixar pasta `switch-suite-*`. No repositório, com `SWITCH_DB_PATH` no scratchpad, 527 passando, e `data/switch.db` com a mesma data (07/12/2026 21:15:13) e o mesmo tamanho (86016 bytes) antes e depois, conferidos só por `stat`. O2: o item 50 do `STATE.md`.
