# Proposta de evolução: modelo pequeno por setor

Proposta escrita em 13/12/2026, depois da entrega. Não muda o PRD, o código nem a regra das rotas. Para virar produto, passa antes por uma alteração do PRD (`tlc-prd`) e por um plano próprio (`tlc-spec-lean`), como Skills e MCP, que hoje são só uma vitrine com dados de exemplo.

## De onde parte

Hoje o switch escolhe uma de três rotas para cada pergunta:

| Rota | Quem responde | Onde roda |
| --- | --- | --- |
| Número | `qwen2.5:7b` | Na máquina, pelo Ollama |
| Simples | modelo barato pago por uso | Fora |
| Forte | modelo forte pago por uso | Fora |

O `qwen2.5:7b` já é um modelo pequeno (SLM). Ele é genérico: só está ali porque a pergunta com CPF ou CNPJ não pode sair da máquina.

A proposta aproveita a mesma peça, o switch, para mandar a pergunta de um setor a um modelo pequeno preparado para aquele setor.

## A ideia

Uma rota nova por setor, começando por um só. O jurídico é o exemplo usado aqui.

- **Quando:** a pessoa é do setor jurídico (o setor já existe no cadastro) e a pergunta é de uma tarefa que o modelo do setor sabe fazer.
- **Quem responde:** um modelo pequeno, na máquina, ajustado para as tarefas do setor.
- **O que se espera ganhar:** menos turnos na rota forte, resposta mais rápida e o texto do setor sem sair da empresa.

Nada disso está medido. São hipóteses que a primeira rodada tem de provar com o conjunto de medição, do mesmo jeito que a economia do switch foi provada (R$ 2,79 contra R$ 1,07 nas mesmas 20 perguntas).

## Duas formas de "ensinar" o setor

As duas costumam aparecer juntas, mas resolvem problemas diferentes.

| | Ajuste fino (fine-tuning) | Busca nos documentos (RAG) |
| --- | --- | --- |
| Ensina | Vocabulário, formato e tipo de tarefa | O conteúdo de cada documento, na hora da pergunta |
| Serve para | Revisar uma cláusula no padrão da casa, classificar um contrato | "Qual é a multa do contrato com o fornecedor X?" |
| Documento mudou | Treinar de novo | Atualizar o índice |
| Mostra de onde veio | Não | Sim, o trecho usado |
| Respeita quem pode ver o quê | Não: o que entrou no treino sai para quem usa o modelo | Sim, se a busca filtrar pela permissão de quem pergunta |

O ajuste fino não serve para guardar fatos. Perguntado sobre um documento, o modelo ajustado pode inventar uma resposta com cara de certa. Para "saber o que está nos documentos", o caminho é a busca, e o projeto hoje está **sem RAG** por decisão. Por isso a proposta tem duas etapas, e a segunda só entra se a primeira provar valor.

## Etapas

**Etapa 1: tarefa do setor, sem documento interno.** Um modelo pequeno ajustado, ou só bem instruído, para duas ou três tarefas estreitas e frequentes do jurídico. Os dados de ajuste e de teste são sintéticos ou anonimizados. A rota mede custo, tempo e qualidade contra a rota forte no mesmo conjunto.

**Etapa 2: busca nos documentos, com permissão.** Só se a etapa 1 passar. Entra a busca nos documentos do setor, filtrada por quem pergunta. Esta etapa tira o "Sem RAG" do projeto e por isso pede uma decisão nova no `STATE.md`.

## O que tem de ser verdade para valer a pena

1. O setor faz muitas perguntas parecidas. Com pouco volume ou tarefas muito variadas, a rota forte paga por uso sai mais barata que manter um modelo.
2. O custo da máquina entra na conta. Hoje a página de uso mostra "custo da máquina não incluído". A rota nova só se paga se GPU, energia, manutenção e retreino couberem na economia de tokens.
3. A qualidade é medida, não presumida. Cada tarefa do setor tem perguntas de teste com a resposta esperada, julgadas da mesma forma nas duas rotas.
4. Alguém do setor é dono do modelo: decide as tarefas, revisa as respostas e pede o retreino.

## Riscos

- **Vazamento pelo próprio modelo.** Um modelo ajustado com documento interno pode devolver trechos dele a qualquer pessoa que o use. Na etapa 1 não entra documento interno. Na etapa 2 o documento fica na busca com permissão, não no treino.
- **Dado pessoal.** Documento jurídico costuma ter dado de pessoa. Anonimizar antes de ajustar ou indexar é o padrão, e o tratamento passa pela TI e pela área de privacidade.
- **Falsa garantia.** Rodar na máquina não prova conformidade com a LGPD, como o PRD já diz do modelo local. A frase de segurança da rota nova, se houver, é escrita e aprovada como a atual.
- **Ambiente.** Modelo, dados e índice ficam no ambiente da organização, nunca em hospedagem externa.
- **Mais uma rota para explicar.** Cada rota nova aparece no "Como funciona", no registro e na página de uso. Se a pessoa não entender por que a resposta veio de um modelo ou de outro, a confiança cai.

## O que fica fora desta proposta

- Um modelo por setor de uma vez. Começa por um.
- Escolher o modelo, o método de ajuste ou o banco de busca. Isso é do plano da etapa, com a documentação atual de cada ferramenta.
- Prazo e preço. Sem a medição da etapa 1, qualquer número seria chute.

## Próximo passo, se a ideia seguir

1. Uma conversa com o setor escolhido para listar as tarefas mais frequentes.
2. A alteração do PRD com `tlc-prd`: a rota nova, quem a vê e a frase da tela.
3. O plano da etapa 1 com `tlc-spec-lean`, com o conjunto de medição antes de qualquer código.
