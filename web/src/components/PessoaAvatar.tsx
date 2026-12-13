import { Avatar, type AvatarProps } from "antd";
import { useEffect, useMemo, useState } from "react";
import type { AvatarPessoa } from "@/api";
import { avatarCabelos, avatarFundo, avatarPeles, avatarRoupas, avatarTraco } from "@/theme/avatar";

// O avatar desenhado a partir da semente que o `switch` devolve (porta 4 da R3a), com o fundo na cor da
// pessoa. Mesma semente, mesmo rosto, em toda tela. Sem serviço de fora. Quando a pessoa enviou uma imagem
// (R3c, porta 7), ela entra no lugar do desenho, recortada no círculo; se não carrega, volta o desenho (critério 45).
function hash(texto: string) {
  let h = 2166136261;
  for (let i = 0; i < texto.length; i++) h = Math.imul(h ^ texto.charCodeAt(i), 16777619);
  return h >>> 0;
}

function svg(semente: string, fundo: string) {
  const h = hash(semente);
  const escolhe = <T,>(lista: readonly T[], desloca: number) => lista[(h >>> desloca) % lista.length];
  const pele = escolhe(avatarPeles, 3);
  const cabelo = escolhe(avatarCabelos, 7);
  const roupa = escolhe(avatarRoupas, 11);
  const estilo = (h >>> 15) % 4; // curto, longo, coque, raspado
  const oculos = (h >>> 19) % 4 === 0;
  const cabelos = [
    `<path d="M30 44c0-14 9-22 20-22s20 8 20 22c-3-6-9-9-20-9s-17 3-20 9z" fill="${cabelo}"/>`,
    `<path d="M27 70V45c0-15 10-23 23-23s23 8 23 23v25c-4-10-4-22-5-27-5-4-11-5-18-5s-13 1-18 5c-1 5-1 17-5 27z" fill="${cabelo}"/>`,
    `<circle cx="50" cy="19" r="8" fill="${cabelo}"/><path d="M30 44c0-14 9-21 20-21s20 7 20 21c-4-6-10-8-20-8s-16 2-20 8z" fill="${cabelo}"/>`,
    `<path d="M32 40c1-11 8-16 18-16s17 5 18 16c-5-3-11-4-18-4s-13 1-18 4z" fill="${cabelo}" opacity=".55"/>`,
  ][estilo];
  const lentes = oculos
    ? `<g fill="none" stroke="${avatarTraco}" stroke-width="1.6"><circle cx="43.5" cy="49" r="5"/><circle cx="56.5" cy="49" r="5"/><path d="M48.5 49h3"/></g>`
    : "";
  return `<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect width="100" height="100" fill="${fundo}"/><path d="M18 100c2-18 15-27 32-27s30 9 32 27z" fill="${roupa}"/><rect x="43" y="60" width="14" height="16" rx="6" fill="${pele}"/><ellipse cx="50" cy="47" rx="17" ry="19" fill="${pele}"/>${cabelos}<circle cx="43.5" cy="49" r="1.9" fill="${avatarTraco}"/><circle cx="56.5" cy="49" r="1.9" fill="${avatarTraco}"/><path d="M45 57c3 2.6 7 2.6 10 0" stroke="${avatarTraco}" stroke-width="1.8" fill="none" stroke-linecap="round"/>${lentes}</svg>`;
}

/** O desenho é decorativo: o nome da pessoa está sempre ao lado, então o `alt` fica vazio por padrão. */
export function PessoaAvatar({ avatar, alt = "", style, ...rest }: { avatar: AvatarPessoa } & Omit<AvatarProps, "src" | "icon">) {
  const desenho = useMemo(() => `data:image/svg+xml;utf8,${encodeURIComponent(svg(avatar.semente, avatarFundo[avatar.cor] ?? avatarFundo.preto))}`, [avatar.semente, avatar.cor]);
  const [falhou, setFalhou] = useState<string | null>(null);
  useEffect(() => setFalhou(null), [avatar.imagem]);
  const imagem = avatar.imagem && falhou !== avatar.imagem ? avatar.imagem : null;
  return (
    <Avatar
      src={imagem ?? desenho}
      alt={alt}
      // A imagem enviada pode ter transparência: o fundo é a cor de avatar da pessoa, como no desenho (critério 25).
      style={{ flexShrink: 0, ...(imagem ? { background: avatarFundo[avatar.cor] ?? avatarFundo.preto } : null), ...style }}
      onError={() => {
        if (imagem) setFalhou(imagem);
        return false;
      }}
      {...rest}
    />
  );
}
