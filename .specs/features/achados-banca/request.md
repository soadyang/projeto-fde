# Pedido

Em 10/12/2026, depois do item 82 do STATE, o autor perguntou "quais as pendencias? terminamos tudo?" e, diante da lista, escreveu:

> vamos começar pelos achados do ponto 2

O ponto 2 é o ponto (4) do "Aberto" do item 81 do `.specs/STATE.md`: os achados da revisão da versão da banca que ficaram sem correção. As respostas do autor, uma por achado, dadas no mesmo turno:

1. Indicadores, baseline e meta só em dólar: "Real com dólar (Recommended)". O `switch` passa a escrever "R$ x (US$ y)" na baseline e na meta, como no resto do app; os testes desses cartões mudam junto, com um critério novo.
2. Cotação com duas casas na tela (R$ 5,67) e quatro nos documentos (5,6696): "Deixar como está".
3. Barra do chat, Início e Limites, "5405 / 6200 tokens (87%)" sem ponto de milhar: "Pôr o ponto (Recommended)". O `switch` passa a escrever "5.405 / 6.200 tokens (87%)"; os testes que prendem esse texto mudam junto, com um critério novo.
4. Referências à origem e "FDE": "Limpar origem, manter FDE (Recommended)". As referências à origem em `.specs/` viram termos neutros, sem mudar decisão nem número; "FDE" fica.
