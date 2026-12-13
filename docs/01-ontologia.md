# 01 · Mapa de ontologia do domínio

Chat corporativo com switch. Autor: Yang Oliveira. Versão de 13/12/2026.

O negócio do chat é uma pergunta que passa por uma rota e deixa um custo, dentro de um limite que alguém definiu. O mapa descreve como isso funciona para a empresa (uso, limite, custo), não como o código guarda.

## Objetos e identidade

| Objeto | Identidade | O que carrega | Dono |
| --- | --- | --- | --- |
| Pessoa | id da pessoa (8 no elenco) | Perfil, setor, cargo, avatar e se está ativa; o administrador não tem setor. Leva a marca "primeiro acesso pendente" até entrar com e-mail e senha. O administrador edita nome e cargo e muda o setor e o perfil; a própria pessoa escolhe a cor do avatar e pode pôr uma imagem no lugar do desenho | Administrador |
| Setor | id do setor (3; o RH fica sem uso) | Teto do mês e reserva. Tem um gestor ativo por vez | Gestor do setor |
| Conversa | id da conversa | Os turnos de uma pessoa, com o setor e o perfil que ela tinha quando a conversa nasceu. Só ela continua, e só enquanto estiver nesse setor e nesse perfil. O gestor do setor em que a conversa nasceu lê as que foram escritas por colaborador | Pessoa |
| Turno | id do turno | Pergunta, resposta, rota, modelo e tokens; o texto fica só na conversa | Pessoa |
| Rota | número, simples ou forte | Regra de escolha e se gasta limite | Switch |
| Modelo | local, barato ou forte | Preço por token; o local não tem custo por uso | Administrador |
| Limite | pessoa + mês | Tokens por mês; só a rota forte gasta | Gestor |
| Teto | setor + mês | Tokens por mês do setor | Administrador |
| Reserva | setor + mês | O que o gestor não distribuiu do teto | Gestor |
| Bônus | pessoa + mês | Tokens extras, válidos só no mês; saem da reserva | Gestor |
| Registro | um por evento | Quando, quem, setor, rota, motivo, modelo, tokens e custo; sem texto. A troca de pessoa pelo atalho também entra, com quem entrou e quem passou a ser visto, e só o administrador a vê | Administrador |
| Conjunto | passagem 1 e passagem 2 | Perguntas fictícias; fora do uso e dos limites | Autor |

## Relações

| De | Para | Cardinalidade | Observação |
| --- | --- | --- | --- |
| Pessoa | Setor | N:1 | Cada pessoa tem um setor; o administrador não tem |
| Pessoa | Conversa | 1:N | Cada pessoa tem as próprias conversas, e uma não afeta a outra |
| Conversa | Turno | 1:N | Os turnos anteriores da mesma conversa valem para a rota |
| Pessoa | Turno | 1:N | Quem perguntou |
| Setor | Turno | 1:N | O turno conta no uso do setor de quem perguntou |
| Turno | Rota | N:1 | Uma rota por turno |
| Turno | Modelo | N:1 | O modelo que respondeu |
| Turno | Registro | 1:1 | O registro também existe sem turno: entrada recusada, bloqueio por limite, anexo recusado e troca de pessoa |
| Pessoa | Limite | 1:1 por mês | Pode estar indefinido |
| Setor | Teto | 1:1 por mês | Pode estar indefinido |
| Pessoa | Bônus | 1:N por mês | Soma-se ao limite só no mês |

## Regras

| Regra | Condição e ação | Dono |
| --- | --- | --- |
| Switch | CPF ou CNPJ formatado na mensagem, no texto do anexo ou num turno anterior da mesma conversa: rota de número. Pedido curto e direto sem esse número: rota simples. Qualquer outra: rota forte. | Autor |
| Onde cada rota responde | Número na máquina. Simples no modelo barato de fora. Nenhuma das duas gasta o limite. Forte em modelo de fora, e gasta o limite. | Autor |
| Limite | Aos 80% um aviso; aos 100% a rota forte para, e a simples e a de número continuam; sem limite definido, a rota forte não responde. | Gestor |
| Teto | Limites e bônus somados nunca passam do teto; o teto não baixa abaixo do que já foi distribuído; sem teto, a rota forte não responde ao setor. | Administrador |
| Virada do mês | Contadores zeram e bônus acabam; limites e tetos continuam. | Sistema |
| Frase de segurança | Com CPF ou CNPJ formatado na pergunta, no anexo ou na conversa, a resposta é dada na máquina e o texto não sai. Fora desse caso não há garantia. | Autor |

A regra da rota simples ("pedido curto e direto") é padrão do autor: até 200 caracteres, sem anexo e sem palavra de trabalho pesado.

## Estados, eventos e ações

O limite de uma pessoa passa por quatro estados: sem limite definido, abaixo de 80%, entre 80% e 100% (com aviso) e bloqueada na rota forte. O registro guarda turno respondido, entrada recusada, bloqueio por limite, anexo recusado e troca de pessoa, nenhum deles com o texto da conversa.

Quando o administrador muda uma pessoa de setor, o limite e o bônus do mês dela voltam para a reserva do setor de origem, e ela chega ao setor novo sem limite definido. Os turnos do mês ficam no uso e no custo do setor em que foram feitos. A mudança de perfil segue a mesma conta: quem passa a administrador fica sem setor e sem limite. Cada setor tem um gestor ativo por vez, e o último administrador ativo não muda de perfil. Depois de mudar de setor ou de perfil, a pessoa lê as conversas antigas sem perguntar nelas, e o gestor do setor de origem continua lendo as que ela escreveu lá como colaboradora.

| Perfil | Faz | Vê |
| --- | --- | --- |
| Colaborador | Pergunta no próprio chat e pesquisa nas próprias conversas | As suas conversas, o próprio consumo, limite e turnos, e o próprio custo em dólar e em real |
| Gestor de setor | Pergunta no próprio chat; distribui o limite de cada pessoa e o próprio até o teto; dá bônus da reserva; lê, sem perguntar nelas, as conversas que nasceram no setor dele escritas por colaborador | Só o próprio setor: tokens, custo, percentual do limite, turnos por rota, custo por modelo, economia estimada, registro e as conversas da equipe |
| Administrador | Define o teto de cada setor e sobe o teto do mês; cria e desativa pessoas e muda o setor e o perfil delas; não pergunta | A empresa toda, com o total sem teto, o registro de todos os turnos e o painel de indicadores. Não lê conversa nenhuma |

## Decisões

| Decisão | Quem decide | Onde fica | Dá para desfazer |
| --- | --- | --- | --- |
| Rota de cada pergunta | Switch, pela regra | Registro, com o motivo numa frase | Não: o texto enviado a modelo de fora não volta |
| Teto do setor | Administrador | Tela "Limites" | Sim, subindo; baixar só até o distribuído |
| Limite de cada pessoa | Gestor | Tela "Limites" | Sim |
| Bônus | Gestor | Reserva e limite do mês | Vale só no mês |
| Setor e perfil de uma pessoa | Administrador | Tela "Usuários" | Sim, mudando de novo; a pessoa volta sem limite e as conversas do meio ficam só para leitura |
| A rota simples responde no modelo barato | Yang Oliveira, em 29/11/2026, mantida em 30/11/2026 | Medição de 30/11 | Não. Não gasta o limite |
| Corte da fila | Yang Oliveira, em 08/12/2026 e no dia da tag `v1.0` | [Glossário e registro de decisão](glossario-e-decisoes.md) | Não depois da tag |
