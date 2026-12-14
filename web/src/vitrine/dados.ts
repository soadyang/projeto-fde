import type { Item } from "./catalogo";

// Os itens e números fixos das cinco vitrines (plan.md, "Dados fixos"). Tudo é exemplo: nada daqui foi medido,
// nada é gravado e o chat não usa nada. Só os setores Financeiro, Jurídico, RH e "Todos os setores" (AD-088),
// só endereços terminados em `.example` e nenhum valor de segredo: o segredo aparece só pelo nome.

export const AVISO_VITRINE = "O chat ainda não usa nada desta tela. Nada aqui é gravado e nada sai da máquina.";
export const SEGREDO_NA_TELA = "O segredo fica com o time de tecnologia e não aparece na tela.";

/** Os nomes dos segredos que o formulário de servidor oferece. Só o nome: o valor nunca passa pela tela. */
export const NOMES_DE_SEGREDO = ["Token do sistema de RH", "Token do sistema de compras", "Token do suporte de TI", "Token do repositório de contratos"];

export const CATALOGO: Item[] = [
  {
    id: "s1",
    tipo: "skill",
    nome: "Resumir contrato no padrão do setor",
    descricao: "Lê o contrato anexado e devolve partes, prazo, valor e multa no modelo do Jurídico.",
    setor: "Jurídico",
    pessoas: 14,
    ativo: true,
    quando: "Quando a pessoa anexar um contrato e pedir um resumo para o setor.",
    parametros: ["contrato (PDF de texto, obrigatório)", "nível de detalhe (curto ou completo)"],
    entrega: "Texto",
  },
  {
    id: "s2",
    tipo: "skill",
    nome: "Relatório mensal no modelo da empresa",
    descricao: "Monta o relatório do mês e entrega uma planilha no modelo do Financeiro.",
    setor: "Financeiro",
    pessoas: 22,
    ativo: true,
    quando: "Quando pedirem o fechamento do mês no formato que a diretoria lê.",
    parametros: ["mês de referência (obrigatório)"],
    entrega: "Um arquivo: planilha",
  },
  {
    id: "s3",
    tipo: "skill",
    nome: "Revisar e-mail para cliente",
    descricao: "Ajusta o texto ao tom da empresa antes do envio.",
    setor: "Todos os setores",
    pessoas: 31,
    ativo: true,
    quando: "Quando a pessoa colar um e-mail e pedir revisão antes de mandar.",
    parametros: ["texto do e-mail (obrigatório)"],
    entrega: "Texto",
  },
  {
    id: "s4",
    tipo: "skill",
    nome: "Buscar política interna",
    descricao: "Encontra o trecho da política e diz de qual documento ele veio.",
    setor: "Todos os setores",
    pessoas: 40,
    ativo: true,
    quando: "Quando perguntarem por uma regra interna da empresa.",
    parametros: ["assunto (obrigatório)"],
    entrega: "Texto",
  },
  {
    id: "s5",
    tipo: "skill",
    nome: "Calcular prazo de contrato",
    descricao: "Calcula a data final de um contrato a partir da assinatura e da vigência.",
    setor: "Jurídico",
    pessoas: 9,
    ativo: false,
    quando: "Quando pedirem até quando um contrato vale.",
    parametros: ["data da assinatura (obrigatório)", "vigência em meses (obrigatório)"],
    entrega: "Texto",
  },
  {
    id: "m1",
    tipo: "servidor",
    nome: "Sistema de RH",
    descricao: "Consulta saldo de férias e benefícios de quem pergunta.",
    setor: "RH",
    pessoas: 36,
    ativo: true,
    prefixo: "rh_",
    endereco: "https://rh.intranet.example/mcp",
    tempoLimite: 30,
    autenticacao: "Token",
    nomeDoSegredo: "Token do sistema de RH",
    ferramentas: [
      { nome: "rh_saldo_ferias", descricao: "Lê o saldo de férias", liberada: true, grava: false },
      { nome: "rh_beneficios", descricao: "Lista os benefícios", liberada: true, grava: false },
      { nome: "rh_pedir_ferias", descricao: "Abre um pedido de férias", liberada: false, grava: true },
    ],
  },
  {
    id: "m2",
    tipo: "servidor",
    nome: "Sistema de compras",
    descricao: "Busca um pedido de compra e a situação dele.",
    setor: "Financeiro",
    pessoas: 18,
    ativo: true,
    prefixo: "compras_",
    endereco: "https://compras.intranet.example/mcp",
    tempoLimite: 30,
    autenticacao: "Token",
    nomeDoSegredo: "Token do sistema de compras",
    ferramentas: [
      { nome: "compras_buscar_pedido", descricao: "Busca um pedido pelo número", liberada: true, grava: false },
      { nome: "compras_situacao_pedido", descricao: "Lê a situação do pedido", liberada: true, grava: false },
    ],
  },
  {
    id: "m3",
    tipo: "servidor",
    nome: "Suporte de TI",
    descricao: "Abre e consulta chamados do suporte.",
    setor: "Todos os setores",
    pessoas: 40,
    ativo: true,
    prefixo: "suporte_",
    endereco: "https://suporte.intranet.example/mcp",
    tempoLimite: 20,
    autenticacao: "Token",
    nomeDoSegredo: "Token do suporte de TI",
    ferramentas: [
      { nome: "suporte_consultar_chamado", descricao: "Consulta um chamado", liberada: true, grava: false },
      { nome: "suporte_abrir_chamado", descricao: "Abre um chamado", liberada: true, grava: true },
    ],
  },
  {
    id: "m4",
    tipo: "servidor",
    nome: "Repositório de contratos",
    descricao: "Localiza um contrato pelo nome da outra parte.",
    setor: "Jurídico",
    pessoas: 11,
    ativo: true,
    prefixo: "contratos_",
    endereco: "https://contratos.intranet.example/mcp",
    tempoLimite: 30,
    autenticacao: "Token",
    nomeDoSegredo: "Token do repositório de contratos",
    ferramentas: [{ nome: "contratos_buscar", descricao: "Busca um contrato", liberada: true, grava: false }],
  },
  {
    id: "m5",
    tipo: "servidor",
    nome: "Contas a pagar",
    descricao: "Consulta nota e pagamento.",
    setor: "Financeiro",
    pessoas: 0,
    ativo: false,
    prefixo: "financeiro_",
    endereco: "https://financeiro.intranet.example/mcp",
    tempoLimite: 30,
    autenticacao: "Sem autenticação",
    ferramentas: [
      { nome: "financeiro_consultar_nota", descricao: "Consulta uma nota fiscal", liberada: false, grava: false },
      { nome: "financeiro_consultar_pagamento", descricao: "Consulta um pagamento", liberada: false, grava: false },
    ],
  },
];

// ---------------------------------------------------------------- "Assistentes por setor" (S3)

export type Assistente = {
  id: string;
  nome: string;
  setor: string;
  descricao: string;
  instrucoes: string;
  gasto: number;
  limite: number;
  nota: number;
  ativo: boolean;
  /** Ids do catálogo: as skills e os servidores que ele usaria. */
  itens: string[];
};

export const ASSISTENTES: Assistente[] = [
  {
    id: "juridico",
    nome: "Assistente do Jurídico",
    setor: "Jurídico",
    descricao: "Lê cláusulas e aponta prazo, multa e foro.",
    instrucoes: "Responde só sobre contrato. Cita a cláusula de onde tirou a resposta. Diz quando o texto não traz a informação.",
    gasto: 78,
    limite: 120,
    nota: 4.6,
    ativo: true,
    itens: ["s1", "s4", "m4"],
  },
  {
    id: "rh",
    nome: "Assistente do RH",
    setor: "RH",
    descricao: "Explica férias, benefícios e folha de ponto.",
    instrucoes: "Responde pela política interna. Não informa dado de outra pessoa. Indica o canal do RH quando não souber.",
    gasto: 41,
    limite: 80,
    nota: 4.2,
    ativo: true,
    itens: ["s4", "m1"],
  },
  {
    id: "financeiro",
    nome: "Assistente do Financeiro",
    setor: "Financeiro",
    descricao: "Explica lançamentos e monta a conciliação do mês.",
    instrucoes: "Responde com o plano de contas da empresa. Mostra a conta usada em cada lançamento.",
    gasto: 0,
    limite: 100,
    nota: 3.9,
    ativo: false,
    itens: ["s2", "m5"],
  },
];

// ---------------------------------------------------------------- "API do switch" (S4)

export type Sistema = { id: string; nome: string; setor: string; para: string; uso: number; limite: number; chaveAtiva: boolean; emitida: string };

export const SISTEMAS: Sistema[] = [
  { id: "portal", nome: "Portal do colaborador", setor: "RH", para: "Responder dúvidas de férias e benefícios dentro do portal.", uso: 1240000, limite: 2000000, chaveAtiva: true, emitida: "03/11/2026" },
  { id: "contratos", nome: "Gestão de contratos", setor: "Jurídico", para: "Resumir cláusulas de contratos sem número de documento.", uso: 1290000, limite: 1500000, chaveAtiva: true, emitida: "18/10/2026" },
  { id: "fechamento", nome: "Fechamento contábil", setor: "Financeiro", para: "Explicar lançamentos do fechamento do mês.", uso: 310000, limite: 1000000, chaveAtiva: false, emitida: "02/09/2026" },
];

/** Os tipos de dado que a proteção poderia cobrir. Só o primeiro funciona hoje: é a regra do CPF e do CNPJ do switch. */
export const TIPOS_DE_DADO: { nome: string; hoje: boolean }[] = [
  { nome: "CPF e CNPJ formatados", hoje: true },
  { nome: "CPF e CNPJ sem pontuação", hoje: false },
  { nome: "Dados bancários", hoje: false },
  { nome: "Dados de saúde", hoje: false },
  { nome: "Nome com endereço", hoje: false },
];

// ---------------------------------------------------------------- "Canais" (S5)

export type Canal = { id: string; nome: string; linha: string; entra: string; regra: string; registro: string };

export const CANAIS: Canal[] = [
  {
    id: "intranet",
    nome: "Chat dentro da intranet",
    linha: "A pessoa entra com o login único da empresa e conversa sem sair da intranet.",
    entra: "Pelo login único da empresa: a pessoa é a mesma do chat, com o mesmo perfil e o mesmo setor.",
    regra: "A pergunta digitada passa pela regra do CPF e do CNPJ, que decide a rota antes de qualquer modelo.",
    registro: 'O turno entra no registro com a origem "Intranet", a rota, o motivo e os tokens. O texto da conversa não entra.',
  },
  {
    id: "mensagens",
    nome: "Chat na ferramenta de mensagens",
    linha: "A pergunta é feita na ferramenta de mensagens que a empresa já usa, pela conta da empresa.",
    entra: "Pela conta da empresa na ferramenta de mensagens: sem conta reconhecida, a pergunta não é respondida.",
    regra: "A mensagem passa pela regra do CPF e do CNPJ como uma pergunta digitada no chat, e a resposta volta na mesma conversa com a rota à vista.",
    registro: 'O turno entra no registro com a origem "Mensagens". O limite gasto é o da pessoa.',
  },
  {
    id: "audio",
    nome: "Áudio",
    linha: "O áudio vira texto na máquina, antes da regra do CPF e do CNPJ.",
    entra: "Pelo chat, já com a pessoa identificada. Formatos de exemplo: MP3, WAV e M4A, até 25 MB.",
    regra: "A conversão em texto é feita na máquina: o áudio não sai da empresa. O texto passa pela regra como uma pergunta digitada.",
    registro: 'O turno entra no registro com a origem "Áudio". Nem o áudio nem o texto dele entram.',
  },
  {
    id: "imagem",
    nome: "Imagem",
    linha: "O texto da imagem é lido na máquina, antes da regra do CPF e do CNPJ.",
    entra: "Pelo chat, já com a pessoa identificada. Formatos de exemplo: PNG e JPG, até 5 MB.",
    regra: "A leitura do texto é feita na máquina: a imagem não sai da empresa. O texto lido passa pela regra como uma pergunta digitada.",
    registro: 'O turno entra no registro com a origem "Imagem". Nem a imagem nem o texto dela entram.',
  },
];

/** Turnos de exemplo para a origem no registro: sem nome de pessoa e sem texto de conversa. */
export const TURNOS_DE_EXEMPLO: { quando: string; setor: string; origem: string; rota: string; tokens: number }[] = [
  { quando: "14/12 09:12", setor: "RH", origem: "Intranet", rota: "simples", tokens: 820 },
  { quando: "14/12 09:30", setor: "Jurídico", origem: "Chat", rota: "forte", tokens: 4310 },
  { quando: "14/12 10:02", setor: "Financeiro", origem: "Áudio", rota: "de número", tokens: 640 },
  { quando: "14/12 10:44", setor: "RH", origem: "Mensagens", rota: "simples", tokens: 510 },
  { quando: "14/12 11:05", setor: "Jurídico", origem: "Imagem", rota: "de número", tokens: 1180 },
];

// ---------------------------------------------------------------- "Gestão da plataforma" (S6)

/** Custo do mês e orçamento de cada setor, em dólar. */
export const COBRANCA: { setor: string; custo: number; orcamento: number }[] = [
  { setor: "Financeiro", custo: 96, orcamento: 200 },
  { setor: "Jurídico", custo: 212, orcamento: 250 },
  { setor: "RH", custo: 104.6, orcamento: 150 },
];

/** As três camadas do orçamento, da de fora para a de dentro. */
export const CAMADAS: { nome: string; quem: string; exemplo: string; valor: number }[] = [
  { nome: "Setor", quem: "O teto do mês, definido pelo administrador.", exemplo: "Jurídico", valor: 250 },
  { nome: "Assistente", quem: "Quanto o assistente do setor pode gastar.", exemplo: "Assistente do Jurídico", valor: 120 },
  { nome: "Pessoa", quem: "O limite de cada pessoa, definido pelo gestor.", exemplo: "Uma pessoa do Jurídico", valor: 20 },
];

/** Respostas por rota no mês. */
export const SAUDE: { rota: string; turnos: number; respondido: number; tempo: string }[] = [
  { rota: "de número", turnos: 412, respondido: 99.3, tempo: "1,8 s" },
  { rota: "simples", turnos: 1960, respondido: 99.8, tempo: "0,9 s" },
  { rota: "forte", turnos: 655, respondido: 98.6, tempo: "3,4 s" },
];

export const GUARDA_DO_REGISTRO = "24 meses";
