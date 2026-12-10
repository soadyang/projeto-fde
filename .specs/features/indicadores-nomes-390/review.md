# Review: indicadores-nomes-390 (commit 61863d0)

Revisor: subagente novo do Opus 5.5, que não escreveu a mudança.

**Veredito:** aprovado.

## Critérios
1. Em 390 px, claro e escuro, os nomes saem inteiros. Passa. Os 7 nomes do `card-custo_pessoa` aparecem sem corte (`scrollWidth <= clientWidth`). O valor fica na linha de baixo, à direita, a 10 px da borda da linha de 301 px. A tag e o fundo da linha "mais cara" aparecem nos dois temas.
2. Em 1440 px a lista fica como antes. Passa. Nos dois temas, nome e valor ficam na mesma linha nas 7 pessoas, numa linha de 507 px. O `marginLeft: "auto"` não muda nada quando os dois cabem juntos.
3. Nada piorou. Passa.
   - Sem rolagem horizontal em 320, 390, 768, 1024 e 1440 px.
   - O card não tem elemento que recebe foco.
   - Um nome longo, inserido no DOM em 390 px, sai com reticências dentro da linha.
4. A prop existe no antd instalado e a mudança segue o `CLAUDE.md`. Passa. O `wrap` está em `web/node_modules/antd/es/flex/interface.d.ts:10`, com antd 6.7.0. A mudança não traz hex solto, componente novo nem motion, e o diff não tem nomes da origem.
5. `npm run typecheck` passa.

## Achados
- `web/src/pages/Indicadores.tsx:127`, baixa, opcional. Em 768 px a lista tem dois arranjos. A primeira linha (nome + tag "mais cara") quebra, e as outras 6 ficam lado a lado. Nada é cortado, mas a coluna de valores fica irregular. Para deixar uniforme, a quebra teria de ser decidida pela largura do card, e não linha a linha. Não bloqueia.

## Rodado
- `git show 61863d0`, `npm run typecheck` e `npm run build`.
- A tela, pelo MCP `playwright`, numa cópia temporária do banco com a senha de teste, na porta 8011:
  - 390 e 1440 px nos dois temas;
  - 320, 768 e 1024 px.
- O `data/switch.db` ficou igual (tamanho e mtime). O servidor foi parado e a cópia, apagada.

## Não rodado
- `python -m pytest`, porque nenhum Python mudou.
- Auditoria completa de teclado e contraste.
- O caso sem cotação no browser. Pela leitura do código, o valor curto cabe na mesma linha.
