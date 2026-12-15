# Changelog

O que mudou no chat corporativo com switch, por data, de 25/11/2026 até a tag `v1.0`. O motivo de cada decisão está em [.specs/STATE.md](.specs/STATE.md).

## v1.0, 15/12/2026

A versão que a banca de 15/12/2026 avalia. Nada entra depois dela.

- Chat individual com conversas separadas, entrada com e-mail e senha e três perfis fixos: colaborador, gestor de setor e administrador.
- Três rotas por pergunta: número (CPF ou CNPJ formatado, respondida na máquina), simples (pedido curto e direto, modelo barato de fora) e forte (o resto, o único que gasta o limite).
- Teto por setor, limite por pessoa, bônus do mês, aviso aos 80% e bloqueio da rota forte aos 100%.
- Uso, registro, indicadores, simulador de retorno, cadastro de pessoas, pesquisa, tela de modelos, "Como funciona" e o grupo "Para onde o produto cresce", com cinco vitrines de dados de exemplo: "API do switch", "Assistentes por setor", "Skills e MCP", "Canais" e "Gestão da plataforma".
- Custo em real primeiro, com o dólar ao lado, quando a cotação está informada.
- Menu em grupos e abas, que recolhe e muda de largura, e um (i) em cada tela que diz para que ela serve.
- O administrador muda o setor e o perfil das pessoas, com um gestor ativo por setor; cada conversa fica no setor em que nasceu; a imagem própria no avatar.
- Busca por pessoa na equipe do gestor e no registro, escolha do mês em "Uso" e no registro, e o total de tokens de cada conversa no histórico.
- Documentos da banca em `docs/01` a `docs/06`, com o relatório de impacto e o ROI em três cenários.
- Correções da validação externa de 13/12/2026: quem deixa de ser administrador para de ver a outra pessoa na sessão do atalho; entrar no produto de exemplo não grava nada nem tira a marca de "primeiro acesso pendente"; o Início de quem mudou de setor conta as perguntas do mês inteiro; o bônus fica no setor que o concedeu; com a cotação, o Simulador mostra o real em todo texto e o custo por turno em real tem quatro casas.
- As frases com o nome do setor seguem o artigo da prévia ("reserva de Operações", "do Jurídico"), e a confirmação de desativar quem não tem limite diz que a reserva não muda.
- O custo da máquina da rota de número como hipótese de mercado no relatório de impacto e no case: com uma T4 reservada no Brasil, o ROI do cenário base cai de 50,5% para 12,7%, se uma T4 bastar, o que não foi medido. A medição de capacidade do notebook fica em `medicoes/`, e a pesquisa diz que o Ollama atende um pedido por vez.
- Quatro casos de avaliação novos (E30 a E33), das falhas de rota de 29/11/2026.
- Dois casos de avaliação novos (E34 e E35), das perguntas q01 e q02 da medição de 29/11/2026, cuja resposta na máquina não serviu.
- A sessão de observação de 14/12/2026: um agente no papel de colaborador escreveu 40 perguntas sem conhecer a regra, outro deu a rota esperada pelo PRD, e o switch deu a rota num banco temporário. Duas falharam por limite do desenho e viraram os casos E36 e E37, marcados como falha conhecida: 31 de 37 na rota esperada, e 15 dos 37 casos vieram de falha observada.
- A segunda sessão de observação, de 15/12/2026: 80 perguntas de um agente no papel de colaborador, de Compras, Marketing, TI, Atendimento ao cliente e Controladoria, setores que a primeira não ouviu. Treze foram para a rota simples quando o rótulo pedia a forte, todas por limite do desenho e com as causas do E36 e do E37; entraram as duas primeiras de cada causa, E38 a E41, marcadas como falha conhecida: 31 de 41 na rota esperada, e 19 dos 41 casos vieram de falha observada.
- O ícone da página, o avatar com imagem transparente sobre a cor da pessoa, a lista de "Custo por pessoa" com dez linhas e rolagem, e a tela do cadastro chamada "Usuários" em todo lugar.
- No produto de exemplo, cada conversa tem um tema só, da primeira à última pergunta, e a resposta do modelo forte fica perto de 800 tokens. "Registros" pede uma página de 20 linhas por vez ao `switch`, e um mês inteiro abre sem baixar a lista do mês.
- A tela de entrada nova, no layout centralizado: fundo pontilhado, o símbolo no topo do cartão, o seletor "Entrar" e "Primeiro acesso", "Lembrar-me" e "Esqueci a senha". "Primeiro acesso", "Lembrar-me" e a confirmação "Verifique seu e-mail" são vitrine: nada é criado, a sessão não muda e nenhum e-mail sai.
- Em "Indicadores" do produto de exemplo, que não tem o cartão das rotas, o cartão "Proteção" ocupa a linha inteira.
- O README mostra a tela de Indicadores e o desenho da arquitetura logo abaixo da primeira frase, e o desenho da decisão de rota e a tela do chat em "Como funciona", com imagens do produto de exemplo. A pasta `docs/` ganhou um índice que separa a entrega da banca, o apoio e o processo.

## 10/12/2026

- Mudar de setor e de perfil em "Editar pessoa", com a prévia do que acontece antes de salvar. O limite e o bônus do mês voltam para a reserva do setor de origem, a pessoa chega sem limite e os turnos do mês ficam no custo de onde foram feitos. Um gestor ativo por setor, o último administrador fica, e um aviso em Usuários mostra o setor sem gestor.
- Cada conversa guarda o setor e o perfil de quem a escreveu. O gestor lê as que nasceram no setor dele escritas por colaborador; depois de uma mudança, a pessoa lê as antigas sem perguntar nelas, e "Equipe" mostra a situação de quem saiu.
- Imagem própria no avatar: PNG, JPEG ou WebP de até 1 MB, enviada em "Meu perfil", em `data/avatares/`, vista só por quem tem sessão. O administrador pode remover.
- A faixa "Você entrou como…" deixa de empurrar o chat para fora da janela durante a troca de pessoa.
- Na entrada, "Entrar com SSO", "Entrar com Google" e o passo de recuperação de senha, só como vitrine: aparecem e não conectam a nada. Na tela de modelos, "Trocar modelo" e "Modelo por pessoa" como "Em breve".
- Cargo da pessoa, a marca "primeiro acesso pendente" em Usuários e a edição de nome e cargo pelo administrador.
- Um avatar desenhado para cada pessoa, em toda lista, com a cor escolhida em "Meu perfil".
- O atalho "Trocar de pessoa" passa a ser só de quem entrou como administrador, com uma faixa que diz quem entrou e o botão de voltar. Cada troca fica no registro, e só o administrador a vê.
- Uso no tempo em "Uso": tokens e custo por rota, por dia, semana, mês ou ano, no alcance de quem olha.
- Custo por pessoa (média de quem usou e a mais cara) e pessoas ativas no tempo em "Indicadores", com a meta como linha tracejada no período "Mês".
- Eventos por dia acima da tabela do registro, do mesmo pedido e com os mesmos filtros da tabela.
- Aba "Ranking" em "Uso": quem fez mais turnos no mês, por rota e por motivo.
- Produto de exemplo em `http://localhost:8001`: 40 pessoas fictícias e 24 meses de uso de uma empresa média, com conversas de cada setor, anexos e busca, só leitura, com a faixa "Dados de exemplo" em toda tela. O produto da demonstração continua só com o que foi medido.
- Relatório de impacto em uma página, com ROI e payback em três cenários de adoção e um teste que refaz a conta (`docs/05-relatorio-de-impacto.md`).
- README nas nove seções, com o "Como rodar" da entrada com senha, cinco indicadores (o custo por turno numa frase abaixo da tabela) e o lugar do código, em `switch/` e `web/`. O contrato de sucesso cita a faixa de preço de um servidor para a rota de número.
- Entregas separadas em `docs/01` a `docs/06`, glossário e registro de decisão, este CHANGELOG e a amostra sintética em `data/amostra-sintetica.csv`. O pacote documental único saiu.
- Cotação desta versão: R$ 5,6696 por dólar, fechamento de 09/12/2026.
- Casos de avaliação com categoria, gravidade, origem e critério, e sete casos novos (E23 a E29) vindos de falha observada. Placar: 25 de 29 na rota esperada.
- O app de pé no Compose mostra o real, com a cotação lida do `.env`.
- Cada faixa do limite (baixa, média e alta) tem a mesma cor em toda tela, e os tokens aparecem separados em entrada, saída e total.
- O valor em real vem primeiro e o dólar fica ao lado, em "Uso", "Indicadores", "Modelos", no simulador e no registro.
- Menu em grupos, com abas dentro de cada grupo. Ele recolhe, muda de largura e lembra as duas escolhas.
- Um (i) em cada tela, com o texto escrito pelo switch.
- A equipe do gestor numa lista com busca, e as conversas da pessoa escolhida ao lado.
- Registro com busca por pessoa, filtro de modelo, escolha do mês e o detalhe de cada linha. "Uso" também ganhou a escolha do mês.
- Histórico do chat com o dia, a hora e o total de tokens de cada conversa, a prévia da primeira pergunta e a linha "Esta conversa" abaixo do campo. Em "Uso", os turnos por rota têm o ícone e a cor do chat.

## 09/12/2026

- Uso de preparação: banco novo, preenchido só pela tela, com os modelos de verdade. 17 turnos nas três rotas e os seis estados da demonstração.
- Teste que confere que modelos e setores somam o custo da empresa em "Uso".
- Testes manuais do autor como colaborador, gestor e administrador, e o plano da versão da banca.

## 08/12/2026

- Pesquisa nas próprias conversas.
- Página "Como funciona", com o caminho de uma pergunta e as três rotas, escrita pelo switch.
- Tela de modelos, só de leitura.
- Telas de vitrine "Skills corporativas" e "MCP corporativo", marcadas "Em breve".
- Cadastro de pessoas: revisão e passe de correção. A suíte deixa de abrir o banco da demonstração.
- "Uso" com a frase de 100% para quem passou do limite e os turnos por rota de cada pessoa.

## 07/12/2026

- Bônus: o gestor zera o limite de uma pessoa.
- Simulador de retorno.
- Tela inicial do colaborador e do gestor.
- Cadastro de pessoas: o administrador cria e desativa pessoas.
- Conferência do projeto inteiro contra o PRD.

## 04/12/2026

- Leitura das conversas do setor pelo gestor, com aviso fixo no chat do colaborador.
- Registro em tela própria para os três perfis.
- Bônus do gestor a partir da reserva e teto do mês subido pelo administrador.
- Modelo da rota de número carregado na subida; resposta formatada no chat.
- Movimento reduzido respeitado e erro por bloco nas telas.

## 03/12/2026

- Núcleo do chat novo: entrada com senha, conversas separadas nas três rotas, limite na rota forte, tela "Limites" e painel de indicadores com os 22 casos de avaliação.
- Colaborador e gestor passam a ver o próprio custo, em dólar e em real.
- Economia estimada na página de uso.
- Identidade visual própria, em preto, amarelo e branco, registrada no `DESIGN.md`.

## 02/12/2026

- PRD atualizado: chat individual e privado, interface feita neste projeto, a tag então marcada para 12/12 (data retirada em 10/12).
- O chat de terceiros da primeira versão sai, e a interface recomeça em React com Ant Design.
- Repositório independente no GitHub, com README, `.env.example` e testes a cada envio.

## 30/11/2026

- Medição de 30/11: R$ 2,79 (US$ 0,492972) com tudo no modelo forte e R$ 1,07 (US$ 0,188126) pelo switch.
- A rota simples fica no modelo barato de fora, depois do julgamento de qualidade.

## 29/11/2026

- Switch com três rotas, página de uso do administrador e medição das duas passagens com o ponto de empate.
- Teto por setor, aviso aos 80%, bloqueio da rota forte aos 100%, economia estimada, registro por perfil e bônus do mês.
- Rota simples movida para o modelo barato de fora; ela não gasta o limite.

## 25/11/2026

- Recorte do projeto fechado no PRD: a troca de licenças por um chat pago por uso, com a comparação de custo como evidência.
