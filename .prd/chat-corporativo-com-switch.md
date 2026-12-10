# Chat corporativo com switch

> Leia este PRD e tome a aposta como fechada. Não a refaça.
> Status: confirmed by Yang Oliveira, 29/11/2026. Atualizado por Yang Oliveira em 02/12/2026: a interface é refeita por inteiro neste projeto, o chat passa a ser individual e privado, e as datas de 04/12 e 09/12 deixam de valer. No mesmo dia entraram a entrada com senha, o cadastro de pessoas, o painel de indicadores, o simulador de retorno, a pesquisa, a página "Como funciona" e as telas de vitrine. Em 03/12/2026 o autor decidiu que colaborador e gestor veem o próprio custo, em dólar e em real, no chat e na página de uso. Em 10/12/2026 o autor adiou a tag v1.0: ela deixa de ter a data de 12/12 e é criada quando ele avisar. No mesmo dia entraram o perfil da pessoa com avatar, cor e edição pelo administrador, o cargo, a marca de primeiro acesso pendente, as séries no tempo, o produto com dados de exemplo aberto à parte, o gráfico do registro, o ranking por rota e motivo e os botões de vitrine da entrada e da tela de modelos; o atalho de troca de pessoa passou a ser só de quem entrou como administrador. Ainda em 10/12/2026, no plano da R3, o autor decidiu que a troca de pessoa pelo atalho fica no registro e que "Esqueci minha senha" abre o passo de recuperação só com o visual, sem ação.

## Situation

- Effort: em construção. As três rotas, o limite, o registro e a medição das duas passagens já existem e foram medidos em 30/11/2026. A interface é refeita do zero neste projeto, a partir de 02/12/2026. É um protótipo de certificação FDE, com empresa, dados e setores fictícios, que o autor, Yang Oliveira, apresenta na banca.
- Decision: fechada por Yang Oliveira em 25/11/2026, com o recorte emendado no mesmo dia: o projeto é a troca descrita em Problem, e a comparação de custo é a evidência dela. Em 02/12/2026 o autor decidiu refazer a interface inteira aqui, trocar o histórico compartilhado do setor por conversas privadas de cada pessoa e abandonar as datas intermediárias antigas. O projeto é desenvolvido só pelo autor desde 29/11/2026.
- In flight: o pacote documental, o checklist de finalização e o business case foram alinhados a este documento em 02/12/2026. Eles descrevem o chat individual, a interface feita neste projeto, a revisão em 08/12 e a tag em 12/12. Onde ainda houver conflito, vale este documento. A análise do PRD de 02/12/2026 e a pesquisa do modelo pago são registros datados e não foram atualizadas.
- At stake: errar o recorte custa a entrega. A banca avalia a tag v1.0 e o que entra depois dela não conta. A tag não tem data marcada: o autor a cria quando avisar (decisão de 10/12/2026, no lugar da data de 12/12). Os ensaios são em 13 e 14/12. A banca é em 15/12/2026. É caminho sem volta.

## Problem

Construção. Uma empresa fictícia de 200 colaboradores paga licenças individuais de IA, de US$ 20 a 30 por usuário por mês, o que dá de US$ 4.000 a 6.000 por mês a preço de tabela, e não vê quem usa nem quanto. Ela troca as licenças por um chat interno pago por uso, mais um modelo local. Esta peça existe para a banca ver duas coisas: até que uso por pessoa a troca custa o mesmo que a licença, e que a empresa consegue ver, limitar e conferir esse uso. Sem a interface nova, a demonstração não acontece: o chat que existia dependia de um produto de terceiros que saiu do projeto. É agora porque a banca é em 15/12/2026 e avalia a tag v1.0.

O número que sustenta a aposta, da medição de 30/11/2026: o conjunto de perguntas custou US$ 0,492972 todo no modelo forte e US$ 0,188126 pelo switch. O ponto de empate com a licença ficou entre 1.054.137 e 1.581.205 tokens por pessoa no mês com o uso todo na rota forte, cerca de 1.274 a 1.911 turnos de 827 tokens.

O que esse número não cobre. A licença é preço de tabela, não retorno medido. O conjunto não passou por nenhum PDF de verdade: o anexo dele é uma frase, e o custo medido é quase todo de resposta, não de leitura. Não há máquina da empresa a precificar, porque a demo roda no computador pessoal do autor. O uso por pessoa não existe, porque a empresa é fictícia, e por isso o projeto não afirma que a empresa economiza.

## Success

- Worked if: na banca de 15/12/2026, sobre a tag v1.0, aparecem lado a lado o custo do conjunto todo no modelo forte e o custo do mesmo conjunto pelo switch, o ponto de empate e o julgamento de qualidade da rota simples. Na demonstração, feita na interface nova, colaborador, gestor e administrador aparecem cada um no seu estado de uso e de limite, uma pergunta de cada rota é respondida de ponta a ponta, e o painel mostra cada indicador com baseline, meta e valor medido.
- Going wrong: 08/12/2026 chega e o chat novo ainda não responde nas três rotas.
- Review: 08/12/2026 - Yang Oliveira.

## Boundary

In:

- Interface: todas as telas são deste projeto e são refeitas aqui: a entrada, a tela inicial de cada perfil, o chat, a pesquisa, a distribuição de limite, a página de uso, o registro, a leitura das conversas da equipe pelo gestor, o painel de indicadores, o simulador de retorno, o cadastro de pessoas, a tela de modelos, a página "Como funciona" e as telas de vitrine.
- Entrada: a pessoa entra com e-mail e senha. Para a demonstração há um atalho que troca de pessoa entre as do elenco sem digitar a senha de novo. Só quem entrou como administrador vê o atalho, e ele continua à vista depois da troca, para voltar (decisão de 10/12/2026). Quem entra como gestor ou colaborador não o vê. Pelo atalho, quem entrou como administrador vê o que a pessoa escolhida vê, inclusive as conversas dela; fora da demonstração, o administrador continua sem ler conversa nenhuma.
- Vitrine na entrada (decisão de 10/12/2026): a tela de entrada mostra os botões "Entrar com SSO" e "Entrar com Google" e o link "Esqueci minha senha". SSO e Google são só os botões: clicar não faz nada. "Esqueci minha senha" abre o passo de recuperação, só com o visual: o campo de e-mail e o botão de enviar aparecem, e enviar não faz nada. Nada conecta, nenhum e-mail é enviado e nada é gravado. A conexão de verdade é do time de tecnologia da empresa, fora deste projeto.
- Cadastro de pessoas: o administrador cria uma pessoa, com perfil e setor, e a desativa. A pessoa desativada não entra mais, e os turnos dela continuam no registro e no custo do mês. O cargo é um texto livre e opcional, escrito pelo administrador ao criar ou editar a pessoa; aparece no perfil e nas listas de pessoas e não muda perfil, limite nem registro. Quem nunca entrou aparece na lista como "primeiro acesso pendente" (decisões de 10/12/2026).
- Perfil da pessoa (decisão de 10/12/2026, "completo"): cada pessoa tem um avatar gerado a partir do nome e pode enviar uma imagem no lugar dele. A pessoa escolhe a cor do próprio avatar entre as cores da paleta. O administrador edita uma pessoa que já existe, inclusive o perfil e o setor. Imagem de exemplo e de teste é sintética, nunca de pessoa real.
- Tela inicial: cada perfil abre numa tela com os seus números. O colaborador vê o limite e os turnos por rota. O gestor vê a reserva do setor, quem passou de 80% e quem está bloqueado. O administrador vê o painel de indicadores.
- Painel de indicadores: cinco indicadores, cada um com baseline, meta e valor medido, e um de proteção ao lado. As metas foram fixadas em 02/12/2026, depois da medição de 30/11/2026, e o painel diz isso.
  - Custo por pessoa no mês. Baseline: a licença de US$ 20 a 30, preço de tabela. Meta: até US$ 10, metade da licença mais barata. Medido: o custo real de cada pessoa do elenco no mês.
  - Custo do conjunto pelo switch. Baseline: US$ 0,492972, o conjunto todo no modelo forte. Meta: até a metade do baseline, US$ 0,246486. Medido: US$ 0,188126.
  - Rotas certas nos casos de avaliação. Baseline: os casos ainda não rodaram por inteiro. Meta: 90% dos casos na rota esperada, e todos os casos com CPF ou CNPJ formatado na rota de número. Medido: o resultado da rodada.
  - Custo por turno. Baseline: US$ 0,0246, a média do conjunto todo no modelo forte. Meta: até US$ 0,0123, a metade. Medido: US$ 0,0094 no conjunto pelo switch, com turno médio de 827 tokens.
  - Pessoas ativas no mês. Baseline: zero, porque o chat novo ainda não foi usado. Meta: seis das sete pessoas que têm chat, com ao menos um turno cada. A sétima é a gestora do setor que fica sem uso. Medido: a contagem do registro.
  - Proteção. Meta: nenhum turno com CPF ou CNPJ formatado respondido por modelo de fora. Medido: a contagem do registro.
- Simulador de retorno: o administrador informa quantas pessoas, o preço da licença e quantas perguntas por pessoa por dia, e vê o custo pago por uso contra o custo das licenças e o ponto de empate. O custo por turno é o medido no conjunto. A tela diz que é simulação, que o custo da máquina não está incluído e que a medição não passou por PDF longo. Não é resultado medido da empresa.
- Pesquisa: a pessoa procura um texto nas próprias conversas e abre a conversa encontrada.
- Tela de modelos: o administrador vê os três modelos, a rota que cada um atende e o preço de cada um. Só leitura. Os controles "Trocar modelo" e "Modelo por pessoa" aparecem marcados "Em breve" e não fazem nada (decisão de 10/12/2026).
- Como funciona: uma página, aberta a todos os perfis, com o diagrama da jornada de uma mensagem e a frase de segurança.
- Vitrine: dois itens de menu, "Skills corporativas" e "MCP corporativo", abrem telas estáticas marcadas "Em breve". Mostram para onde o produto pode crescer e não fazem nada.
- Chat individual: cada pessoa tem o próprio chat, com conversas separadas. Só ela vê e continua as próprias conversas. Cada turno mostra a rota, o motivo e os tokens.
- Leitura pelo gestor: o gestor lê as conversas das pessoas do próprio setor numa área própria, separada do chat dele. Ele não pergunta dentro delas. O administrador não lê conversa nenhuma. Cada conversa fica no setor em que nasceu: quando a pessoa muda de setor, as conversas antigas continuam com o gestor do setor antigo e só as novas vão para o gestor do setor novo. Depois da troca, a pessoa lê as conversas antigas e não pergunta mais nelas; conversa nova nasce no setor novo. As conversas de quem virou administrador continuam com o gestor do setor em que nasceram (decisões de 10/12/2026).
- Pergunta: a mensagem e, se houver, um PDF de texto.
- Switch: escolhe uma de três rotas para cada pergunta. As rotas são a de número, a simples e a forte. A de número é respondida na máquina, pelo modelo local, e não gasta o limite. A simples é respondida por um modelo barato de fora, pago por uso, e não gasta o limite. A forte é respondida por um modelo de fora, pago por uso, e gasta o limite. A regra de cada uma está em Journey.
- Alcance da rota de número: o CPF ou CNPJ formatado conta quando está na mensagem, no texto do anexo ou num turno anterior da mesma conversa. Uma conversa não afeta a outra.
- Rota à vista: a pessoa vê a rota escolhida assim que envia a pergunta, antes de a resposta chegar.
- Reserva da rota simples: um modelo barato de fora, pago por uso. O julgamento de 29/11/2026 disse que a resposta dada na máquina não serve, e a rota simples passou para esse modelo.
- Perfis: três, fixos. O administrador é o time de tecnologia, vê a empresa toda, não tem setor e não pergunta no chat. O gestor de setor vê só o próprio setor e também pergunta. O colaborador vê o próprio consumo e o próprio limite.
- Elenco: oito pessoas em três setores. Um administrador, três gestores e quatro colaboradores, dois em cada um de dois setores. O terceiro setor fica sem uso. O elenco é o ponto de partida do cadastro. Os 200 colaboradores existem só no cenário, no ponto de empate e no simulador.
- Contador no chat: os tokens de entrada e de saída de cada turno e o custo dele, ao lado da rota, e uma barra com o total da pessoa contra o limite dela. Junto da barra, o total do mês da pessoa em tokens de entrada, tokens de saída e custo.
- Custo à vista de quem usa: colaborador e gestor veem o próprio custo, por turno no chat e no total do mês na página de uso, para usarem sabendo quanto custa. Ninguém vê o custo de um colega; o gestor continua vendo o do setor e o administrador o da empresa. O custo aparece em dólar e, quando uma cotação do dólar foi informada por quem instala o produto, também em real, com a palavra "estimado" e a cotação à vista. Sem cotação informada, aparece só o dólar.
- Página de uso: tokens, custo, percentual do limite consumido, turnos por rota, custo por modelo e economia estimada. O alcance de cada perfil está em Journey.
- Séries no tempo (decisão de 10/12/2026): em "Uso", cada perfil vê, no alcance que já tem, os tokens e o custo por período, separados por rota. Em "Indicadores", o administrador vê o custo por pessoa e as pessoas ativas ao longo do tempo. A pessoa escolhe o período: dia, semana, mês ou ano. Período sem uso mostra o estado vazio, sem número inventado.
- Ranking por rota e motivo (decisão de 10/12/2026): um ranking por pessoa de quantos turnos ela fez em cada rota e por qual motivo, tirado do registro, sem texto de conversa. Aparece no alcance de cada perfil, como a página de uso: a pessoa vê só o dela, o gestor o do setor, o administrador o da empresa. Entrou no lugar do ranking de temas, que está em Out.
- Gráfico do registro (decisão de 10/12/2026): acima da tabela do registro, a contagem de eventos por dia no mês escolhido, por tipo. Segue os mesmos filtros e o mesmo alcance da tabela e não mostra texto de conversa.
- Economia estimada: na rota de número, quanto os tokens respondidos na máquina custariam no preço do modelo forte. Na rota simples, a diferença entre o preço do modelo forte e o do barato. Sempre com a palavra "estimado". As duas rotas aparecem separadas. Um turno da rota simples já respondido na máquina continua no preço inteiro do modelo forte. Na mesma tela ficam o custo mensal da máquina e o saldo, quando esse custo for informado.
- Limite: em tokens por mês. Só a rota forte gasta o limite. O administrador define o teto de cada setor. O gestor define o limite de cada pessoa do setor, e o próprio, dentro do teto. O que ele não distribui é a reserva do setor. Limites e bônus somados nunca passam do teto.
- Bônus: vale só no mês. O da pessoa é dado pelo gestor e sai da reserva do setor. O do setor é o administrador subindo o teto daquele mês.
- Registro: de cada turno ficam quando foi, quem perguntou, o setor, a rota, o motivo da rota numa frase, o modelo que respondeu, os tokens e o custo. O texto da conversa não entra. O registro guarda também o que não virou resposta: a pergunta bloqueada por limite, a entrada recusada e o anexo recusado. Guarda ainda a troca de pessoa feita pelo atalho da demonstração: quando foi, quem entrou e quem passou a ser visto, sem texto, sem rota, sem tokens e sem custo (decisão de 10/12/2026). Só o administrador vê esse evento. Ele não conta como uso, não gasta limite e não entra em pessoas ativas.
- Frase de segurança: "Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível."
- Medição: o mesmo conjunto em duas passagens, uma toda no modelo forte e outra pelo switch, com o custo de cada uma.
- Ponto de empate: quantos tokens por pessoa por mês fazem o pago por uso custar o mesmo que a licença. Não há preço de máquina da empresa para dividir pelos 200 colaboradores. Aparece como faixa, com tradução aproximada em turnos pelo tamanho médio de turno medido no conjunto.
- Conjunto: cerca de 20 perguntas fictícias, com algumas conversas de mais de um turno. Cobre as três rotas e um contrato sem número. Não é uso do chat: fica fora da página de uso e dos limites.
- Qualidade: o julgamento do autor, em 29/11/2026 e mantido em 30/11/2026, é que a resposta da rota simples dada na máquina não serve. A referência é a passagem toda no modelo forte.
- Uso de preparação: antes da banca o chat novo é usado de verdade em nome do elenco, no mês da banca, até existirem turnos das três rotas, uso nos dois setores que têm colaboradores, uma pessoa acima de 80% do limite, uma bloqueada, uma sem limite definido e um setor sem uso. Nenhum número da página de uso do produto medido é digitado à mão.
- Dados de exemplo (decisão de 10/12/2026): existe uma segunda abertura do produto, à parte, só com dados fictícios e com mais pessoas fictícias que o elenco, feita para dar forma às séries no tempo. Tudo nela é exemplo, e toda tela dela traz a marca "dados de exemplo". O produto da demonstração ao vivo continua só com o que foi medido. Nenhum número de exemplo aparece na mesma tela que um medido, e nada de exemplo entra no que os documentos chamam de medido.

Regra de corte:

- Núcleo, que não sai: o chat novo respondendo nas três rotas, com a rota, o contador, o aviso e o bloqueio; a distribuição de limite pelo gestor e o teto pelo administrador; as duas passagens medidas; o ponto de empate; a frase de segurança; a página de uso do administrador com tokens e custo por pessoa e por setor; o painel de indicadores.
- Fila dos itens de 10/12/2026, que saem antes de qualquer item da fila seguinte, do primeiro ao último a sair: o envio de imagem do avatar; a troca de perfil e de setor pelo administrador, com a regra das conversas; o ranking por rota e motivo; o gráfico do registro; as séries no tempo e o produto com dados de exemplo; o atalho "Trocar de pessoa" só para o administrador, voltando a valer para todos; a cor do avatar e a edição do nome; o cargo e a marca "primeiro acesso pendente"; os botões de vitrine da entrada e da tela de modelos.
- Fila, do primeiro ao último a sair: as telas de vitrine; a tela de modelos; a página "Como funciona", ficando o diagrama na apresentação; a pesquisa; o cadastro de pessoas, ficando o elenco fixo; a entrada com senha, ficando a escolha de uma pessoa do elenco; a tela inicial do colaborador e a do gestor, abrindo cada um no chat; o simulador de retorno, ficando o ponto de empate na apresentação; os bônus; o registro em tela própria, ficando o motivo da rota e os tokens no turno do chat; a leitura das conversas pelo gestor; a economia estimada na página de uso, ficando o custo por modelo.
- 08/12/2026: se o chat novo ainda não responde nas três rotas, a fila inteira sai de uma vez.
- No dia da tag, que o autor cria quando avisar: cada item da fila que não estiver funcionando para a pessoa a quem serve sai, na ordem, e passa para Out com o motivo. Nada entra depois da tag.
- Quem decide: Yang Oliveira.

Out:

- Histórico compartilhado do setor - o chat é individual. Ninguém lê a conversa de um colega.
- Administrador lendo conversas - o administrador vê uso e custo, não texto.
- Gestor perguntando dentro da conversa de outra pessoa - ele só lê.
- Apagar uma pessoa junto com os turnos dela - o custo do mês mudaria. A pessoa é desativada.
- Trocar de fornecedor de modelo pela tela e escolher modelo por pessoa, funcionando - os três modelos são os medidos, e quem usa o modelo forte é quem tem limite. Na tela de modelos ficam só os controles de vitrine, marcados "Em breve". Reabre com as duas passagens medidas de novo para o modelo trocado.
- Troca de senha pela pessoa e senha provisória no primeiro acesso - ficam para depois da banca, por decisão de 10/12/2026. Uma senha trocada e esquecida travaria a pessoa na demonstração, e a recuperação de senha não conecta a nada.
- Renomear as rotas - os nomes "de número", "simples" e "forte" ficam, por decisão de 10/12/2026. Estão no registro gravado, nos testes e nos documentos da banca, e "Sensível" prometeria mais que a frase de segurança, que cobre só CPF e CNPJ formatados.
- Excel - o único anexo é PDF de texto.
- Nota fiscal como arquivo próprio - mesmo motivo: só PDF de texto entra como anexo.
- PDF escaneado - o anexo precisa ser PDF de texto.
- Skill funcionando no chat - saiu no recorte. Fica só a tela de vitrine, marcada "Em breve".
- MCP funcionando no chat - saiu no recorte. Fica só a tela de vitrine, marcada "Em breve".
- Memória entre conversas - cada conversa tem só os próprios turnos. A página de uso e o registro saem do que aconteceu em cada turno.
- Matriz configurável de permissões - os perfis são três e fixos, e ninguém edita permissão.
- Cinco fornecedores - bastam três modelos: o local, o forte e o barato de reserva.
- Segunda chamada - era do escopo antigo. Na rota de número não há segunda resposta.
- Tratar o modelo local como prova de LGPD, memória ou precisão - ele responde a rota de número, a qualidade na rota simples foi julgada pelo autor no conjunto, não provada, e a frase de segurança não cita lei.
- Pedido de bônus dentro do produto - o gestor pede ao administrador pelos canais normais da empresa. No produto existe só o teto alterado.
- Texto da conversa no registro - o registro explica rota e custo. O texto fica só na conversa, lida por quem a escreveu e pelo gestor do setor.
- Marca de "sigiloso" feita pelo colaborador - a garantia cobre só CPF e CNPJ formatados.
- Detecção de outros dados sensíveis, inclusive CPF ou CNPJ sem pontuação - ninguém garante reconhecer todo dado sensível, e a frase de segurança deixaria de ser verdadeira.
- Teto para a empresa toda - o consumo é pago depois do uso e o administrador é a última parada.
- Números de exemplo no produto medido - nele, todo token mostrado foi realmente gasto. O exemplo vive só na abertura à parte, marcada "dados de exemplo".
- Comparação entre setores - continua fora. A evolução no tempo e o ranking por rota e motivo saíram daqui em 10/12/2026 e estão em In.
- Ranking de temas por pessoa - o tema só sai do texto da conversa, o registro não guarda texto e o administrador não lê conversa. Reabre se o tema for extraído na máquina e visto só por quem já lê o texto: a própria pessoa e o gestor do setor.
- Cotação do dólar buscada num serviço de fora - a cotação é informada por quem instala, para o valor em real não mudar entre o ensaio e a banca nem depender de um terceiro.
- Colaborador vendo o custo de um colega - cada pessoa vê só o próprio custo.
- Economia dos 200 colaboradores como resultado medido - depende de um uso por pessoa que não existe. O simulador mostra um cenário, com a premissa à vista.

Repositório: privado, por decisão de Yang Oliveira em 02/12/2026. A banca recebe acesso de leitura até a emissão dos certificados, em 18/12/2026.

Unchanged: empresa, dados e setores continuam fictícios. As três rotas, o que gasta o limite, o que o registro guarda de cada turno e a frase de segurança continuam como estavam. Em 10/12/2026 o registro ganhou o evento da troca de pessoa; o que já estava gravado não é reescrito. A frase segue verdadeira com conversas separadas, porque "a conversa anterior" passa a ser a conversa em que a pessoa está.

## Journey

| State | What should happen | Person sees |
|---|---|---|
| Alguém abre o produto | Entra com e-mail e senha. | A tela de entrada. |
| Alguém clica em "Entrar com SSO" ou "Entrar com Google" | Nada acontece. Nada conecta. | Os dois botões na tela de entrada, sem ação. |
| Alguém clica em "Esqueci minha senha" | Abre o passo de recuperação, só visual. Enviar não faz nada: nenhum e-mail sai e nada é gravado. | O campo de e-mail, o botão de enviar e o caminho de volta para a entrada. |
| E-mail ou senha errados, ou pessoa desativada | Não entra. | Que o e-mail ou a senha não conferem. |
| Na demonstração, quem entrou como administrador troca de pessoa | Passa a ser outra pessoa do elenco, sem digitar a senha de novo. O atalho continua à vista depois da troca, para voltar. Cada troca, inclusive a volta, fica no registro como "troca de pessoa", com quem entrou, quem passou a ser visto e quando, sem texto. | A lista do elenco, com o perfil e o setor de cada pessoa, e depois a tela inicial da pessoa escolhida. |
| Quem entrou como gestor ou colaborador procura o atalho | Não troca de pessoa. | Nenhum atalho no menu. |
| Pessoa entra | Abre a tela inicial do perfil dela. | O colaborador vê o limite e os turnos por rota. O gestor vê a reserva, quem passou de 80% e quem está bloqueado. O administrador vê o painel de indicadores. |
| Administrador cria uma pessoa | A pessoa passa a existir com perfil e setor, sem limite definido. | A pessoa na lista. O gestor do setor a vê para definir o limite. |
| Pessoa criada ainda não entrou nenhuma vez | Fica marcada até a primeira entrada. A senha é a mesma de antes; nada muda na entrada. | O administrador vê "primeiro acesso pendente" ao lado da pessoa. |
| Administrador desativa uma pessoa | Ela não entra mais. O limite dela volta para a reserva do setor. Os turnos dela continuam no registro e no custo do mês. | A pessoa marcada como desativada. |
| Administrador muda uma pessoa de setor | O limite e o bônus dela voltam para a reserva do setor antigo. Ela chega ao setor novo sem limite definido. O consumo do mês acompanha a pessoa. Os turnos já gravados continuam no registro e no custo do setor antigo. | A pessoa no setor novo, sem limite definido. O gestor de lá a vê para definir o limite. |
| Pessoa que mudou de setor abre uma conversa antiga | Lê os turnos e não pergunta mais nela. Conversa nova nasce no setor novo. | A conversa só para leitura, com o aviso de que ela é do setor anterior e o caminho para começar uma nova. |
| Gestor abre as conversas de quem veio de outro setor | Lê só as conversas que nasceram no setor dele. As que nasceram no setor antigo continuam com o gestor de lá. | Só as conversas novas da pessoa. |
| Administrador muda um gestor para colaborador | Ela fica no setor, com o limite e as conversas, e perde a leitura da equipe e a distribuição de limite. O setor fica sem gestor até outro ser nomeado, e os limites já dados continuam valendo. | A pessoa como colaborador. |
| Administrador muda um colaborador para gestor | Só acontece se o setor não tiver gestor. Há um gestor por setor. | A pessoa como gestor, ou a recusa com o nome de quem já é gestor do setor. |
| Administrador muda alguém para administrador | A pessoa perde o chat e o setor. O limite dela volta para a reserva. Os turnos continuam no registro e no custo do mês. As conversas dela continuam com o gestor do setor em que nasceram. | A pessoa como administrador, sem setor. |
| Administrador muda um administrador para gestor ou colaborador | A pessoa recebe um setor e chega sem limite definido. O último administrador ativo não muda de perfil. | A pessoa no setor, sem limite definido, ou a recusa quando ela é o último administrador. |
| Administrador abre o painel de indicadores | Cada indicador mostra baseline, meta e valor medido. | Um cartão por indicador, e quantos turnos com CPF ou CNPJ formatado ficaram na máquina. |
| Indicador ainda sem valor medido | Não mostra número inventado. | "Ainda não medido." |
| Administrador abre o simulador de retorno | Informa pessoas, preço da licença e perguntas por pessoa por dia. O custo por turno é o medido no conjunto. | O custo pago por uso contra o das licenças, o ponto de empate e o aviso de que é simulação, sem custo de máquina e sem PDF longo na medição. |
| Administrador abre a tela de modelos | Só leitura. "Trocar modelo" e "Modelo por pessoa" não fazem nada. | Os três modelos, a rota de cada um e o preço, e os dois controles marcados "Em breve". |
| Pessoa pesquisa um texto | Procura só nas próprias conversas. | As conversas em que o texto aparece, ou "nada encontrado". |
| Qualquer pessoa abre "Como funciona" | Mostra a jornada de uma mensagem. | O diagrama e a frase de segurança. |
| Pessoa abre "Skills corporativas" ou "MCP corporativo" | Nada funciona ali. | Uma tela estática marcada "Em breve". |
| Colaborador ou gestor entra | Abre o próprio chat. | As suas conversas, e só as suas, a barra com o total dele contra o limite e o total do mês em tokens de entrada, de saída e custo. |
| Pessoa entra pela primeira vez, sem conversas | Pode começar uma conversa. | A lista vazia e o campo de pergunta. |
| Pessoa começa uma conversa nova | A conversa nova não herda nada das anteriores. | Uma conversa vazia. |
| Pessoa volta a uma conversa antiga | Continua de onde parou, com os turnos anteriores valendo para a rota. | Os turnos daquela conversa, cada um com a rota, o motivo, os tokens de entrada e de saída e o custo. |
| Administrador tenta perguntar | Não tem chat e não pergunta. | O menu dele não traz o chat. |
| Pessoa tenta abrir o que não é dela: a conversa de outra pessoa, ou o uso e as conversas de outro setor | É recusada. Nada vira turno. O registro guarda "entrada recusada", com quem e quando, sem texto. | A recusa, sem resposta e sem turno novo. |
| Pessoa envia uma pergunta | A rota é escolhida na hora. | A rota e o motivo antes de a resposta chegar. |
| Pergunta com CPF ou CNPJ formatado na mensagem, no texto do anexo ou num turno anterior da mesma conversa | Rota de número. A resposta é dada na máquina e o texto não sai. Não há segunda resposta. Os tokens não gastam o limite. | A resposta e, no turno, a rota de número e os tokens. |
| Pedido curto e direto, sem esse número | Rota simples. A resposta é dada pelo modelo barato de fora. Os tokens não gastam o limite. | A resposta e, no turno, a rota simples, o modelo barato e os tokens. |
| Qualquer outra pergunta, inclusive contrato quando não há esse número na mensagem, no anexo nem na conversa | Rota forte. Responde o modelo forte, de fora. Os tokens gastam o limite da pessoa. | A resposta e, no turno, a rota forte e os tokens. O total contra o limite sobe. |
| Pergunta com CPF ou CNPJ sem pontuação | Não é rota de número. Segue a regra das outras duas e o texto sai para um modelo de fora. Curta e direta, vai para a rota simples. | A rota simples ou a forte no turno, como em qualquer outra pergunta. |
| Pessoa anexa um PDF de texto | O texto do anexo vale para a rota junto com a mensagem. Pergunta com anexo nunca é rota simples. | O nome do arquivo na pergunta e, no turno, a rota. |
| Pessoa envia um arquivo que não é PDF de texto | É recusado no envio. Nada vira turno e nada sai da máquina. O registro guarda "anexo recusado", com quem, o setor e quando, sem conteúdo. | "Só aceito PDF de texto. Este arquivo não pôde ser lido." |
| Pessoa chega a 80% do limite | Nada é bloqueado. | Um aviso no chat. |
| Pessoa chega a 100% do limite | A rota forte para de responder a ela. A rota simples e a rota de número continuam. O registro guarda "bloqueado por limite", com quem e quando, sem texto. Nada entra na conversa. | Que atingiu o limite e que quem aumenta é o gestor do setor. |
| Colaborador sem limite definido | A rota forte não responde. A rota simples e a rota de número continuam. | "Seu gestor ainda não definiu o seu limite." |
| Setor sem teto definido | A rota forte não responde a ninguém do setor. A rota simples e a rota de número continuam. | O gestor vê "o administrador ainda não definiu o teto do setor". |
| Gestor distribui o limite | Define o limite de cada pessoa do setor, e o próprio, até o teto. O que não distribui fica como reserva. A soma nunca passa do teto. | O teto, o que está distribuído e a reserva. |
| Gestor dá bônus a uma pessoa | O bônus sai da reserva e vale só naquele mês. A pessoa bloqueada volta a ter a rota forte. | O gestor vê a reserva menor. A pessoa vê o limite maior naquele mês. |
| Reserva do setor zerada | O gestor não consegue dar bônus. Ele tira de outra pessoa ou pede ao administrador, fora do produto. | O gestor vê a reserva em zero. |
| Administrador sobe o teto de um setor | O teto daquele mês aumenta e a diferença entra na reserva. Não há teto para a empresa toda. | O administrador vê o novo teto. O gestor vê a reserva maior. |
| Administrador tenta baixar o teto para menos do que já está distribuído | Não consegue. Primeiro o gestor reduz os limites. | O administrador vê quanto do teto está distribuído. |
| Virada do mês | Os contadores zeram e os bônus acabam. Limites e tetos continuam. | Cada pessoa vê o consumo do mês em zero. |
| Gestor abre as conversas da equipe | Lê as conversas das pessoas do próprio setor. Não pergunta nelas. As dele ninguém mais lê. | Por pessoa, as conversas e os turnos, com o texto, a rota e os tokens. |
| Gestor de um setor sem colaboradores abre as conversas da equipe | A área mostra o estado vazio. | "Nenhuma conversa na equipe." |
| Colaborador olha o próprio uso | Vê só o que é dele. | Os seus tokens, o seu limite, o seu custo do mês e os seus turnos no registro, cada um com o custo. Nenhum valor de outra pessoa. |
| Gestor abre a página de uso | Vê só o próprio setor. | Por pessoa e no total do setor: tokens, custo, percentual do limite, turnos por rota, custo por modelo e economia estimada. O registro dos turnos do setor. |
| Administrador abre a página de uso | Vê a empresa toda. | Por setor e no total da empresa: os mesmos números, com o total sem teto. O registro de todos os turnos. |
| Uma cotação do dólar foi informada | Todo custo mostrado em dólar aparece também em real, calculado por essa cotação. | O valor em real com a palavra "estimado" e a cotação usada. |
| Nenhuma cotação foi informada | O custo aparece só em dólar. Nenhum valor em real é inventado. | Só o dólar. |
| Pessoa escolhe o período em "Uso" | Mostra os tokens e o custo por dia, semana, mês ou ano, por rota, só no alcance dela. | O gráfico do período escolhido. |
| Administrador escolhe o período em "Indicadores" | Mostra o custo por pessoa e as pessoas ativas ao longo do tempo. | O gráfico do período escolhido. |
| Período sem nenhum uso | Não mostra número inventado. | O estado vazio, com "nenhum uso neste período". |
| Pessoa abre o ranking por rota e motivo | Conta os turnos de cada pessoa por rota e por motivo, a partir do registro, só no alcance de quem abre. Nenhum texto de conversa é lido. | A lista de pessoas ordenada, com os turnos por rota e os motivos. O colaborador vê só a própria linha. |
| Pessoa abre o registro | Acima da tabela, a contagem de eventos por dia no mês escolhido, por tipo, com os mesmos filtros e o mesmo alcance da tabela. | O gráfico e a tabela, sem texto de conversa. |
| Alguém abre o produto com dados de exemplo | Tudo o que aparece é fictício e está separado do produto medido. | A marca "dados de exemplo" em toda tela. |
| Setor sem uso no mês | A página mostra o estado vazio, sem número inventado. | Zero e "nenhum uso neste mês". |
| Um turno é registrado | Ficam quando foi, quem perguntou, o setor, a rota, o motivo numa frase, o modelo que respondeu, os tokens e o custo. O texto não entra. | Motivos como "havia CPF na mensagem", "pedido curto e direto" ou "nenhum dos dois". |
| A página mostra a economia estimada | Na rota de número, mostra quanto os tokens respondidos na máquina custariam no modelo forte. Na rota simples, mostra a diferença entre o preço do modelo forte e o do barato. Desconta o custo mensal da máquina quando ele vier informado. | O valor com a palavra "estimado", o custo da máquina e o saldo. Sem valor da máquina, "custo da máquina não incluído". |
| O conjunto passa todo no modelo forte | O custo dessa passagem é medido. As respostas viram a referência de qualidade. Nada disso entra na página de uso nem nos limites. | Autor e banca veem o custo da passagem. |
| O mesmo conjunto passa pelo switch | O custo dessa passagem é medido. A rota de número não tem custo por uso. A rota simples tem o custo do modelo barato. A rota de número fica fora da qualidade. | Autor e banca veem os dois custos lado a lado. |
| O ponto de empate é mostrado | Mostra quantos tokens por pessoa por mês empatam com a licença. Um extremo é o uso todo na rota forte, o outro é o uso todo na rota simples. A mistura do conjunto aparece como um ponto, marcada como escolha do autor. Sem valor de máquina, o ponto de empate não fabrica esse custo. | Autor e banca veem a faixa na apresentação, com a licença marcada como preço de tabela. |
| O autor julga a qualidade | A resposta da rota simples dada na máquina não serve. A rota simples fica no modelo barato de fora. A referência é a passagem toda no modelo forte. | A banca vê o julgamento ao lado do custo. |

## Open questions

1. O colaborador é avisado de que o gestor lê as conversas dele? - padrão adotado: sim, com um aviso fixo no chat.
2. Como a apresentação divide o tempo? - padrão adotado: o do material do curso, com 10 minutos de apresentação (2 de dor e problema, 4 de demonstração, 2 de indicadores, 2 de falhas e passagem de bastão) e 10 de perguntas.
3. Regra da rota simples, numa frase que a pessoa entenderia - padrão adotado: "pedido curto e direto".
