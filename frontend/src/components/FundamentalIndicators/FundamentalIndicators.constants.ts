/**
 * Constants and educational explanations for fundamental indicators
 */

export type IndicatorHelp = {
  name: string;
  short: string;
  detail: string;
  ideal: string;
};

export const INDICATOR_HELP: Record<string, IndicatorHelp> = {
  // Valuation
  peRatio: {
    name: "P/L (Preço/Lucro)",
    short: "Quantos anos de lucro para pagar o preço da ação",
    detail:
      'Se P/L = 10, você "recupera" o investimento em 10 anos de lucro. Menor = mais barato.',
    ideal: "Entre 5 e 15 é considerado bom",
  },
  pbRatio: {
    name: "P/VP (Preço/Valor Patrimonial)",
    short: "Quanto você paga pelo patrimônio da empresa",
    detail:
      "Se P/VP = 1, você paga exatamente o valor do patrimônio. Menor que 1 = pagando menos.",
    ideal: "Menor que 1,5 é considerado bom",
  },
  evEbitda: {
    name: "EV/EBITDA",
    short: "Valor da empresa vs geração de caixa",
    detail:
      'Mede quantos anos de lucro operacional para "comprar" a empresa toda.',
    ideal: "Menor que 8 é considerado bom",
  },
  dividendYield: {
    name: "Dividend Yield",
    short: "Rendimento de dividendos por ano",
    detail:
      "Se DY = 8%, você recebe R$ 8 de dividendos para cada R$ 100 investidos.",
    ideal: "Acima de 4% é interessante",
  },

  // Rentabilidade
  roe: {
    name: "ROE (Retorno sobre Patrimônio)",
    short: "Quanto a empresa gera de lucro sobre o patrimônio",
    detail:
      "Se ROE = 20%, a empresa gera 20% de lucro sobre o dinheiro dos acionistas.",
    ideal: "Acima de 15% é excelente",
  },
  roa: {
    name: "ROA (Retorno sobre Ativos)",
    short: "Eficiência em usar os ativos",
    detail:
      "Quanto de lucro a empresa gera para cada R$ 1 investido em ativos.",
    ideal: "Acima de 5% é bom",
  },
  profitMargin: {
    name: "Margem Líquida",
    short: "Quanto sobra de lucro de cada venda",
    detail: "Se margem = 15%, de cada R$ 100 em vendas, sobra R$ 15 de lucro.",
    ideal: "Acima de 10% é saudável",
  },
  ebitdaMargin: {
    name: "Margem EBITDA",
    short: "Eficiência operacional",
    detail:
      "Lucro operacional antes de juros, impostos e depreciação sobre a receita.",
    ideal: "Acima de 20% indica eficiência",
  },

  // Endividamento
  debtToEquity: {
    name: "Dívida/Patrimônio",
    short: "Quanto a empresa deve vs o que ela tem",
    detail: "Se = 100%, a empresa deve tanto quanto vale. Menor = mais segura.",
    ideal: "Menor que 100% é mais seguro",
  },
  currentRatio: {
    name: "Liquidez Corrente",
    short: "Capacidade de pagar dívidas de curto prazo",
    detail:
      "Se = 1,5, a empresa tem R$ 1,50 para cada R$ 1,00 a pagar no curto prazo.",
    ideal: "Acima de 1,0 é necessário",
  },
  netDebt: {
    name: "Dívida Líquida",
    short: "Dívida total menos o caixa",
    detail:
      "Quanto a empresa realmente deve depois de usar o caixa disponível.",
    ideal: "Menor ou negativa é bom",
  },

  // Crescimento
  revenueGrowth: {
    name: "Crescimento de Receita",
    short: "Quanto as vendas cresceram no último ano",
    detail:
      "Compara vendas atuais com o ano anterior. Positivo = empresa crescendo.",
    ideal: "Acima de 10% indica crescimento",
  },
  earningsGrowth: {
    name: "Crescimento de Lucro",
    short: "Quanto o lucro cresceu no último ano",
    detail:
      "Compara lucro atual com o ano anterior. Positivo = empresa lucrando mais.",
    ideal: "Acima de 15% é excelente",
  },
};

/**
 * Formats the tooltip content from the indicator key
 */
export const formatTooltipContent = (helpKey: string): string => {
  const help = INDICATOR_HELP[helpKey];
  if (!help) return "";
  return `${help.name}: ${help.short}. ${help.detail} 💡 ${help.ideal}`;
};
