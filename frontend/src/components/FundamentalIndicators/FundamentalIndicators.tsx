/**
 * FundamentalIndicators - Fundamental Analysis component
 *
 * Presents indicators in a clear and educational way for all levels
 * of investment knowledge.
 */

import {
  DollarSign,
  TrendingUp,
  Landmark,
  BarChart3,
  Info,
  HelpCircle,
  CheckCircle,
  XCircle,
} from "lucide-react";
import type { FundamentalIndicatorsProps } from "./FundamentalIndicators.types";
import {
  formatFundamentalValue,
  getScoreColor,
} from "@/types/fundamental.types";
import { Tooltip } from "@/components/ui/Tooltip";
import {
  ScoreBadge,
  IndicatorRow,
  CategoryCard,
  FlagBadge,
} from "./components";

export const FundamentalIndicators = ({
  data,
  ticker,
}: FundamentalIndicatorsProps) => {
  const {
    valuation,
    profitability,
    debt,
    growth,
    scores,
    flags,
    interpretation,
    meta,
  } = data;

  // Helpers to determine whether an indicator is positive/negative
  const isGoodPE =
    valuation.peRatio !== null &&
    valuation.peRatio > 0 &&
    valuation.peRatio <= 12;
  const isGoodPB =
    valuation.pbRatio !== null &&
    valuation.pbRatio > 0 &&
    valuation.pbRatio <= 1.5;
  const isGoodEV =
    valuation.evEbitda !== null &&
    valuation.evEbitda > 0 &&
    valuation.evEbitda <= 8;
  const isGoodDY =
    valuation.dividendYield !== null && valuation.dividendYield >= 4;

  const isGoodROE = profitability.roe !== null && profitability.roe >= 15;
  const isGoodROA = profitability.roa !== null && profitability.roa >= 5;
  const isGoodMargin =
    profitability.profitMargin !== null && profitability.profitMargin >= 10;
  const isGoodEbitda =
    profitability.ebitdaMargin !== null && profitability.ebitdaMargin >= 20;

  const isBadDebt = debt.debtToEquity !== null && debt.debtToEquity > 150;
  const isGoodDebt = debt.debtToEquity !== null && debt.debtToEquity < 100;
  const isBadLiquidity = debt.currentRatio !== null && debt.currentRatio < 1;
  const isGoodLiquidity =
    debt.currentRatio !== null && debt.currentRatio >= 1.2;

  const isGoodRevenueGrowth =
    growth.revenueGrowth !== null && growth.revenueGrowth >= 10;
  const isGoodEarningsGrowth =
    growth.earningsGrowth !== null && growth.earningsGrowth >= 15;

  const totalScoreColor = getScoreColor(scores.total);

  return (
    <div className="space-y-6">
      {/* Header with Total Score */}
      <div className="bg-gradient-to-r from-purple-900/30 to-blue-900/30 rounded-xl border border-purple-500/30 p-6">
        <div className="flex flex-col md:flex-row md:items-center md:justify-between gap-4">
          <div className="flex items-center gap-4">
            <div className="p-3 bg-purple-500/20 rounded-xl">
              <BarChart3 className="w-8 h-8 text-purple-400" />
            </div>
            <div>
              <h2 className="text-xl font-bold text-white flex items-center gap-2">
                Análise Fundamentalista
                <Tooltip
                  content="Analisa a saúde financeira da empresa: se está barata, se dá lucro, se tem muita dívida e se está crescendo."
                  showIcon={true}
                >
                  <span />
                </Tooltip>
              </h2>
              <p className="text-gray-400 text-sm">
                {ticker} • {data.sector || "Setor não informado"}
                {data.industry && ` • ${data.industry}`}
              </p>
            </div>
          </div>

          <div className="flex flex-col items-center md:items-end gap-1">
            <div className={`text-4xl font-bold ${totalScoreColor}`}>
              {scores.total}
              <span className="text-xl text-gray-400">/100</span>
            </div>
            <div className={`text-sm font-medium ${totalScoreColor}`}>
              {interpretation}
            </div>
          </div>
        </div>

        {/* Flags */}
        {flags.length > 0 && (
          <div className="mt-4 pt-4 border-t border-purple-500/20">
            <div className="flex flex-wrap gap-2">
              {flags.map((flag) => (
                <FlagBadge key={flag.code} flag={flag} />
              ))}
            </div>
          </div>
        )}
      </div>

      {/* Quick Summary for Beginners */}
      <div className="bg-blue-900/20 border border-blue-500/30 rounded-xl p-4">
        <div className="flex items-start gap-3">
          <Info className="w-5 h-5 text-blue-400 mt-0.5" />
          <div>
            <h3 className="font-semibold text-blue-300 mb-1">
              O que isso significa?
            </h3>
            <p className="text-gray-300 text-sm leading-relaxed">
              {scores.total >= 75 && (
                <>
                  A empresa{" "}
                  <strong className="text-green-400">parece saudável</strong>:
                  está com preço acessível, gera bons lucros e tem dívidas
                  controladas. Pode ser uma boa oportunidade de investimento.
                </>
              )}
              {scores.total >= 50 && scores.total < 75 && (
                <>
                  A empresa está{" "}
                  <strong className="text-yellow-400">
                    em situação regular
                  </strong>
                  : alguns indicadores são bons, outros precisam de atenção.
                  Analise os pontos fracos antes de investir.
                </>
              )}
              {scores.total < 50 && (
                <>
                  A empresa{" "}
                  <strong className="text-red-400">precisa de cuidado</strong>:
                  pode estar cara, com baixa rentabilidade ou muito endividada.
                  Analise bem antes de considerar investir.
                </>
              )}
            </p>
          </div>
        </div>
      </div>

      {/* Scores by Category */}
      <div className="flex flex-wrap gap-2 justify-center">
        <ScoreBadge score={scores.valuation} label="Preço" />
        <ScoreBadge score={scores.profitability} label="Lucro" />
        <ScoreBadge score={scores.debt} label="Dívida" />
        <ScoreBadge score={scores.growth} label="Crescimento" />
      </div>

      {/* Category Cards */}
      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {/* Valuation */}
        <CategoryCard
          title="💰 Preço (Valuation)"
          icon={<DollarSign className="w-5 h-5 text-yellow-400" />}
          score={scores.valuation}
          description="A ação está barata ou cara?"
        >
          <IndicatorRow
            label="P/L"
            value={formatFundamentalValue(valuation.peRatio, "ratio")}
            helpKey="peRatio"
            isPositive={isGoodPE}
            isNegative={valuation.peRatio !== null && valuation.peRatio > 20}
          />
          <IndicatorRow
            label="P/VP"
            value={formatFundamentalValue(valuation.pbRatio, "ratio")}
            helpKey="pbRatio"
            isPositive={isGoodPB}
            isNegative={valuation.pbRatio !== null && valuation.pbRatio > 3}
          />
          <IndicatorRow
            label="EV/EBITDA"
            value={formatFundamentalValue(valuation.evEbitda, "ratio")}
            helpKey="evEbitda"
            isPositive={isGoodEV}
            isNegative={valuation.evEbitda !== null && valuation.evEbitda > 12}
          />
          <IndicatorRow
            label="Div. Yield"
            value={formatFundamentalValue(valuation.dividendYield, "percent")}
            helpKey="dividendYield"
            isPositive={isGoodDY}
          />
        </CategoryCard>

        {/* Rentabilidade */}
        <CategoryCard
          title="📈 Rentabilidade"
          icon={<TrendingUp className="w-5 h-5 text-green-400" />}
          score={scores.profitability}
          description="A empresa dá lucro?"
        >
          <IndicatorRow
            label="ROE"
            value={formatFundamentalValue(profitability.roe, "percent")}
            helpKey="roe"
            isPositive={isGoodROE}
            isNegative={profitability.roe !== null && profitability.roe < 0}
          />
          <IndicatorRow
            label="ROA"
            value={formatFundamentalValue(profitability.roa, "percent")}
            helpKey="roa"
            isPositive={isGoodROA}
            isNegative={profitability.roa !== null && profitability.roa < 0}
          />
          <IndicatorRow
            label="Margem Líquida"
            value={formatFundamentalValue(
              profitability.profitMargin,
              "percent",
            )}
            helpKey="profitMargin"
            isPositive={isGoodMargin}
            isNegative={
              profitability.profitMargin !== null &&
              profitability.profitMargin < 0
            }
          />
          <IndicatorRow
            label="Margem EBITDA"
            value={formatFundamentalValue(
              profitability.ebitdaMargin,
              "percent",
            )}
            helpKey="ebitdaMargin"
            isPositive={isGoodEbitda}
          />
        </CategoryCard>

        {/* Endividamento */}
        <CategoryCard
          title="🏦 Endividamento"
          icon={<Landmark className="w-5 h-5 text-red-400" />}
          score={scores.debt}
          description="A empresa deve muito?"
        >
          <IndicatorRow
            label="Dívida/PL"
            value={formatFundamentalValue(debt.debtToEquity, "percent")}
            helpKey="debtToEquity"
            isPositive={isGoodDebt}
            isNegative={isBadDebt}
          />
          <IndicatorRow
            label="Liquidez"
            value={formatFundamentalValue(debt.currentRatio, "ratio")}
            helpKey="currentRatio"
            isPositive={isGoodLiquidity}
            isNegative={isBadLiquidity}
          />
          <IndicatorRow
            label="Dívida Líquida"
            value={formatFundamentalValue(debt.netDebt, "money")}
            helpKey="netDebt"
            isPositive={debt.netDebt !== null && debt.netDebt < 0}
          />
          {debt.totalCash !== null && (
            <div className="flex items-center justify-between py-2 text-sm">
              <span className="text-gray-400">Caixa</span>
              <span className="text-gray-300 font-mono">
                {formatFundamentalValue(debt.totalCash, "money")}
              </span>
            </div>
          )}
        </CategoryCard>

        {/* Crescimento */}
        <CategoryCard
          title="🚀 Crescimento"
          icon={<BarChart3 className="w-5 h-5 text-blue-400" />}
          score={scores.growth}
          description="A empresa está crescendo?"
        >
          <IndicatorRow
            label="Receita (YoY)"
            value={formatFundamentalValue(growth.revenueGrowth, "percent")}
            helpKey="revenueGrowth"
            isPositive={isGoodRevenueGrowth}
            isNegative={
              growth.revenueGrowth !== null && growth.revenueGrowth < 0
            }
          />
          <IndicatorRow
            label="Lucro (YoY)"
            value={formatFundamentalValue(growth.earningsGrowth, "percent")}
            helpKey="earningsGrowth"
            isPositive={isGoodEarningsGrowth}
            isNegative={
              growth.earningsGrowth !== null && growth.earningsGrowth < 0
            }
          />

          {/* Additional Information */}
          {meta.marketCap !== null && (
            <div className="flex items-center justify-between py-2 text-sm border-t border-gray-700/50 mt-2">
              <span className="text-gray-400">Market Cap</span>
              <span className="text-gray-300 font-mono">
                {formatFundamentalValue(meta.marketCap, "money")}
              </span>
            </div>
          )}
          {meta.employees !== null && (
            <div className="flex items-center justify-between py-2 text-sm">
              <span className="text-gray-400">Funcionários</span>
              <span className="text-gray-300 font-mono">
                {meta.employees.toLocaleString("pt-BR")}
              </span>
            </div>
          )}
        </CategoryCard>
      </div>

      {/* Color Legend */}
      <div className="bg-gray-800/30 rounded-lg p-4 text-center">
        <p className="text-gray-400 text-xs mb-2">Legenda dos indicadores:</p>
        <div className="flex flex-wrap justify-center gap-4 text-sm">
          <div className="flex items-center gap-1.5">
            <CheckCircle className="w-4 h-4 text-green-400" />
            <span className="text-gray-300">Bom</span>
          </div>
          <div className="flex items-center gap-1.5">
            <XCircle className="w-4 h-4 text-red-400" />
            <span className="text-gray-300">Atenção</span>
          </div>
          <div className="flex items-center gap-1.5">
            <HelpCircle className="w-4 h-4 text-gray-400" />
            <span className="text-gray-300">Passe o mouse para detalhes</span>
          </div>
        </div>
      </div>
    </div>
  );
};

export default FundamentalIndicators;
