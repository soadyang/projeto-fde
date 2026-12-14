# Pedido (13/12/2026), na íntegra

> nao podemos esquecer que para apresentação da banca, vamos precisar mostrar dados, mostrar segurança, ROI, Evals, Governança etc. assim como falado nas aulas transcritas. estamos prestando atenção nisso?
> obs: estamos buscando economiza perante ao swith, mas nao temos o custo do hardware/nuvem de um hardware para rodar essa llm local.

> a tag final sera feita amanha. depois que finalizamos tudo.

Respostas às perguntas do assistente:

- Ordem: "Máquina, evals, vitrine, exemplo (Recomendado)".
- Máquina: "talvez fazer uma pesquisa de mercado quanto custa alugar em alguma empresa de servidores ou o valor de uma maquina comprada local. faz sentido?"
- Evals (rodada seguinte, não esta): "só as falhas registradas, vamos tentar chegar no minimo 10."

## Decisões desta rodada

- O custo da máquina entra como referência de mercado marcada como hipótese, em duas opções: alugar servidor com GPU e comprar máquina local (amortizada, com energia). Ao lado, o teto: quanto a máquina pode custar por mês antes de a economia da rota de número zerar. É referência de custo, não recomendação de onde hospedar; onde roda é decisão do time de tecnologia da empresa.
- Arquivos: `docs/pesquisa-custo-maquina.md` (a pesquisa, com fontes e data), `docs/05-relatorio-de-impacto.md` e `README.md`.

**Review:** sent at b6861dc
**Fix pass:** done - (1) achado maior: o relatório passa a ter as duas leituras, o teto da troca inteira (US$ 579,84 no cenário de 60%) e a escala em que a economia da rota de número, no sentido da AD-038, paga o servidor (837 pessoas); a decisão do autor trocou a referência para um servidor com GPU de datacenter para 200 pessoas usando muito, e o resultado em uma frase e o case ganharam o ROI com a T4 reservada no Brasil (12,7%, 9º mês), AD-095. (2) o centavo: pesquisa corrigida para R$ 477,16 e R$ 2.183,76; o relatório não cita mais o PC. (3) o PC que mudava no meio da frase saiu do relatório. (4) o teste liga o relatório à tabela da pesquisa, calcula a escala pela amostra e pelos preços, confere a frase do cenário de 30% e a palavra hipótese, e ganhou sete casos que falham com número digitado à mão. (5) AD-095 no STATE, AD-012 marcada como detalhada; a rodada passou de três arquivos sem `plan.md`, o que o CLAUDE.md não permite, e isso fica registrado aqui. (6) a frase sobre as GPUs do enunciado foi corrigida; o fator de tributos da ANEEL ficou marcado como conta não reproduzida. Ainda: a medição de capacidade no notebook entrou na pesquisa e no README, e a fila do Ollama foi documentada. Fora: `docs/06-case.pdf` precisa ser gerado de novo pelo autor; o Business case de 29/11 fica como está, como registro daquela data.
