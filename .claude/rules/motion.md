---
description: Ao animar uma tela, usar a skill motion antes de escrever a transição.
paths:
  - "**/*.{ts,tsx,js,jsx,vue,svelte,astro,css,scss,sass}"
---

When a change in this file animates anything — CSS `transition`/`@keyframes`,
Motion (`motion`, `motion/react`, `motion-v`), a gesture, drag, scroll effect,
reveal or page transition — use the `motion` skill first. It carries the
official patterns, the docs search and the performance tiers.

Never import from `framer-motion`. The package is `motion` (`motion/react` for
React, `motion-v` for Vue). If this file still imports `framer-motion`, say so
and offer to migrate it.

When the audit covers more than one file, delegate one `motion-reviewer`
subagent per area instead of reading everything inline.
