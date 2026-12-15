# Glossário e registro de decisão

Chat corporativo com switch. Autor: Yang Oliveira. Versão de 15/12/2026, no recorte fechado em 25/11/2026 e atualizado em 02/12/2026. Onde houver conflito, vale o [PRD](../.prd/chat-corporativo-com-switch.md). O registro completo, com o motivo de cada decisão, está em [.specs/STATE.md](../.specs/STATE.md).

## Glossário

| Termo | Significado neste projeto |
| --- | --- |
| Switch | Componente que escolhe uma de três rotas para cada pergunta |
| Rota de número | Pergunta, anexo ou conversa com CPF ou CNPJ formatado. Respondida na máquina; o texto não sai; não gasta limite |
| Rota simples | Pedido curto e direto, sem esse número. Respondida pelo modelo barato de fora; não gasta limite. "Curto e direto" é padrão do autor |
| Rota forte | Qualquer outra pergunta, inclusive contrato sem número. Respondida por modelo de fora, pago por uso; gasta limite |
| Modelo local, barato e forte | Os três modelos do projeto: o local responde a rota de número, o barato a simples e o forte a forte |
| Modelo barato | Modelo de fora, pago por uso, da rota simples desde o julgamento de 29/11. Não gasta o limite |
| Turno | Uma pergunta e a sua resposta, com rota, modelo, tokens e custo |
| Token | Unidade de consumo medida e cobrada |
| Limite | Tokens por mês de cada pessoa. Só a rota forte gasta |
| Teto | Tokens por mês de um setor, definidos pelo administrador. Não há teto para a empresa toda |
| Reserva do setor | O que o gestor não distribuiu do teto |
| Bônus | Extra que vale só no mês: da pessoa (gestor, tirado da reserva) ou do setor (administrador sobe o teto) |
| Entrada | A pessoa entra com e-mail e senha. A demonstração começa pela entrada do administrador, e só ele tem o atalho que troca de pessoa entre as do elenco. "Primeiro acesso", "Lembrar-me", SSO, Google e a recuperação de senha aparecem só como vitrine |
| Primeiro acesso pendente | Marca, em Usuários, de quem ainda não entrou com e-mail e senha nem tem evento no registro. Ser escolhida pelo atalho não conta |
| Perfil | Administrador, gestor de setor ou colaborador; três e fixos |
| Conversa | Onde fica o texto. Só a pessoa vê e continua as próprias conversas, e só no setor e no perfil em que a conversa nasceu; depois de uma mudança, ela lê as antigas sem perguntar nelas. O gestor do setor em que a conversa nasceu lê as escritas por colaborador, e o administrador não lê nenhuma |
| Registro | Um por evento: quando, quem, setor, rota, motivo, modelo, tokens e custo. Sem texto. Guarda também entrada recusada, bloqueio por limite e anexo recusado. A troca de pessoa pelo atalho fica no registro, e só o administrador a vê |
| Conjunto | Perguntas fictícias para medir custo e qualidade. Fora da página de uso e dos limites |
| Passagem | Uma execução inteira do conjunto: a 1 toda no modelo forte, a 2 pelo switch |
| Ponto de empate | Tokens por pessoa por mês em que o pago por uso custa o mesmo que a licença. Sem preço de máquina, a conta não divide nada por 200 |
| Cotação | Valor do dólar em reais informado por quem instala, não buscado num serviço de fora. Nesta versão, R$ 5,6696 (fechamento de 09/12/2026, Investing.com). O real aparece em destaque, com a palavra "estimado", e o dólar ao lado |
| ROI | (realizado − implantação − operar) ÷ (implantação + operar), em 12 meses. O realizado tira do ganho anunciado o baseline e aplica a captura |
| Economia estimada | Na rota de número, o que os tokens da máquina custariam no forte. Na rota simples, a diferença entre o preço do forte e o do barato. Sempre com a palavra "estimado" |
| Frase de segurança | A única garantia: CPF ou CNPJ formatado fica na máquina. Não cita lei |
| Núcleo e fila | O núcleo não sai; a fila sai na ordem do corte |
| Tag | Versão que a banca avalia, a `v1.0`. Não tem data marcada: o autor a cria quando avisar, antes de 15/12/2026 |
| Produto de exemplo | O segundo endereço (`http://localhost:8001`): o mesmo switch sobre um banco com 40 pessoas fictícias e 24 meses de uso, gerado por programa. Só leitura. Todo número dele é fictício e nenhum entra no relatório de impacto, no contrato nem no case |
| Produto medido | O endereço da demonstração (`http://localhost:8000`), com o banco preenchido só pela tela e pela medição. Mostra só o que foi medido |
| Série no tempo | O uso, o custo por pessoa e as pessoas ativas por dia, semana, mês ou ano, sempre no alcance de quem olha |
| Ranking | Quem fez mais turnos no mês, quantos em cada rota e por qual motivo gravado no registro. Empate pelo nome |

## Registro de decisão

| Data | Decisão | Quem | Estado |
| --- | --- | --- | --- |
| 25/11/2026 | Construir o recorte menor | Yang Oliveira | Fechada |
| 25/11/2026 | A troca descrita no problema passa a ser o projeto; a comparação de custo é a evidência | Yang Oliveira | Fechada |
| 25/11/2026 | Três perfis fixos; elenco de 8 pessoas em 3 setores | Yang Oliveira | Fechada |
| 25/11/2026 | Três modelos: local, forte e barato de reserva | Yang Oliveira | Fechada |
| 25/11/2026 | A única garantia é a frase de segurança; nada de detectar outros dados sensíveis | Yang Oliveira | Fechada |
| 25/11/2026 | Núcleo e fila; núcleo pronto em 04/12; fila cortada em 09/12; nada novo depois | Yang Oliveira | Datas substituídas em 02/12 |
| 29/11/2026 | A resposta da rota simples dada na máquina não serve. A rota fica no modelo barato de fora e não gasta o limite. Mantida em 30/11 | Yang Oliveira | Fechada |
| 29/11/2026 | Não há máquina da empresa a precificar. A página mostra "custo da máquina não incluído" e o ponto de empate não divide um preço por 200 | Yang Oliveira | Fechada |
| 29/11/2026 | Anexo que não é PDF de texto é recusado no envio. A pessoa vê "Só aceito PDF de texto. Este arquivo não pôde ser lido." O registro guarda "anexo recusado", sem conteúdo | Yang Oliveira | Fechada |
| 02/12/2026 | A interface é refeita por inteiro neste projeto. O chat é individual e privado; o gestor lê as conversas do próprio setor e o administrador não lê nenhuma | Yang Oliveira | Fechada |
| 02/12/2026 | Revisão em 08/12, corte da fila e tag em 12/12, teste e ensaio em 13 e 14/12, banca em 15/12 | Yang Oliveira | Substituída em 10/12 |
| 02/12/2026 | Entram a entrada com senha, o cadastro de pessoas, o painel de indicadores, o simulador de retorno, a pesquisa, a tela de modelos, a página "Como funciona" e as telas de vitrine | Yang Oliveira | Fechada |
| 02/12/2026 | As metas dos indicadores foram fixadas depois da medição de 30/11 | Yang Oliveira | Fechada |
| 02/12/2026 | O repositório é privado, com leitura para a banca até 18/12/2026 | Yang Oliveira | Substituída em 15/12 |
| 09/12/2026 | O autor assina as seis entregas; o dono do processo é o Administrador da empresa fictícia, como papel | Yang Oliveira | Fechada |
| Sem data | Regra da rota simples numa frase; padrão adotado: "pedido curto e direto" | Yang Oliveira | Padrão do autor |
| 02/12/2026 | Primeira entrada, sem conversas: a pessoa vê a lista vazia e o campo de pergunta | Yang Oliveira | Fechada |
| 03/12/2026 | Colaborador e gestor veem o próprio custo; com a cotação informada, o custo sai também em real | Yang Oliveira | Fechada |
| 09/12/2026 | O banco da demonstração é novo e preenchido só pela tela, no uso de preparação | Yang Oliveira | Fechada |
| 09/12/2026 | O projeto é um produto: implantação de US$ 6.000 uma vez e sustentação de US$ 400 por mês; os tokens, a empresa paga ao provedor | Yang Oliveira | Fechada |
| 09/12/2026 | O ROI usa o realizado, em 12 meses e três cenários de adoção, com cada premissa escrita como hipótese | Yang Oliveira | Fechada |
| 09/12/2026 | Com a cotação informada, o real vem em destaque e o dólar ao lado | Yang Oliveira | Fechada |
| 10/12/2026 | O atalho "Trocar de pessoa" é só de quem entrou como administrador. Cada troca vira um evento no registro, visto só por ele, e não conta como uso | Yang Oliveira | Fechada |
| 10/12/2026 | SSO, Google e a recuperação de senha aparecem na entrada como vitrine, sem ação | Yang Oliveira | Fechada |
| 14/12/2026 | A entrada segue a tela de entrada "Centralizado" de referência: "Primeiro acesso" e "Lembrar-me" entram como vitrine, e a recuperação mostra "Verifique seu e-mail" sem enviar nada | Yang Oliveira | Fechada |
| 09/12/2026 | A barra do limite é azul abaixo de 50%, laranja de 50% a 79% e vermelha a partir de 80% | Yang Oliveira | Fechada |
| 09/12/2026 | Os casos de avaliação ganham categoria, gravidade, origem e critério, e os novos vêm só de falha observada | Yang Oliveira | Fechada |
| 10/12/2026 | A cotação desta versão é R$ 5,6696, fechamento de 09/12/2026, Investing.com | Yang Oliveira | Fechada |
| 10/12/2026 | Entram o uso no tempo (dia, semana, mês e ano), os indicadores no tempo, os eventos por dia no registro e o ranking por rota e motivo | Yang Oliveira | Fechada |
| 10/12/2026 | Cada conversa fica no setor em que nasceu. O gestor lê as que nasceram no setor dele escritas por colaborador. O administrador muda o setor e o perfil das pessoas; há um gestor ativo por setor, e o último administrador não muda de perfil | Yang Oliveira | Fechada |
| 10/12/2026 | A pessoa pode pôr uma imagem PNG, JPEG ou WebP de até 1 MB no lugar do avatar desenhado. O arquivo fica fora do banco e só quem tem sessão o vê | Yang Oliveira | Fechada |
| 10/12/2026 | As telas cheias ficam num segundo endereço, só com dados fictícios e só leitura. O produto da demonstração continua só com o que foi medido, e nenhum número de exemplo entra no relatório, no contrato nem no case | Yang Oliveira | Fechada |
| 10/12/2026 | A tag `v1.0` não tem data marcada: o autor a cria quando avisar, antes da banca de 15/12. O corte da fila é no dia da tag | Yang Oliveira | Fechada |
| 15/12/2026 | O repositório é público | Yang Oliveira | Fechada |

## Escopo antigo, que não vale

O PRD cita como escopo antigo: rota simples no modelo local, skill e MCP na demo e segunda chamada. Skill, MCP e segunda chamada estão em Fora de escopo, e das duas primeiras fica só a vitrine "Skills e MCP", uma das cinco do grupo "Para onde o produto cresce", com dados de exemplo. Em 02/12 saíram também o histórico compartilhado do setor e o chat de terceiros da primeira versão. A rota simples saiu da máquina em 29/11: responde no modelo barato de fora e não gasta o limite. A rota de número continua na máquina.
