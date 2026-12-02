import { useState, useRef } from "react";
import { useParams, useSearchParams } from "next/navigation";
import {
  useGetStockDetail,
  useGetAIAnalysis,
  useFundamental,
} from "@/hooks/services";
import type { TimeframeInterval } from "@/types";
import { DEFAULT_TIMEFRAME } from "@/types";
import type {
  AnalysisTab,
  MainAnalysisTab,
  UseAnalysisPageReturn,
} from "./page.types";

const VALID_INTERVALS: TimeframeInterval[] = ["15m", "1h", "1d"];

export const useAnalysisPage = (): UseAnalysisPageReturn => {
  const params = useParams();
  const searchParams = useSearchParams();
  const ticker = params.ticker as string;

  const intervalParam = searchParams.get(
    "interval",
  ) as TimeframeInterval | null;
  const interval: TimeframeInterval =
    intervalParam && VALID_INTERVALS.includes(intervalParam)
      ? intervalParam
      : DEFAULT_TIMEFRAME;

  const [activeTab, setActiveTab] = useState<AnalysisTab>("simple");
  const [activeMainTab, setActiveMainTab] =
    useState<MainAnalysisTab>("technical");
  const [showPrompt, setShowPrompt] = useState(false);
  const [copied, setCopied] = useState(false);

  const hasRequestedAI = useRef(false);
  const hasRequestedFundamental = useRef(false);

  const { data, isLoading, isError, error, refetch, isFetching } =
    useGetStockDetail({ ticker, interval });

  const {
    data: aiData,
    isLoading: aiLoading,
    refetch: refetchAI,
  } = useGetAIAnalysis({ ticker, enabled: false });

  // Fundamental Analysis
  const {
    data: fundamentalData,
    loading: fundamentalLoading,
    error: fundamentalError,
    fetchFundamental,
  } = useFundamental();

  const handleAITabClick = () => {
    setActiveTab("ai");
    if (!aiData && !aiLoading && !hasRequestedAI.current) {
      hasRequestedAI.current = true;
      refetchAI();
    }
  };

  const handleFundamentalTabClick = () => {
    if (
      !fundamentalData &&
      !fundamentalLoading &&
      !hasRequestedFundamental.current
    ) {
      hasRequestedFundamental.current = true;
      fetchFundamental(ticker);
    }
  };

  const handleCopyPrompt = () => {
    if (aiData?.data?.prompt) {
      navigator.clipboard.writeText(aiData.data.prompt);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  const toggleShowPrompt = () => {
    setShowPrompt((prev) => !prev);
  };

  return {
    ticker,
    interval,
    activeTab,
    activeMainTab,
    showPrompt,
    copied,
    stock: data?.data ?? null,
    aiAnalysis: aiData?.data,
    isLoading,
    isError,
    error: error ?? null,
    isFetching,
    aiLoading,
    fundamentalData,
    fundamentalLoading,
    fundamentalError,
    setActiveTab,
    setActiveMainTab,
    handleAITabClick,
    handleFundamentalTabClick,
    handleCopyPrompt,
    toggleShowPrompt,
    refetch: () => refetch(),
  };
};
