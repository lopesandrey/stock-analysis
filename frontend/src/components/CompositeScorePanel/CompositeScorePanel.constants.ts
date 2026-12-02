import type { FlagInfo } from "./CompositeScorePanel.types";

export const FLAG_DESCRIPTIONS: Record<string, FlagInfo> = {
  QUALITY: {
    label: "Qualidade",
    description:
      "Empresa com bons fundamentos: alta rentabilidade (ROE), margens saudáveis e baixo endividamento.",
  },
  UNDERVALUED: {
    label: "Subvalorizada",
    description:
      "Ação negociando abaixo do valor justo estimado. P/L e P/VP indicam desconto em relação ao setor.",
  },
  HIGH_DIVIDEND: {
    label: "Alto Dividendo",
    description:
      "Dividend Yield acima da média do mercado, com payout sustentável.",
  },
  VALUE_TRAP: {
    label: "Armadilha de Valor",
    description:
      "Parece barata pelo P/L, mas fundamentos fracos (margens caindo, dívida alta). Pode continuar caindo.",
  },
  DIVIDEND_TRAP: {
    label: "Armadilha de Dividendo",
    description:
      "Dividendo alto mas insustentável. Payout muito elevado ou lucros em queda podem cortar proventos.",
  },
  HIGH_LEVERAGE: {
    label: "Alto Endividamento",
    description:
      "Dívida/Patrimônio elevada. Empresa vulnerável a juros altos e crises de liquidez.",
  },
  NEGATIVE_EQUITY: {
    label: "Patrimônio Negativo",
    description:
      "Patrimônio líquido negativo — dívidas superam os ativos. Risco elevado de insolvência.",
  },
  LOW_LIQUIDITY: {
    label: "Baixa Liquidez",
    description:
      "Volume de negociação baixo. Pode ser difícil comprar ou vender sem impactar o preço.",
  },
  GROWTH_EXPENSIVE: {
    label: "Crescimento Caro",
    description:
      "Empresa em crescimento, mas múltiplos (P/L, EV/EBITDA) esticados. Preço já reflete expectativas altas.",
  },
};

export const POSITIVE_FLAGS = ["QUALITY", "UNDERVALUED", "HIGH_DIVIDEND"];

export const TOOLTIPS = {
  title:
    "Combina a análise técnica (indicadores, tendência, volume) com a análise fundamentalista (valuation, rentabilidade, endividamento) num score único de 0 a 100.",
  technicalLabel:
    "Score baseado em 25+ indicadores técnicos: RSI, MACD, médias móveis, volume, volatilidade e padrões de candlestick.",
  fundamentalLabel:
    "Score baseado nos fundamentos da empresa: P/L, P/VP, ROE, margens, endividamento e crescimento. Dados do Yahoo Finance.",
  flagsSection:
    "Flags são alertas automáticos baseados nos fundamentos. Flags positivas (verde) adicionam pontos ao score. Flags negativas (vermelho) subtraem pontos.",
  modifier:
    "Soma dos bônus e penalidades das flags. Valor positivo favorece compra, negativo indica cautela.",
  noFundamental:
    "Não foi possível obter dados fundamentalistas para esta ação. O score usa apenas a análise técnica.",
} as const;
