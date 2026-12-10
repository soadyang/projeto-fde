# **Business case e plano de adoção · Chat corporativo com switch**

Versão de 10/12/2026, alinhada ao PRD de 02/12/2026. Autor: Yang Oliveira. Este documento junta o business case do projeto e o plano de adoção em sete campos. A empresa do projeto é fictícia, e o único uso medido é o do elenco da demonstração: o que segue define como a adoção seria planejada e medida numa empresa real. O que é proposta minha aparece como "proposta".

## **1\. Resumo do business case**

**Decisão que o case sustenta:** trocar licenças individuais de IA (US\$ 20 a 30 por usuário por mês, preço de tabela) por um chat interno com três rotas. A rota forte e a rota simples são pagas por uso. A rota de número roda no computador pessoal do autor. O case mostra até que uso por pessoa o pago por uso custa o mesmo que a licença, e que a empresa consegue ver, limitar e conferir o uso. O retorno projetado, com ROI de 50,5% em 12 meses no cenário base de 60% de adoção e cada premissa escrita como hipótese, está em `docs/05-relatorio-de-impacto.md`. Não há preço de máquina da empresa nessa conta.

| Item | Situação |
| :---- | :---- |
| Custo hoje | Licença individual: US\$ 20 a 30 por usuário por mês, para 200 colaboradores. Preço de tabela, não retorno medido |
| Custo depois | Pago por uso na rota forte e na rota simples (modelo barato de fora). A rota de número roda no computador pessoal do autor. A página de uso mostra "custo da máquina não incluído" |
| Ganho que o projeto mostra | Ponto de empate medido em 30/11, licença de tabela de US\$ 20 a 30. Rota forte: 1.054.137 a 1.581.205 tokens por pessoa no mês. Escolha do autor: 1.759.140 a 2.638.710. Rota simples: 13.616.747 a 20.425.121 |
| Custo do conjunto de teste | Passagem 1, tudo no modelo forte: US\$ 0,492972. Passagem 2, pelo switch: US\$ 0,188126. Medição de 30/11 |
| O que não entra | Economia projetada para os 200 colaboradores, evolução do uso no tempo, ranking e comparação entre setores |

Medição de 30/11. Turno médio de 827 tokens. 200 colaboradores, licença de US\$ 20 a US\$ 30 por usuário no mês, preço de tabela. Custo da máquina não incluído, e a conta não divide máquina por 200.

100% na rota forte: 1.054.137 a 1.581.205 tokens por pessoa no mês, cerca de 1.274 a 1.911 turnos.
100% na rota simples: 13.616.747 a 20.425.121 tokens por pessoa no mês, cerca de 16.458 a 24.687 turnos.
Escolha do autor: 1.759.140 a 2.638.710 tokens por pessoa no mês, cerca de 2.126 a 3.189 turnos.

## **2\. Plano de adoção, em sete campos**

### **2.1 Usuários e fluxo**

| Quem usa | Em que momento | O que muda na tarefa |
| :---- | :---- | :---- |
| Colaborador (maioria dos 200\) | Ao perguntar ou ao enviar um anexo de PDF de texto no próprio chat | Troca a ferramenta individual pelo chat interno, com conversas que só ele continua; passa a ver o próprio consumo e o limite, com aviso aos 80% |
| Gestor de setor | No início do mês e quando alguém chega perto do limite | Distribui o limite de cada pessoa até o teto e dá bônus da reserva. Lê as conversas do próprio setor numa área separada, sem perguntar nelas |
| Administrador (time de tecnologia) | No início do mês e na revisão de custo | Define o teto de cada setor, cria e desativa pessoas e confere o uso e o custo da empresa toda. Não lê conversa nenhuma |

Fluxo do colaborador: pergunta, o switch escolhe a rota (número, simples ou forte), a resposta vem com a rota e os tokens. A rota de número responde na máquina e não gasta o limite. A rota simples responde no modelo barato de fora e não gasta o limite. A rota forte gasta o limite.

### **2.2 Nível de autonomia por decisão**

Escala: N1 sugere; N2 prepara e a pessoa decide; N3 executa dentro de regras fixas ou com aprovação; N4 executa sozinho.

| Decisão | Nível proposto | Critério escrito para subir ou descer |
| :---- | :---- | :---- |
| Escolha da rota de cada pergunta | N3, dentro de regras fixas | Sobe para N4 só se o painel de evals mostrar a rota esperada em todos os casos de CPF e CNPJ formatado e o julgamento de qualidade da rota simples for "serve". Desce para N2 se a frase de segurança deixar de ser verdadeira |
| Bloqueio da rota forte aos 100% do limite | N3, regra fixa | Sem exceção automática; só o gestor libera, com bônus da reserva |
| Limite de cada pessoa e bônus | N2: o sistema mostra, o gestor decide | Não sobe: é decisão de gestão |
| Teto do setor | N2: o administrador decide | Não sobe; o teto não baixa abaixo do que já foi distribuído |

A decisão de mandar o texto a um modelo de fora não pode ser desfeita; por isso a rota forte fica sempre sob limite e registro.

### **2.3 Mapa de stakeholders**

Proposta de leitura, a validar. O projeto é fictício; os papéis vêm do PRD.

| Quem | Influência | Impacto | O que perde | O que ganha | Ação |
| :---- | :---- | :---- | :---- | :---- | :---- |
| Administrador (tecnologia) | Alta | Alto | Tempo para operar tetos e custo | Visão do custo da empresa toda | Mostrar a página de uso e o ponto de empate |
| Gestor de setor | Média | Alto | Liberdade de uso sem limite | Controle do consumo do próprio setor | Treinar a distribuição de limite e bônus |
| Colaborador | Baixa | Alto | A ferramenta individual de que já gosta | Vê os próprios tokens, o próprio limite e o próprio custo | Explicar as três rotas e o limite antes da troca |
| Quem paga a conta (o patrocinador, numa empresa real) | Alta | Médio | Previsibilidade da licença fixa | Custo atrelado ao uso | Entregar o relatório de impacto, com a faixa de empate |

### **2.4 Champion e enablement**

O projeto não tem usuários reais; o desenho abaixo vale para uma empresa real e é proposta minha.

> * **Quem:** o gestor do setor de cada onda, escolhido pelo uso do setor. Proposta  
> * **Tempo protegido:** duas horas por semana no primeiro mês da onda, combinadas com a chefia do champion. Proposta  
> * **Canal de dúvidas:** o canal de chamados do time de tecnologia da empresa. Proposta  
> * **Cola:** uma página com as três rotas, o que significa o aviso de 80%, o que fazer ao chegar a 100% e a frase de segurança

### **2.5 Métricas de adoção**

O PRD deixa evolução no tempo fora do escopo e a empresa é fictícia, então as métricas de adoção ficam definidas, e só as do elenco têm valor medido (uso de preparação de 09/12/2026). Três delas aparecem também no painel de indicadores do produto, com baseline, meta e valor medido. As metas foram fixadas em 02/12/2026, depois da medição de 30/11.

| Métrica | Como medir | Linha de base | Fonte |
| :---- | :---- | :---- | :---- |
| Uso no fluxo | Pessoas com pelo menos um turno no mês, e turnos por pessoa | Zero antes do chat novo. Meta: seis das sete pessoas do elenco que têm chat. Medido em 09/12/2026: 6 de 7 | Registro de turnos |
| Rejeição | Pedidos de bônus ou de aumento de limite por pessoa | Sem medida: mede-se no piloto | Gestor |
| Tempo de revisão | Tempo do gestor para distribuir limites no início do mês | Sem medida: mede-se no piloto | Gestor |
| Volta ao processo antigo | Pedidos de licença individual depois da troca | Sem medida: mede-se no piloto | Administrador |
| Resultado contra baseline | Custo por pessoa contra a licença de US\$ 20 a 30, pelo ponto de empate | Licença de tabela. Meta: até US\$ 10 por pessoa no mês, metade da licença mais barata | Passagens 1 e 2 e o custo real do elenco no mês. A página mostra "custo da máquina não incluído" |
| Proteção | Turnos com CPF ou CNPJ formatado respondidos por modelo de fora | Nenhum aceito | Contagem do registro e painel de evals |

### **2.6 Rollout em ondas**

Proposta; o elenco do projeto tem 8 pessoas em 3 setores, sendo que o terceiro fica sem uso.

| Onda | Quem entra | Critério para avançar | Critério para recuar |
| :---- | :---- | :---- | :---- |
| 1 | Um setor, com o champion e o administrador | Painel de evals sem falha nos casos de número; julgamento de qualidade da rota simples "serve" | Qualquer caso com CPF ou CNPJ formatado fora da rota de número; custo da onda acima do ponto de empate |
| 2 | Os demais setores com uso | Faixa de empate medida e uso por pessoa abaixo dela por um mês | Uso por pessoa acima da faixa |
| 3 | O restante dos 200 colaboradores | As duas ondas anteriores cumpridas | Os mesmos critérios das ondas anteriores |

### **2.7 Rito de feedback**

> * **Frequência:** revisão mensal do uso e do custo, na virada do mês  
> * **Canal:** a reunião mensal do rito, conduzida pelo Administrador com os gestores  
> * **Dono interno depois do handover:** o Administrador da empresa, como papel. O runbook, com o rito e três alertas, está na seção Handover do README

## **3\. Riscos e premissas**

| Risco ou premissa | Efeito | Tratamento |
| :---- | :---- | :---- |
| Não há máquina da empresa para precificar | A página segue com "custo da máquina não incluído" e o ponto de empate não fabrica esse custo | Fechado em 29/11. A demo roda no computador pessoal do autor |
| Resposta da rota simples dada na máquina não serve | A rota simples fica no modelo barato de fora e não gasta o limite | Julgamento de Yang Oliveira em 29/11, mantido em 30/11. Só a rota forte gasta o limite |
| CPF sem pontuação ou outro dado sensível | Vai à rota forte; o texto sai da empresa | Declarado na frase de segurança; está nas falhas esperadas |
| Premissa: a licença de US\$ 20 a 30 é preço de tabela | Não é retorno medido | Dito em todos os documentos |

## **4\. Pendências para fechar**

> * As duas passagens e o ponto de empate estão na medição de 30/11, e o uso do elenco no uso de preparação de 09/12. As métricas de adoção que faltam só se medem num piloto real  
> * Escolher o champion de cada onda numa empresa real