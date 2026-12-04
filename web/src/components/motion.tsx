import { animate, motion, useInView, useMotionValue, useReducedMotion, useTransform, type Variants } from "motion/react";
import { useEffect, useRef, useSyncExternalStore, type CSSProperties, type ReactNode } from "react";

const ease = [0.22, 1, 0.36, 1] as const;

// Entrada ao rolar: sobe 16 px em 0,45 s, 60 ms por índice, uma vez só. Só opacity e transform.
const reveal: Variants = {
  hidden: { opacity: 0, transform: "translateY(16px)" },
  show: (i: number = 0) => ({
    opacity: 1,
    transform: "translateY(0px)",
    transition: { duration: 0.45, ease, delay: i * 0.06 },
  }),
};

// Com prefers-reduced-motion só a opacidade anima: o reducedMotion do MotionConfig não alcança o transform escrito como texto.
const revealReduced: Variants = {
  hidden: { opacity: 0 },
  show: (i: number = 0) => ({ opacity: 1, transition: { duration: 0.45, ease, delay: i * 0.06 } }),
};

export function Reveal({ children, index = 0, style }: { children: ReactNode; index?: number; style?: CSSProperties }) {
  const reduce = useReducedMotion();
  return (
    <motion.div variants={reduce ? revealReduced : reveal} initial="hidden" whileInView="show" viewport={{ once: true, amount: 0.15 }} custom={index} style={{ height: "100%", ...style }}>
      {children}
    </motion.div>
  );
}

// Entrada de rota: sobe 8 px e aparece em 0,3 s; sai em 0,16 s.
const pageVariants: Variants = {
  initial: { opacity: 0, transform: "translateY(8px)" },
  enter: { opacity: 1, transform: "translateY(0px)", transition: { duration: 0.3, ease } },
  exit: { opacity: 0, transform: "translateY(-6px)", transition: { duration: 0.16 } },
};

const pageVariantsReduced: Variants = {
  initial: { opacity: 0 },
  enter: { opacity: 1, transition: { duration: 0.3, ease } },
  exit: { opacity: 0, transition: { duration: 0.16 } },
};

// O Shell fica montado a sessão inteira e o useReducedMotion só lê a preferência ao montar: aqui ela é ouvida.
const reduceQuery = "(prefers-reduced-motion: reduce)";
const watchReduce = (changed: () => void) => {
  const media = window.matchMedia(reduceQuery);
  media.addEventListener("change", changed);
  return () => media.removeEventListener("change", changed);
};

export function usePageVariants(): Variants {
  const reduce = useSyncExternalStore(watchReduce, () => window.matchMedia(reduceQuery).matches);
  return reduce ? pageVariantsReduced : pageVariants;
}

// Contagem até o valor; com movimento reduzido vai direto.
export function CountUp({ value, format, duration = 1.1 }: { value: number; format: (n: number) => string; duration?: number }) {
  const ref = useRef<HTMLSpanElement>(null);
  const inView = useInView(ref, { once: true });
  const reduce = useReducedMotion();
  const mv = useMotionValue(0);
  const text = useTransform(() => format(mv.get()));

  useEffect(() => {
    if (!inView) return;
    if (reduce) {
      mv.set(value);
      return;
    }
    const controls = animate(mv, value, { duration, ease });
    return () => controls.stop();
  }, [inView, value, reduce, duration, mv]);

  return (
    <motion.span ref={ref} className="tabular">
      {text}
    </motion.span>
  );
}
