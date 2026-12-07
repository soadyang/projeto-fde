# Baseline congelada dos critérios — PRD "Chat corporativo com switch"

Fonte: `.prd/chat-corporativo-com-switch.md` (versão de 03/12/2026). Congelada em 07/12/2026, no commit `cced3bc`.
Toda conferência deste PRD usa esta lista, sem dividir nem juntar critério ou conferência. Mudar a lista é mudar a régua: só com o PRD mudando, e anotado aqui.

## Como ler

- **Critério (AC)**: uma linha da tabela Journey do PRD (`J01` a `J50`, na ordem das linhas 114 a 163) ou um item do Boundary que a Journey não cobre (`B01` a `B05`).
- **I**: conferência de implementação. MET só com `arquivo:linha` do código de produção, lido de ponta a ponta.
- **T**: conferência de teste. MET só se um teste versionado **afirma** a proposição (exercitar sem afirmar não conta).
  - nível `api`: `pytest` com o `TestClient` e o SQLite de verdade, ou a função pura da regra. É o piso; teste mais forte também serve.
  - nível `tela`: teste automatizado e versionado que abre a tela (browser ou componente) e afirma o que a pessoa vê. Uso manual no browser, relatado no `plan.md`, não conta como T: entra no relatório como "usado na tela".
- Proposição de tela (o que a pessoa vê) se confere no `web/src/`. Proposição de regra se confere no `switch/`.
- Texto entre aspas no PRD é literal: a frase tem de estar no código como está escrita, salvo maiúscula inicial e ponto final.

## Histórias e prioridade

O PRD não usa P0/P1. A prioridade sai da "Regra de corte" (PRD:72-73): **Núcleo = P0 (peso 3)**, **Fila = P1 (peso 2)**. Item do Boundary que a regra de corte não cita está marcado `ASSUMED`.

| História | Prioridade | Critérios |
| --- | --- | --- |
| S01 Chat nas três rotas | P0 | J14, J15, J16, J17, J18, J20, J21, J22, J23, J24, J25, J26 |
| S02 Aviso e bloqueio | P0 | J27, J28, J29, J30 |
| S03 Limite e teto | P0 | J31, J35, J36, B04 |
| S04 Medição das duas passagens e qualidade | P0 | J47, J48, J50 |
| S05 Ponto de empate | P0 | J49 |
| S06 Frase de segurança | P0 | B01 |
| S07 Página de uso do administrador | P0 | J41, J44 |
| S08 Painel de indicadores | P0 | J07, J08 |
| S09 Registro e recusa de acesso | P0 `ASSUMED` | J19, J45 |
| S10 Vitrine | P1 | J13 |
| S11 Tela de modelos | P1 | J10 |
| S12 Como funciona | P1 | J12 |
| S13 Pesquisa | P1 | J11 |
| S14 Cadastro de pessoas | P1 | J05, J06 |
| S15 Entrada com senha e elenco | P1 | J01, J02, J03, B02 |
| S16 Tela inicial por perfil | P1 | J04 |
| S17 Simulador de retorno | P1 | J09 |
| S18 Bônus | P1 | J32, J33, J34 |
| S19 Registro em tela própria | P1 | B05 |
| S20 Leitura das conversas pelo gestor | P1 | J37, J38, B03 |
| S21 Economia estimada | P1 | J46 |
| S22 Uso próprio e do setor, custo à vista | P1 `ASSUMED` | J39, J40, J42, J43 |

Fora da nota (peso 0): a lista Out do PRD (PRD:78-104) e o "Uso de preparação" (PRD:68), que é estado do banco da demo e não código.

## Critérios e conferências

### J01 — PRD:114 "Alguém abre o produto. Entra com e-mail e senha. A tela de entrada."
- I1. A API abre a sessão de quem manda e-mail e senha certos.
- I2. Sem sessão, o front mostra a tela de entrada com campo de e-mail e de senha.
- T1 (api). Entrar com e-mail e senha certos abre a sessão.
- T2 (tela). A tela de entrada.

### J02 — PRD:115 "E-mail ou senha errados, ou pessoa desativada. Não entra. Que o e-mail ou a senha não conferem."
- I1. E-mail desconhecido ou senha errada não abre sessão e responde "O e-mail ou a senha não conferem."
- I2. Pessoa desativada não entra (existe o estado "desativada" e a entrada o recusa).
- T1 (api). Senha errada é recusada com a frase.
- T2 (api). Pessoa desativada é recusada.
- T3 (tela). A frase na tela de entrada.

### J03 — PRD:116 "Na demonstração, quem está dentro troca de pessoa [...] sem digitar a senha de novo. A lista do elenco, com o perfil e o setor de cada pessoa, e depois a tela inicial da pessoa escolhida."
- I1. Quem está dentro passa a ser outra pessoa do elenco sem mandar senha.
- I2. A lista do elenco traz o perfil de cada pessoa.
- I3. A lista do elenco traz o setor de cada pessoa.
- I4. Depois da troca o front abre a primeira tela da pessoa escolhida.
- T1 (api). A troca sem senha passa a sessão para a pessoa escolhida.
- T2 (api). O elenco devolve perfil e setor.
- T3 (tela). A lista do elenco e a troca.

### J04 — PRD:117 "Pessoa entra. Abre a tela inicial do perfil dela. O colaborador vê o limite e os turnos por rota. O gestor vê a reserva, quem passou de 80% e quem está bloqueado. O administrador vê o painel de indicadores."
- I1. O colaborador abre numa tela inicial própria que mostra o limite e os turnos por rota (abrir no chat não conta).
- I2. O gestor abre numa tela inicial própria que mostra a reserva, quem passou de 80% e quem está bloqueado (abrir no chat não conta).
- I3. O administrador abre no painel de indicadores.
- T1 (api ou tela). Um teste afirma a tela em que cada perfil abre.

### J05 — PRD:118 "Administrador cria uma pessoa. [...] com perfil e setor, sem limite definido. A pessoa na lista. O gestor do setor a vê para definir o limite."
- I1. O administrador cria uma pessoa com perfil e setor.
- I2. A pessoa criada nasce sem limite definido.
- I3. Uma tela de cadastro lista as pessoas, com a nova.
- I4. O gestor do setor vê a pessoa nova para definir o limite.
- T1 (api). Criar pessoa com perfil e setor.
- T2 (api). A pessoa nasce sem limite.
- T3 (tela). A pessoa na lista.

### J06 — PRD:119 "Administrador desativa uma pessoa. Ela não entra mais. O limite dela volta para a reserva do setor. Os turnos dela continuam no registro e no custo do mês. A pessoa marcada como desativada."
- I1. O administrador desativa uma pessoa, e ela não entra mais.
- I2. O limite dela volta para a reserva do setor.
- I3. Os turnos dela continuam no registro e no custo do mês.
- I4. A lista mostra a pessoa marcada como desativada.
- T1 (api). Desativada não entra.
- T2 (api). O limite volta à reserva.
- T3 (api). Os turnos continuam no registro e no custo.
- T4 (tela). A marca de desativada.

### J07 — PRD:120 e PRD:35-41 "Administrador abre o painel de indicadores. Cada indicador mostra baseline, meta e valor medido. Um cartão por indicador, e quantos turnos com CPF ou CNPJ formatado ficaram na máquina."
- I1. Custo por pessoa no mês: baseline a licença de US$ 20 a 30, meta até US$ 10, medido o custo real das pessoas no mês.
- I2. Custo do conjunto pelo switch: baseline US$ 0,492972, meta US$ 0,246486, medido US$ 0,188126, lidos da medição.
- I3. Rotas certas nos casos de avaliação: meta 90% na rota esperada e todos os casos com CPF ou CNPJ formatado na rota de número; medido o resultado da rodada.
- I4. Custo por turno: baseline US$ 0,0246, meta US$ 0,0123, medido US$ 0,0094 com turno médio de 827 tokens.
- I5. Pessoas ativas no mês: baseline zero, meta seis de sete, medido a contagem do registro.
- I6. Proteção: quantos turnos com CPF ou CNPJ formatado ficaram na máquina e se algum foi respondido por modelo de fora, contados do registro.
- I7. O painel diz que as metas foram fixadas em 02/12/2026, depois da medição de 30/11/2026.
- I8. A tela desenha um cartão por indicador com baseline, meta e medido.
- I9. Só o administrador recebe o painel.
- T1 (api). Custo por pessoa: baseline, meta e medido afirmados.
- T2 (api). Custo do conjunto: os três números afirmados.
- T3 (api). Rotas certas: meta e medido afirmados.
- T4 (api). Custo por turno: os três números afirmados.
- T5 (api). Pessoas ativas: contagem afirmada.
- T6 (api). Proteção: contagem afirmada, inclusive o caso de um turno de número respondido por modelo de fora.
- T7 (api). A frase das metas com as duas datas.
- T8 (api). Gestor e colaborador são recusados.
- T9 (tela). Os cartões.

### J08 — PRD:121 "Indicador ainda sem valor medido. Não mostra número inventado. 'Ainda não medido.'"
- I1. Sem valor medido, a resposta não traz número e traz "Ainda não medido."
- I2. A tela escreve "Ainda não medido." no cartão.
- T1 (api). O caso sem medição afirma a frase e a ausência de número.
- T2 (tela). A frase no cartão.

### J09 — PRD:122 e PRD:42 "Administrador abre o simulador de retorno. Informa pessoas, preço da licença e perguntas por pessoa por dia. O custo por turno é o medido no conjunto. O custo pago por uso contra o das licenças, o ponto de empate e o aviso de que é simulação, sem custo de máquina e sem PDF longo na medição."
- I1. A conta usa as três entradas: pessoas, preço da licença e perguntas por pessoa por dia.
- I2. O custo por turno vem da medição do conjunto, não de constante digitada.
- I3. A resposta traz o custo pago por uso e o custo das licenças do cenário.
- I4. A resposta traz o ponto de empate.
- I5. Aviso de que é simulação (não é resultado medido da empresa).
- I6. Aviso de que o custo da máquina não está incluído.
- I7. Aviso de que a medição não passou por PDF longo.
- I8. Só o administrador recebe o simulador.
- I9. A tela tem os três campos e mostra o resultado, o empate e os três avisos.
- T1 (api). O custo pago por uso e o das licenças afirmados para um cenário.
- T2 (api). O custo por turno sai do arquivo da medição.
- T3 (api). O ponto de empate afirmado.
- T4 (api). Os três avisos afirmados.
- T5 (api). Gestor e colaborador são recusados.
- T6 (tela). Os campos, o resultado e os avisos.

### J10 — PRD:123 "Administrador abre a tela de modelos. Só leitura. Os três modelos, a rota de cada um e o preço."
- I1. Uma tela do administrador lista os três modelos.
- I2. A tela mostra a rota que cada modelo atende.
- I3. A tela mostra o preço de cada modelo.
- T1 (api). Os três modelos com rota e preço.
- T2 (tela). A tela de modelos.

### J11 — PRD:124 "Pessoa pesquisa um texto. Procura só nas próprias conversas. As conversas em que o texto aparece, ou 'nada encontrado'."
- I1. A busca procura o texto só nas conversas de quem pede.
- I2. A tela lista as conversas encontradas e abre a escolhida.
- I3. Sem resultado, a tela diz "nada encontrado".
- T1 (api). A busca não devolve conversa de outra pessoa.
- T2 (api). Busca sem resultado.
- T3 (tela). A pesquisa.

### J12 — PRD:125 "Qualquer pessoa abre 'Como funciona'. Mostra a jornada de uma mensagem. O diagrama e a frase de segurança."
- I1. O menu dos três perfis tem "Como funciona".
- I2. A página mostra o diagrama da jornada de uma mensagem.
- I3. A página mostra a frase de segurança literal.
- T1 (tela). A página.

### J13 — PRD:126 "Pessoa abre 'Skills corporativas' ou 'MCP corporativo'. Nada funciona ali. Uma tela estática marcada 'Em breve'."
- I1. O item de menu "Skills corporativas" abre uma tela estática marcada "Em breve".
- I2. O item de menu "MCP corporativo" abre uma tela estática marcada "Em breve".
- T1 (tela). As duas telas.

### J14 — PRD:127 "Colaborador ou gestor entra. Abre o próprio chat. As suas conversas, e só as suas, a barra com o total dele contra o limite e o total do mês em tokens de entrada, de saída e custo."
- I1. A lista de conversas devolve só as de quem pede.
- I2. O chat mostra a barra com o total da pessoa contra o limite dela.
- I3. Junto da barra, o total do mês em tokens de entrada.
- I4. Junto da barra, o total do mês em tokens de saída.
- I5. Junto da barra, o custo do mês.
- T1 (api). A lista não traz conversa de outra pessoa.
- T2 (api). A conta devolve o gasto e o limite.
- T3 (api). A conta devolve o mês em tokens de entrada, de saída e custo.
- T4 (tela). A barra no chat.

### J15 — PRD:128 "Pessoa entra pela primeira vez, sem conversas. Pode começar uma conversa. A lista vazia e o campo de pergunta."
- I1. Sem conversas, a API devolve a lista vazia e o front mostra o estado vazio com o campo de pergunta disponível.
- T1 (api). Lista vazia para quem não tem conversa.
- T2 (tela). O vazio com o campo.

### J16 — PRD:129 "Pessoa começa uma conversa nova. A conversa nova não herda nada das anteriores. Uma conversa vazia."
- I1. A pessoa cria uma conversa nova, que nasce sem turnos.
- I2. A rota de uma conversa não lê turnos de outra conversa (CPF numa conversa não leva outra para a rota de número).
- T1 (api). Um CPF formatado numa conversa não muda a rota de outra conversa da mesma pessoa.
- T2 (tela). A conversa nova vazia.

### J17 — PRD:130 "Pessoa volta a uma conversa antiga. Continua de onde parou [...]. Os turnos daquela conversa, cada um com a rota, o motivo, os tokens de entrada e de saída e o custo."
- I1. Abrir a conversa devolve os turnos gravados dela, e um turno novo entra na mesma conversa.
- I2. Cada turno devolvido traz a rota e o motivo.
- I3. Cada turno devolvido traz os tokens de entrada e os de saída.
- I4. Cada turno devolvido traz o custo.
- I5. A tela desenha, em cada turno, a rota, o motivo, os tokens de entrada e de saída e o custo.
- T1 (api). A conversa reaberta devolve os turnos anteriores.
- T2 (api). O turno devolvido afirma rota e motivo.
- T3 (api). O turno devolvido afirma tokens de entrada e de saída.
- T4 (api). O turno devolvido afirma o custo.
- T5 (tela). O turno na tela.

### J18 — PRD:131 "Administrador tenta perguntar. Não tem chat e não pergunta. O menu dele não traz o chat."
- I1. A API recusa o administrador nas rotas de conversa.
- I2. O menu do administrador não traz o chat.
- T1 (api). O administrador é recusado ao perguntar.
- T2 (api ou tela). O menu do administrador sem o chat.

### J19 — PRD:132 "Pessoa tenta abrir o que não é dela: a conversa de outra pessoa, ou o uso e as conversas de outro setor. É recusada. Nada vira turno. O registro guarda 'entrada recusada', com quem e quando, sem texto."
- I1. Abrir ou perguntar na conversa de outra pessoa é recusado.
- I2. O gestor não recebe o uso de outro setor.
- I3. O gestor é recusado ao abrir a conversa de pessoa de outro setor.
- I4. A recusa da conversa alheia grava "entrada recusada" com quem e quando, sem texto.
- I5. A recusa não cria turno.
- T1 (api). Conversa de outra pessoa recusada.
- T2 (api). Uso de outro setor não chega ao gestor.
- T3 (api). Conversa de outro setor recusada ao gestor.
- T4 (api). O evento de entrada recusada afirmado no registro, sem texto.
- T5 (api). Nenhum turno novo depois da recusa.

### J20 — PRD:133 e PRD:52 "Pessoa envia uma pergunta. A rota é escolhida na hora. A rota e o motivo antes de a resposta chegar."
- I1. A API escreve a rota e o motivo antes de chamar o modelo.
- I2. O front desenha a rota e o motivo assim que a primeira linha chega, antes da resposta.
- T1 (api). A linha da rota vem antes da linha da resposta, com rota e motivo.
- T2 (tela). A rota à vista antes da resposta.

### J21 — PRD:134 e PRD:51 "Pergunta com CPF ou CNPJ formatado na mensagem, no texto do anexo ou num turno anterior da mesma conversa. Rota de número. A resposta é dada na máquina e o texto não sai. Não há segunda resposta. Os tokens não gastam o limite."
- I1. CPF formatado na mensagem leva à rota de número.
- I2. CNPJ formatado na mensagem leva à rota de número.
- I3. CPF ou CNPJ formatado no texto do anexo leva à rota de número.
- I4. CPF ou CNPJ formatado num turno anterior da mesma conversa leva à rota de número.
- I5. A rota de número é respondida pelo modelo local.
- I6. A rota de número faz uma chamada só, sem segunda resposta por modelo de fora.
- I7. Os tokens da rota de número não entram no gasto contra o limite.
- T1 (api). CPF na mensagem.
- T2 (api). CNPJ na mensagem.
- T3 (api). Número no anexo.
- T4 (api). Número em turno anterior da mesma conversa.
- T5 (api). O modelo que responde a rota de número é o local.
- T6 (api). O gasto contra o limite não muda depois de um turno de número.
- T7 (tela). A rota de número no turno.

### J22 — PRD:135 "Pedido curto e direto, sem esse número. Rota simples. A resposta é dada pelo modelo barato de fora. Os tokens não gastam o limite."
- I1. Pedido curto e direto, sem o número, leva à rota simples.
- I2. A rota simples é respondida pelo modelo barato de fora.
- I3. Os tokens da rota simples não entram no gasto contra o limite.
- T1 (api). A rota simples para o pedido curto.
- T2 (api). O modelo da rota simples é o barato.
- T3 (api). O gasto contra o limite não muda depois de um turno simples.

### J23 — PRD:136 "Qualquer outra pergunta, inclusive contrato quando não há esse número [...]. Rota forte. Responde o modelo forte, de fora. Os tokens gastam o limite da pessoa. [...] O total contra o limite sobe."
- I1. O que não é número nem simples vai para a rota forte.
- I2. A rota forte é respondida pelo modelo forte.
- I3. Os tokens da rota forte entram no gasto contra o limite.
- I4. A resposta do turno devolve a conta atualizada, e a tela atualiza a barra.
- T1 (api). A rota forte, inclusive para contrato sem número.
- T2 (api). O modelo da rota forte.
- T3 (api). O gasto contra o limite sobe pelos tokens do turno forte.
- T4 (tela). A barra sobe na tela.

### J24 — PRD:137 "Pergunta com CPF ou CNPJ sem pontuação. Não é rota de número. [...] Curta e direta, vai para a rota simples."
- I1. CPF ou CNPJ sem pontuação não leva à rota de número.
- I2. Curta e direta, com o número sem pontuação, vai para a rota simples.
- T1 (api). Número sem pontuação não é rota de número.
- T2 (api). Curta com número sem pontuação é rota simples.

### J25 — PRD:138 "Pessoa anexa um PDF de texto. O texto do anexo vale para a rota junto com a mensagem. Pergunta com anexo nunca é rota simples. O nome do arquivo na pergunta e, no turno, a rota."
- I1. O texto extraído do PDF entra na decisão da rota.
- I2. Pergunta com anexo nunca é rota simples.
- I3. O turno guarda e devolve o nome do arquivo, e a tela o mostra na pergunta.
- T1 (api). Pedido curto com anexo não é rota simples.
- T2 (api). O nome do arquivo no turno.
- T3 (tela). O nome do arquivo na pergunta.

### J26 — PRD:139 "Pessoa envia um arquivo que não é PDF de texto. É recusado no envio. Nada vira turno e nada sai da máquina. O registro guarda 'anexo recusado', com quem, o setor e quando, sem conteúdo. 'Só aceito PDF de texto. Este arquivo não pôde ser lido.'"
- I1. O arquivo que não é PDF de texto é recusado no envio com a frase literal.
- I2. A recusa não cria turno nem chama o modelo.
- I3. O registro guarda "anexo recusado" com quem, o setor e quando, sem conteúdo.
- T1 (api). A recusa com a frase.
- T2 (api). O evento de anexo recusado no registro, com quem e setor, sem conteúdo.
- T3 (api). Nenhum turno depois da recusa.
- T4 (tela). A frase na tela.

### J27 — PRD:140 "Pessoa chega a 80% do limite. Nada é bloqueado. Um aviso no chat."
- I1. A partir de 80% a conta traz o estado de aviso, e a rota forte continua respondendo.
- I2. O chat mostra o aviso.
- T1 (api). Aos 80% a conta traz o aviso.
- T2 (api). Aos 80% a rota forte ainda responde.
- T3 (tela). O aviso no chat.

### J28 — PRD:141 "Pessoa chega a 100% do limite. A rota forte para de responder a ela. A rota simples e a rota de número continuam. O registro guarda 'bloqueado por limite', com quem e quando, sem texto. Nada entra na conversa. Que atingiu o limite e que quem aumenta é o gestor do setor."
- I1. Aos 100% a rota forte não chama o modelo e recusa.
- I2. Aos 100% a rota simples e a de número continuam respondendo.
- I3. O registro guarda "bloqueado por limite" com quem e quando, sem texto.
- I4. A pergunta bloqueada não vira turno na conversa.
- I5. A mensagem diz que a pessoa atingiu o limite e que quem aumenta é o gestor do setor.
- T1 (api). A rota forte bloqueada aos 100%.
- T2 (api). Simples e número respondem aos 100%.
- T3 (api). O evento de bloqueio no registro, sem texto.
- T4 (api). Nenhum turno na conversa depois do bloqueio.
- T5 (api). A mensagem afirma o limite e o gestor.
- T6 (tela). O bloqueio na tela.

### J29 — PRD:142 "Colaborador sem limite definido. A rota forte não responde. A rota simples e a rota de número continuam. 'Seu gestor ainda não definiu o seu limite.'"
- I1. Sem limite definido, a rota forte não responde.
- I2. Sem limite definido, a simples e a de número continuam.
- I3. A frase literal "Seu gestor ainda não definiu o seu limite."
- T1 (api). A rota forte recusada sem limite, com a frase.
- T2 (api). Simples ou número respondem sem limite.
- T3 (tela). A frase na tela.

### J30 — PRD:143 "Setor sem teto definido. A rota forte não responde a ninguém do setor. A rota simples e a rota de número continuam. O gestor vê 'o administrador ainda não definiu o teto do setor'."
- I1. Sem teto no setor, a rota forte não responde a ninguém dele.
- I2. Sem teto, a simples e a de número continuam.
- I3. O gestor recebe a frase "O administrador ainda não definiu o teto do setor."
- T1 (api). A rota forte recusada sem teto.
- T2 (api). Simples ou número respondem sem teto.
- T3 (api). A frase para o gestor.
- T4 (tela). A frase na tela do gestor.

### J31 — PRD:144 "Gestor distribui o limite. Define o limite de cada pessoa do setor, e o próprio, até o teto. O que não distribui fica como reserva. A soma nunca passa do teto. O teto, o que está distribuído e a reserva."
- I1. O gestor define o limite de uma pessoa do próprio setor.
- I2. O gestor define o próprio limite.
- I3. A gravação que faria a soma passar do teto é recusada.
- I4. A resposta de uso traz o teto, o distribuído e a reserva do setor.
- I5. A tela "Limites" mostra o teto, o distribuído e a reserva e grava o limite.
- T1 (api). O gestor grava o limite de pessoa do setor.
- T2 (api). O gestor grava o próprio limite.
- T3 (api). Soma acima do teto recusada.
- T4 (api). Teto, distribuído e reserva afirmados.
- T5 (tela). A tela de limites.

### J32 — PRD:145 "Gestor dá bônus a uma pessoa. O bônus sai da reserva e vale só naquele mês. A pessoa bloqueada volta a ter a rota forte. O gestor vê a reserva menor. A pessoa vê o limite maior naquele mês."
- I1. O bônus da pessoa diminui a reserva do setor.
- I2. O bônus vale só no mês em que foi dado.
- I3. A pessoa bloqueada volta a ter a rota forte depois do bônus.
- I4. A tela "Limites" deixa o gestor dar o bônus e mostra a reserva menor.
- I5. A conta da pessoa mostra o limite maior naquele mês.
- T1 (api). A reserva cai pelo bônus.
- T2 (api). O bônus não vale no mês seguinte.
- T3 (api). A bloqueada volta a ter resposta na rota forte.
- T4 (api). O limite efetivo da pessoa sobe no mês.
- T5 (tela). O bônus na tela.

### J33 — PRD:146 "Reserva do setor zerada. O gestor não consegue dar bônus. [...] O gestor vê a reserva em zero."
- I1. Com a reserva em zero, o bônus é recusado.
- I2. A tela mostra a reserva em zero e não deixa dar o bônus.
- T1 (api). Bônus recusado com a reserva em zero.
- T2 (tela). A reserva em zero na tela.

### J34 — PRD:147 "Administrador sobe o teto de um setor. O teto daquele mês aumenta e a diferença entra na reserva. Não há teto para a empresa toda. O administrador vê o novo teto. O gestor vê a reserva maior."
- I1. O administrador sobe o teto do mês de um setor.
- I2. A diferença entra na reserva do setor.
- I3. A tela "Limites" do administrador tem a ação e mostra o novo teto.
- T1 (api). O teto do mês sobe.
- T2 (api). A reserva sobe pela diferença.
- T3 (tela). A ação e o novo teto na tela.

### J35 — PRD:148 "Administrador tenta baixar o teto para menos do que já está distribuído. Não consegue. Primeiro o gestor reduz os limites. O administrador vê quanto do teto está distribuído."
- I1. Baixar o teto para menos que o distribuído é recusado.
- I2. A recusa ou a tela diz ao administrador quanto está distribuído.
- T1 (api). A recusa afirmada.
- T2 (api ou tela). O valor distribuído afirmado na recusa ou na tela.

### J36 — PRD:149 "Virada do mês. Os contadores zeram e os bônus acabam. Limites e tetos continuam."
- I1. O gasto contra o limite é contado por mês e começa em zero no mês novo.
- I2. Os bônus não valem no mês novo.
- I3. Limites e tetos continuam no mês novo.
- T1 (api). O gasto zera no mês novo.
- T2 (api). O bônus acaba no mês novo.
- T3 (api). Limite e teto continuam no mês novo.

### J37 — PRD:150 e PRD:48 "Gestor abre as conversas da equipe. Lê as conversas das pessoas do próprio setor. Não pergunta nelas. As dele ninguém mais lê. Por pessoa, as conversas e os turnos, com o texto, a rota e os tokens. [...] O administrador não lê conversa nenhuma."
- I1. O gestor recebe, por pessoa, as conversas das pessoas do próprio setor.
- I2. A conversa lida traz os turnos com o texto, a rota e os tokens.
- I3. O gestor não consegue perguntar na conversa de outra pessoa.
- I4. As conversas do gestor não aparecem na leitura de ninguém.
- I5. O administrador é recusado na leitura.
- I6. A tela "Conversas da equipe" mostra, por pessoa, as conversas e os turnos, sem campo de pergunta.
- T1 (api). A equipe do gestor, por pessoa.
- T2 (api). Os turnos com texto, rota e tokens.
- T3 (api). O gestor recusado ao perguntar na conversa da equipe.
- T4 (api). As conversas do gestor fora da leitura.
- T5 (api). O administrador recusado.
- T6 (tela). A tela da equipe.

### J38 — PRD:151 "Gestor de um setor sem colaboradores abre as conversas da equipe. A área mostra o estado vazio. 'Nenhuma conversa na equipe.'"
- I1. Sem colaboradores, a API diz que está vazio e a tela escreve "Nenhuma conversa na equipe."
- T1 (api). O vazio para o gestor sem colaboradores.
- T2 (tela). A frase na tela.

### J39 — PRD:152 "Colaborador olha o próprio uso. Vê só o que é dele. Os seus tokens, o seu limite, o seu custo do mês e os seus turnos no registro, cada um com o custo. Nenhum valor de outra pessoa."
- I1. O uso do colaborador traz os tokens, o limite e o custo do mês dele.
- I2. O registro do colaborador traz só os turnos dele, cada um com o custo.
- I3. Nenhum valor de outra pessoa chega ao colaborador (uso e registro).
- I4. A tela "Uso" do colaborador mostra os tokens, o limite e o custo.
- T1 (api). Tokens, limite e custo próprios afirmados.
- T2 (api). O registro só com os eventos dele, com custo.
- T3 (api). Nenhum dado de outra pessoa na resposta.
- T4 (tela). O uso do colaborador na tela.

### J40 — PRD:153 "Gestor abre a página de uso. Vê só o próprio setor. Por pessoa e no total do setor: tokens, custo, percentual do limite, turnos por rota, custo por modelo e economia estimada. O registro dos turnos do setor."
- I1. O uso do gestor traz só o próprio setor.
- I2. Por pessoa e no total do setor: tokens e custo.
- I3. Por pessoa: percentual do limite.
- I4. Turnos por rota.
- I5. Custo por modelo.
- I6. Economia estimada por pessoa e no total do setor.
- I7. O registro do gestor traz os turnos do setor, e só eles.
- I8. A tela "Uso" do gestor mostra esses números.
- T1 (api). Só o próprio setor.
- T2 (api). Tokens e custo por pessoa e no total.
- T3 (api). Percentual do limite.
- T4 (api). Turnos por rota.
- T5 (api). Custo por modelo.
- T6 (api). Economia estimada por pessoa e no setor.
- T7 (api). O registro só do setor.
- T8 (tela). O uso do gestor na tela.

### J41 — PRD:154 "Administrador abre a página de uso. Vê a empresa toda. Por setor e no total da empresa: os mesmos números, com o total sem teto. O registro de todos os turnos."
- I1. O uso do administrador traz todos os setores e o total da empresa.
- I2. Tokens e custo por pessoa e por setor.
- I3. Turnos por rota e custo por modelo no total da empresa.
- I4. O total da empresa não tem teto.
- I5. O registro do administrador traz os turnos de todos.
- I6. A tela "Uso" do administrador mostra os setores, as pessoas e o total.
- T1 (api). Todos os setores e o total.
- T2 (api). Tokens e custo por pessoa e por setor.
- T3 (api). Turnos por rota e custo por modelo.
- T4 (api). O registro com eventos de mais de um setor.
- T5 (tela). O uso do administrador na tela.

### J42 — PRD:155 e PRD:57 "Uma cotação do dólar foi informada. Todo custo mostrado em dólar aparece também em real, calculado por essa cotação. O valor em real com a palavra 'estimado' e a cotação usada."
- I1. Com a cotação informada, os custos da resposta de uso e de registro ganham o valor em real.
- I2. O custo do turno e o do mês no chat ganham o valor em real.
- I3. A resposta traz a cotação usada.
- I4. A tela escreve o real com a palavra "estimado" e a cotação.
- T1 (api). O real calculado pela cotação afirmado.
- T2 (api). A cotação na resposta.
- T3 (tela). "estimado" e a cotação na tela.

### J43 — PRD:156 "Nenhuma cotação foi informada. O custo aparece só em dólar. Nenhum valor em real é inventado."
- I1. Sem cotação (ou com cotação inválida), a resposta não traz campo em real.
- T1 (api). Sem cotação, nenhum campo em real.
- T2 (tela). Só o dólar na tela.

### J44 — PRD:157 "Setor sem uso no mês. A página mostra o estado vazio, sem número inventado. Zero e 'nenhum uso neste mês'."
- I1. O setor sem uso vem com zero na resposta de uso.
- I2. A tela escreve "nenhum uso neste mês" para o setor sem uso.
- T1 (api). O setor sem uso com zero.
- T2 (tela). A frase na tela.

### J45 — PRD:158 e PRD:62 "Um turno é registrado. Ficam quando foi, quem perguntou, o setor, a rota, o motivo numa frase, o modelo que respondeu, os tokens e o custo. O texto não entra."
- I1. O evento do turno guarda quando foi.
- I2. O evento guarda quem perguntou e o setor.
- I3. O evento guarda a rota e o motivo numa frase.
- I4. O evento guarda o modelo que respondeu.
- I5. O evento guarda os tokens e o custo.
- I6. O texto da pergunta e o da resposta não entram na tabela do registro.
- T1 (api). Quem, setor, rota e motivo afirmados no evento.
- T2 (api). Modelo, tokens e custo afirmados no evento.
- T3 (api). A ausência do texto afirmada.

### J46 — PRD:159 e PRD:59 "A página mostra a economia estimada. Na rota de número [...] quanto os tokens respondidos na máquina custariam no modelo forte. Na rota simples [...] a diferença entre o preço do modelo forte e o do barato. Desconta o custo mensal da máquina quando ele vier informado. O valor com a palavra 'estimado', o custo da máquina e o saldo. Sem valor da máquina, 'custo da máquina não incluído'."
- I1. Rota de número: os tokens da máquina ao preço do modelo forte.
- I2. Rota simples: o preço do forte menos o custo do barato.
- I3. As duas rotas aparecem separadas.
- I4. Turno da rota simples já respondido na máquina fica no preço inteiro do forte.
- I5. Com o custo da máquina informado, a resposta traz esse custo e o saldo.
- I6. Sem o custo da máquina, "custo da máquina não incluído" e nenhum saldo.
- I7. A tela escreve a economia com a palavra "estimado".
- T1 (api). A conta da rota de número.
- T2 (api). A conta da rota simples.
- T3 (api). As duas separadas na resposta.
- T4 (api). O turno simples antigo da máquina no preço inteiro do forte.
- T5 (api). Máquina informada: custo e saldo.
- T6 (api). Sem máquina: a frase e nenhum saldo.
- T7 (tela). O bloco na tela.

### J47 — PRD:160 "O conjunto passa todo no modelo forte. O custo dessa passagem é medido. As respostas viram a referência de qualidade. Nada disso entra na página de uso nem nos limites."
- I1. A medição roda o conjunto todo no modelo forte e soma o custo da passagem.
- I2. As respostas da passagem ficam gravadas no relatório como referência.
- I3. A medição não grava evento no registro de uso nem conta no limite.
- I4. Existe um relatório versionado com o custo da passagem toda no forte.
- T1 (api). O custo da passagem A afirmado.
- T2 (api). A medição não cria evento de uso.

### J48 — PRD:161 "O mesmo conjunto passa pelo switch. O custo dessa passagem é medido. A rota de número não tem custo por uso. A rota simples tem o custo do modelo barato. A rota de número fica fora da qualidade. [...] os dois custos lado a lado."
- I1. A medição roda o mesmo conjunto pelo switch e soma o custo.
- I2. A rota de número entra com custo zero.
- I3. A rota simples entra com o custo do modelo barato.
- I4. A rota de número fica fora dos pares de qualidade.
- I5. O relatório mostra os dois custos lado a lado.
- T1 (api). O custo da passagem B afirmado.
- T2 (api). Número com custo zero e simples com o custo do barato.
- T3 (api). Os pares de qualidade sem a rota de número.
- T4 (api). O relatório com os dois custos.

### J49 — PRD:162 e PRD:65 "O ponto de empate é mostrado. Mostra quantos tokens por pessoa por mês empatam com a licença. Um extremo é o uso todo na rota forte, o outro é o uso todo na rota simples. A mistura do conjunto aparece como um ponto, marcada como escolha do autor. Sem valor de máquina, o ponto de empate não fabrica esse custo. [...] a faixa na apresentação, com a licença marcada como preço de tabela."
- I1. A conta devolve os tokens por pessoa por mês que empatam com a licença.
- I2. Um cenário com o uso todo na rota forte e outro com o uso todo na rota simples.
- I3. A mistura do conjunto como um ponto, marcada como escolha do autor.
- I4. Sem valor de máquina, nenhum custo de máquina entra na conta.
- I5. O relatório marca a licença como preço de tabela.
- I6. A tradução aproximada em turnos pelo tamanho médio de turno medido.
- I7. Existe um relatório versionado com a faixa do ponto de empate.
- T1 (api). Os tokens de empate afirmados.
- T2 (api). Os cenários forte e simples afirmados.
- T3 (api). A mistura marcada como escolha do autor.
- T4 (api). Sem máquina, nenhum custo fabricado.
- T5 (api). A tradução em turnos.

### J50 — PRD:163 e PRD:67 "O autor julga a qualidade. A resposta da rota simples dada na máquina não serve. A rota simples fica no modelo barato de fora. [...] A banca vê o julgamento ao lado do custo."
- I1. A rota simples está configurada no modelo barato de fora, no switch e no gateway.
- I2. O julgamento está escrito num arquivo versionado que também traz os dois custos.
- T1 (api). Um teste afirma que a rota simples usa o alias do modelo barato.

### B01 — PRD:63 e PRD:72 "Frase de segurança" (núcleo, que não sai)
- I1. A frase literal ("Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível.") está no código que serve o produto.
- I2. A frase aparece numa tela da interface nova (`web/src/`), à vista de quem usa o chat.
- T1 (api). Um teste afirma a frase literal.
- T2 (tela). A frase na tela.

### B02 — PRD:55 "Elenco: oito pessoas em três setores. Um administrador, três gestores e quatro colaboradores, dois em cada um de dois setores. O terceiro setor fica sem uso."
- I1. A semente cria oito pessoas: um administrador, três gestores e quatro colaboradores.
- I2. Três setores, dois com dois colaboradores cada e um sem colaborador.
- T1 (api). A composição do elenco afirmada.

### B03 — PRD:167 "O colaborador é avisado de que o gestor lê as conversas dele? Padrão adotado: sim, com um aviso fixo no chat."
- I1. A API devolve o aviso ao colaborador, e não ao gestor.
- I2. O chat do colaborador mostra o aviso fixo.
- T1 (api). O aviso para o colaborador e a ausência para o gestor.
- T2 (tela). O aviso no chat.

### B04 — PRD:60 "O administrador define o teto de cada setor."
- I1. O administrador grava o teto de um setor.
- I2. Gestor e colaborador são recusados ao gravar o teto.
- I3. A tela "Limites" do administrador grava o teto.
- T1 (api). O administrador grava o teto.
- T2 (api). O gestor recusado.
- T3 (tela). O teto na tela.

### B05 — PRD:62 e PRD:73 "O registro em tela própria" (fila)
- I1. Os três perfis têm a tela "Registros" no menu.
- I2. A tela lista cada evento com quando, quem, setor, rota, motivo, modelo, tokens e custo.
- I3. A tela mostra também o que não virou resposta: bloqueado por limite, entrada recusada e anexo recusado.
- I4. O alcance por perfil vem da API: o colaborador os seus, o gestor o setor, o administrador todos.
- T1 (api). O alcance por perfil afirmado.
- T2 (api). Os quatro tipos de evento na resposta.
- T3 (tela). A tela de registros.
