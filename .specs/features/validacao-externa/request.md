# Request

Recebido em 2026-12-13, colado pelo autor na abertura da sessão. Texto literal:

```
/tlc-spec-lean Corrigir os achados da validação externa de 13/12/2026 antes da tag v1.0. A banca é em 15/12/2026.

Pedido do autor: "precisamos corrigir em nova sessão" os achados do relatório da validação externa.

Antes de tudo:
- Leia o .specs/STATE.md: os itens 101 a 104 e a AD-061 (a tag sem data).
- Leia o relatório, que fica fora do git, em C:\Users\Yang Oliveira\WorkSpace\_validacao-externa\relatorio.md. As capturas estão na pasta capturas\ ao lado.
- O relatório foi escrito por outra LLM. Confira cada achado no código ou rodando antes de aceitá-lo. Achado que não se confirma sai do plano, com o motivo.

Achados, por prioridade:
1. Alta: um administrador rebaixado durante uma troca de pessoa continua com a sessão e lê as conversas de quem estava vendo. Ver Store.session_user e Store.update_person em switch/store.py.
2. Média: o gestor que muda de setor vê "Nenhuma pergunta neste mês" no Início, enquanto conta.mes, na mesma resposta, tem os turnos. Ver scope_snapshot em switch/usage.py e _turnos em switch/inicio.py. O passe de correção da R3c resolveu só o caso do colaborador.
3. Média: no produto de exemplo, entrar com senha grava first_login_at e apaga o "primeiro acesso pendente". Ver create_app em switch/api.py, que neutraliza add_event e record_swap, mas não record_first_login.
4. Média: o bônus de outro mês acompanha a pessoa para o setor novo. A mudança de setor apaga só o bônus do mês corrente.
5. Média: docs/01, docs/02, docs/06 (o .md e o PDF), docs/glossario-e-decisoes.md e CHANGELOG.md dizem "tag de 12/12/2026", o que contradiz a AD-061. Além disso, docs/02 não traz a fila de corte de 10/12.
6. Média: com a cotação informada, três textos do Simulador continuam só em dólar, contra a AD-058. Ver switch/simulador.py (frase, cenario) e web/src/pages/Simulador.tsx:243.
Baixos, que entram só se o autor concordar: favicon com 404; avatar com fundo transparente fica sem fundo; "Custo por pessoa" com 39 linhas no exemplo; casas decimais do custo por turno em real; omissões nos documentos; "Usuários" numa tela e "Pessoas" na outra; o e-mail pessoal do autor em cinco arquivos de .specs/.

Decisões a perguntar ao autor antes do plano, cada uma com a sua recomendação:
- o que fazer com o bônus de meses passados e futuros quando a pessoa muda de setor;
- a data da tag que os documentos vão dizer;
- se o e-mail pessoal sai de .specs/;
- quais achados baixos entram.

Regras (CLAUDE.md):
- Não abra o data/switch.db, nem só para ler, e não leia o .env.
- Não reinicie nem reconstrua os containers das portas 8000 e 8001 sem um sim do autor para esse ato.
- Cada conserto começa com um teste que reproduz o bug e termina com ele passando. Nenhum teste existente muda para a suíte passar; se for preciso, pare e pergunte.
- Use as telas no browser numa porta de teste, sobre um banco temporário: claro e escuro, 1440 e 390 px.
- Dado sintético sempre. Nada versionado cita empresa ou a origem do material.
- Um commit por fatia, com push no main (AD-040).
- No fim, um revisor novo e um passe de correção, e o item novo no STATE.
- A tag v1.0 pede um sim próprio do autor.
```

## Sources

- O relatório da validação externa: `C:\Users\Yang Oliveira\WorkSpace\_validacao-externa\relatorio.md`, fora do git, escrito por outra LLM sobre o commit `e40c976`.
- As 30 capturas do relatório: `C:\Users\Yang Oliveira\WorkSpace\_validacao-externa\capturas\`, fora do git. Não são fonte de desenho: mostram o defeito, não a tela esperada.
