# Chat corporativo com switch

> Leia este PRD e tome a aposta como fechada. Não a derive de novo.
> Status: confirmed by Yang Oliveira, 29/11/2026

## Situation

- Effort: ainda não construído. É um protótipo didático de certificação FDE, com empresa, dados e setores fictícios. O autor, Yang Oliveira, apresenta na banca e o projeto acaba ali.
- Decision: fechada por Yang Oliveira em 25/11/2026: construir o recorte menor. No mesmo dia o próprio autor emendou o recorte: o projeto passa a ser a troca descrita em Problem, e a comparação de custo vira a evidência dela. Vale o que está em Boundary. Desde 29/11/2026 o projeto é desenvolvido só pelo autor, sem par, e não há outra leitura pendente.
- In flight: o glossário e o registro de decisão do projeto ainda descrevem o escopo antigo (rota simples no modelo local, skill e MCP na demo, segunda chamada). Esse escopo não vale. Onde houver conflito, vale este documento, que não atualiza nenhum dos dois.
- At stake: errar o recorte custa a entrega. A banca avalia a tag de 12/12/2026 e acontece em 15/12/2026, com até 20 minutos por grupo, que o autor divide em 4 de apresentação, 6 de demonstração e 10 de perguntas. É caminho sem volta.

## Problem

Construção. Uma empresa fictícia de 200 colaboradores troca licenças individuais de IA por um chat interno pago por uso, mais um modelo local. O custo dela passa a ser o consumo pago por uso e a máquina que roda o modelo local. Esta peça existe para a banca ver duas coisas: até que uso por pessoa a troca custa o mesmo que a licença, e que a empresa consegue ver, limitar e conferir esse uso. Sem a peça, a entrega para. É agora porque a tag que a banca avalia é a de 12/12/2026.

Nenhum número foi medido ainda. O custo do conjunto de perguntas nas duas passagens vai ser medido. O preço de licença de US$ 20 a 30 por usuário é preço de tabela, não o retorno medido. Não há máquina da empresa a precificar: a demo roda no computador pessoal do autor, e a página de uso segue com "custo da máquina não incluído" enquanto o valor mensal não vier informado. O uso por pessoa não existe, porque a empresa é fictícia, e por isso o projeto não afirma que a empresa economiza.

## Success

- Worked if: na banca de 15/12/2026, sobre a tag de 12/12/2026, aparecem lado a lado o custo do conjunto todo no modelo forte e o custo do mesmo conjunto pelo switch, o ponto de empate com a linha da máquina e o julgamento de qualidade da rota simples. Na demonstração, colaborador, gestor e administrador aparecem cada um no seu estado de uso e de limite.
- Going wrong: 04/12/2026 chega sem o núcleo pronto.
- Review: 04/12/2026 e 09/12/2026, antes da tag de 12/12/2026 - Yang Oliveira.

## Boundary

In:

- Entrada por setor: uma pessoa entra num setor por vez e vê o histórico daquele setor, com a rota de cada turno.
- Pergunta: a mensagem e, se houver, um PDF de texto.
- Switch: escolhe uma de três rotas para cada pergunta. As rotas são a de número, a simples e a forte. A de número é respondida na máquina, pelo modelo local, e não gasta o limite. A simples é respondida por um modelo barato de fora, pago por uso, e não gasta o limite. A forte é respondida por um modelo de fora, pago por uso, e gasta o limite. A regra de cada uma está em Journey.
- Reserva da rota simples: um modelo barato de fora, pago por uso. O julgamento de 29/11/2026 disse que a resposta dada na máquina não serve, e a rota simples passou para esse modelo. Ela não gasta o limite.
- Perfis: três, fixos. O administrador é o time de tecnologia, vê a empresa toda, não tem setor e não pergunta no chat. O gestor de setor vê só o próprio setor e também pergunta nele. O colaborador vê o próprio consumo e o próprio limite.
- Elenco: oito pessoas em três setores. Um administrador, três gestores e quatro colaboradores, dois em cada um de dois setores. O terceiro setor fica sem uso. Os 200 colaboradores existem só no cenário e no ponto de empate.
- Contador no chat: os tokens de cada turno, ao lado da rota, e o total da pessoa contra o limite dela.
- Página de uso: tokens, custo, percentual do limite consumido, turnos por rota, custo por modelo e economia estimada. O alcance de cada perfil está em Journey.
- Economia estimada: na rota de número, quanto os tokens respondidos na máquina custariam no preço do modelo forte. Na rota simples, a diferença entre o preço do modelo forte e o do barato. Sempre com a palavra "estimado". As duas rotas aparecem separadas. Um turno da rota simples já respondido na máquina continua no preço inteiro do modelo forte. Na mesma tela ficam o custo mensal da máquina e o saldo.
- Limite: em tokens por mês. Só a rota forte gasta o limite. A rota simples e a rota de número não gastam. O administrador define o teto de cada setor. O gestor define o limite de cada pessoa do setor, e o próprio, dentro do teto. O que ele não distribui é a reserva do setor. Limites e bônus somados nunca passam do teto.
- Bônus: vale só no mês. O da pessoa é dado pelo gestor e sai da reserva do setor. O do setor é o administrador subindo o teto daquele mês.
- Registro: de cada turno ficam quando foi, quem perguntou, o setor, a rota, o motivo da rota numa frase, o modelo que respondeu, os tokens e o custo. O texto da conversa não entra. O registro guarda também o que não virou resposta: a pergunta bloqueada por limite e a entrada recusada.
- Frase de segurança: "Quando a pergunta, o anexo ou a conversa anterior trazem um CPF ou CNPJ formatado, a resposta é dada na máquina e o texto não sai da empresa. Fora desse caso não há garantia: a pergunta pode ser respondida por um modelo de fora, mesmo que traga outro dado sensível."
- Medição: o mesmo conjunto em duas passagens, uma toda no modelo forte e outra pelo switch, com o custo de cada uma.
- Ponto de empate: quantos tokens por pessoa por mês fazem o pago por uso custar o mesmo que a licença. Não há preço de máquina da empresa para dividir pelos 200 colaboradores. Aparece como faixa, com tradução aproximada em turnos pelo tamanho médio de turno medido no conjunto.
- Conjunto: cerca de 20 perguntas fictícias, com algumas conversas de mais de um turno. Cobre as três rotas e um contrato sem número. Não é uso do chat: fica fora da página de uso e dos limites.
- Qualidade: o julgamento do autor, em 29/11/2026, é que a resposta da rota simples dada na máquina não serve. A referência é a passagem toda no modelo forte.
- Uso de preparação: antes da banca o chat é usado de verdade em nome do elenco, até existir uma pessoa acima de 80% do limite, uma bloqueada, uma sem limite definido e um setor sem uso. Nenhum número da página de uso é digitado à mão.

Regra de corte:

- Núcleo, que não sai: as três rotas, as duas passagens medidas, o ponto de empate, a frase de segurança e a página de uso do administrador com tokens e custo por pessoa e por setor.
- Fila, do primeiro ao último a sair: os bônus; o registro em tela própria, ficando o motivo da rota e os tokens no turno do chat; o perfil de gestor, passando o administrador a definir também o limite de cada pessoa; a economia estimada na página de uso, ficando o custo por modelo; o bloqueio aos 100%, ficando o contador e o aviso.
- 04/12/2026: o núcleo tem de estar pronto. Se não estiver, a fila inteira sai de uma vez.
- 09/12/2026: cada item da fila que não estiver funcionando para a pessoa a quem serve sai, na ordem, e passa para Out com o motivo. Depois desse dia nada novo entra até a tag.
- Quem decide nas duas datas: Yang Oliveira.

Out:

- Excel - o único anexo é PDF de texto.
- Nota fiscal como arquivo próprio - mesmo motivo: só PDF de texto entra como anexo.
- PDF escaneado - o anexo precisa ser PDF de texto.
- Skill - era do escopo antigo da demo e saiu no recorte.
- MCP - era do escopo antigo da demo e saiu no recorte.
- Memória por setor - o setor tem o histórico e nada além dele. A página de uso e o registro saem do que aconteceu em cada turno.
- Matriz configurável de permissões - os perfis são três e fixos, e ninguém edita permissão.
- Cinco fornecedores - bastam três modelos: o local, o forte e o barato de reserva.
- Chat feito do zero - saiu no recorte.
- Segunda chamada - era do escopo antigo. Na rota de número não há segunda resposta.
- Tratar o modelo local como prova de LGPD, memória ou precisão - ele responde a rota de número, a qualidade na rota simples foi julgada pelo autor no conjunto, não provada, e a frase de segurança não cita lei.
- Pedido de bônus dentro do produto - o gestor pede ao administrador pelos canais normais da empresa. No produto existe só o teto alterado.
- Texto da conversa no registro - o registro explica rota e custo. O texto fica só no histórico do setor.
- Marca de "sigiloso" feita pelo colaborador - a garantia cobre só CPF e CNPJ formatados.
- Detecção de outros dados sensíveis - ninguém garante reconhecer todo dado sensível, e a frase de segurança deixaria de ser verdadeira.
- Teto para a empresa toda - o consumo é pago depois do uso e o administrador é a última parada.
- Números de exemplo digitados na página de uso - todo token mostrado foi realmente gasto.
- Ranking, evolução no tempo e comparação entre setores - o ranking já sai da lista por pessoa, e uma empresa fictícia não tem período de uso.
- Projeção de economia para os 200 colaboradores - depende de um uso por pessoa que não existe.

Unchanged: empresa, dados e setores continuam fictícios, e o projeto termina na banca. Nada aqui vira uso real. O histórico continua sendo do setor: quem tem entrada nele lê as conversas dele.

## Journey

| State | What should happen | Person sees |
|---|---|---|
| Pessoa com entrada abre um setor | Entra naquele setor, um por vez. | O histórico daquele setor, com a rota e os tokens de cada turno, e o total dela contra o limite. |
| Pessoa sem entrada tenta abrir um setor | É recusada antes de virar pergunta. Nada entra no histórico. O registro guarda "entrada recusada", com quem e quando, sem texto. | A recusa, sem resposta e sem turno novo. |
| Pergunta com CPF ou CNPJ formatado na mensagem, no texto do anexo ou num turno anterior do mesmo histórico | Rota de número. A resposta é dada na máquina e o texto não sai. Não há segunda resposta. Os tokens não gastam o limite. | A resposta e, no turno, a rota de número e os tokens. |
| Pedido curto e direto, sem esse número | Rota simples. A resposta é dada pelo modelo barato de fora. Os tokens não gastam o limite. | A resposta e, no turno, a rota simples, o modelo barato e os tokens. |
| Qualquer outra pergunta, inclusive contrato quando não há esse número na mensagem, no anexo nem no histórico | Rota forte. Responde o modelo forte, de fora. Os tokens gastam o limite da pessoa. | A resposta e, no turno, a rota forte e os tokens. O total contra o limite sobe. |
| Pessoa chega a 80% do limite | Nada é bloqueado. | Um aviso no chat. |
| Pessoa chega a 100% do limite | A rota forte para de responder a ela. A rota simples e a rota de número continuam. O registro guarda "bloqueado por limite", com quem e quando, sem texto. Nada entra no histórico. | Que atingiu o limite e que quem aumenta é o gestor do setor. |
| Colaborador sem limite definido | A rota forte não responde. A rota simples e a rota de número continuam. | "Seu gestor ainda não definiu o seu limite." |
| Setor sem teto definido | A rota forte não responde a ninguém do setor. A rota simples e a rota de número continuam. | O gestor vê "o administrador ainda não definiu o teto do setor". |
| Gestor distribui o limite | Define o limite de cada pessoa do setor, e o próprio, até o teto. O que não distribui fica como reserva. A soma nunca passa do teto. | O teto, o que está distribuído e a reserva. |
| Gestor dá bônus a uma pessoa | O bônus sai da reserva e vale só naquele mês. A pessoa bloqueada volta a ter a rota forte. | O gestor vê a reserva menor. A pessoa vê o limite maior naquele mês. |
| Reserva do setor zerada | O gestor não consegue dar bônus. Ele tira de outra pessoa ou pede ao administrador, fora do produto. | O gestor vê a reserva em zero. |
| Administrador sobe o teto de um setor | O teto daquele mês aumenta e a diferença entra na reserva. Não há teto para a empresa toda. | O administrador vê o novo teto. O gestor vê a reserva maior. |
| Administrador tenta baixar o teto para menos do que já está distribuído | Não consegue. Primeiro o gestor reduz os limites. | O administrador vê quanto do teto está distribuído. |
| Virada do mês | Os contadores zeram e os bônus acabam. Limites e tetos continuam. | Cada pessoa vê o consumo do mês em zero. |
| Colaborador olha o próprio uso | Vê só o que é dele. | Os seus tokens, o seu limite e os seus turnos no registro. Nenhum valor em dinheiro. |
| Gestor abre a página de uso | Vê só o próprio setor. | Por pessoa e no total do setor: tokens, custo, percentual do limite, turnos por rota, custo por modelo e economia estimada. O registro dos turnos do setor. |
| Administrador abre a página de uso | Vê a empresa toda. | Por setor e no total da empresa: os mesmos números, com o total sem teto. O registro de todos os turnos. |
| Setor sem uso no mês | A página mostra o estado vazio, sem número inventado. | Zero e "nenhum uso neste mês". |
| Um turno é registrado | Ficam quando foi, quem perguntou, o setor, a rota, o motivo numa frase, o modelo que respondeu, os tokens e o custo. O texto não entra. | Motivos como "havia CPF na mensagem", "pedido curto e direto" ou "nenhum dos dois". |
| A página mostra a economia estimada | Na rota de número, mostra quanto os tokens respondidos na máquina custariam no modelo forte. Na rota simples, mostra a diferença entre o preço do modelo forte e o do barato. Desconta o custo mensal da máquina quando ele vier informado. | O valor com a palavra "estimado", o custo da máquina e o saldo. Sem valor da máquina, "custo da máquina não incluído". |
| O conjunto passa todo no modelo forte | O custo dessa passagem é medido. As respostas viram a referência de qualidade. Nada disso entra na página de uso nem nos limites. | Autor e banca veem o custo da passagem. |
| O mesmo conjunto passa pelo switch | O custo dessa passagem é medido. A rota de número não tem custo por uso. A rota simples tem o custo do modelo barato. A economia aparece separada por rota e com o custo mensal da máquina descontado. A rota de número fica fora da qualidade. | Autor e banca veem os dois custos lado a lado. |
| O ponto de empate é mostrado | Mostra quantos tokens por pessoa por mês empatam com a licença. Um extremo é o uso todo na rota forte. A mistura do conjunto aparece como um ponto, marcada como escolha do autor. Uso respondido na máquina só carrega o custo da máquina. Sem esse valor, o ponto de empate não fabrica o custo. | Autor e banca veem a faixa na apresentação, com a licença marcada como preço de tabela. Não é tela de nenhum perfil. |
| O autor julga a qualidade | O autor, em 29/11/2026, diz que a resposta da rota simples dada na máquina não serve. A referência é a passagem toda no modelo forte. | A banca vê o julgamento ao lado do custo. |
| O julgamento diz que a resposta dada na máquina não serve | A rota simples passa para o modelo barato de fora e não gasta o limite. Só a rota forte gasta o limite e para. A economia estimada da rota simples fica a diferença entre o preço do modelo forte e o do barato. A frase de segurança não muda. | O turno da rota simples mostra o modelo barato. O ponto de empate ganha o extremo do uso todo na rota simples. |

## Open questions

1. Qual é o valor mensal da máquina, e qual é a fonte? - fechada em 29/11/2026 por Yang Oliveira: não há máquina da empresa a precificar; a demo roda no computador pessoal dele. Não entra preço de tabela para os 200 colaboradores. A página de uso segue com "custo da máquina não incluído" enquanto `machine_monthly_usd` não for informado.
2. A resposta dada na máquina serve na rota simples? - fechada em 29/11/2026: não serve. Yang Oliveira aceitou a recomendação a partir de `medicoes/20261129T204522561359.md`. Em q01 e q02 a resposta local inverte quem emite a nota de débito e o efeito no saldo. A rota simples passa para o modelo barato de fora e não gasta o limite. Só a rota forte gasta e trava. A economia estimada dela fica a diferença entre o preço do modelo forte e o do barato. A frase de segurança não muda. O plano dessa troca está aprovado.
3. O que a pessoa vê ao enviar um arquivo que não é PDF de texto? - não decidido. Falta essa linha em Journey.
4. Regra da rota simples, numa frase que a pessoa entenderia - padrão adotado: "pedido curto e direto".
5. Primeira entrada num setor ainda sem turnos - padrão adotado: a pessoa vê o histórico vazio e pode perguntar.
