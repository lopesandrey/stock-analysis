"use client";

import { useEffect, useRef } from "react";
import {
  createChart,
  ColorType,
  CandlestickSeries,
  HistogramSeries,
  CrosshairMode,
  type IChartApi,
  type UTCTimestamp,
} from "lightweight-charts";
import type { PriceRecord } from "@/types";
import type { StockChartProps } from "./StockChart.types";

/**
 * Gets the timezone offset in seconds for São Paulo (America/Sao_Paulo).
 * São Paulo is UTC-3, so we return -3 hours in seconds.
 * During daylight saving (if applicable), this would be different.
 */
const getSaoPauloOffsetSeconds = (): number => {
  // São Paulo is typically UTC-3 (no daylight saving since 2019)
  return -3 * 60 * 60; // -10800 seconds
};

/**
 * Prepares chart data by sorting, deduplicating and using timestamp for intraday data.
 * The lightweight-charts library requires data to be sorted ascending by time with no duplicates.
 *
 * IMPORTANT: lightweight-charts interprets timestamps as UTC. Since our data comes from
 * the Brazilian market (B3), the timestamps represent São Paulo time (UTC-3).
 * To display the correct local time, we adjust the timestamps to be "local time as UTC".
 */
const prepareChartData = (data: PriceRecord[]) => {
  // Get timezone offset to convert from UTC to local time display
  // São Paulo is UTC-3, so UTC = Local + 3h, meaning Local = UTC - 3h
  // To make the chart show local time, we need to subtract the offset
  const offsetSeconds = getSaoPauloOffsetSeconds();

  // Convert to timestamp-based records and sort ascending
  const timestampRecords = data
    .map((record) => ({
      ...record,
      // Use timestamp if available, otherwise parse date string
      // Then adjust for timezone so chart displays local time
      timestamp:
        (record.timestamp ||
          Math.floor(new Date(record.date).getTime() / 1000)) + offsetSeconds,
    }))
    .sort((a, b) => a.timestamp - b.timestamp);

  // Remove duplicates by keeping only the last record for each timestamp
  const uniqueMap = new Map<number, (typeof timestampRecords)[0]>();
  for (const record of timestampRecords) {
    uniqueMap.set(record.timestamp, record);
  }

  return Array.from(uniqueMap.values());
};

export const StockChart = (props: StockChartProps) => {
  const { data } = props;

  const chartContainerRef = useRef<HTMLDivElement>(null);
  const chartRef = useRef<IChartApi | null>(null);

  useEffect(() => {
    if (!chartContainerRef.current || !data || data.length === 0) return;

    const chart = createChart(chartContainerRef.current, {
      layout: {
        background: { type: ColorType.Solid, color: "#1e293b" },
        textColor: "#94a3b8",
      },
      grid: {
        vertLines: { color: "#334155" },
        horzLines: { color: "#334155" },
      },
      width: chartContainerRef.current.clientWidth,
      height: 400,
      timeScale: {
        borderColor: "#475569",
        timeVisible: true,
        secondsVisible: false,
      },
      rightPriceScale: {
        borderColor: "#475569",
      },
      crosshair: {
        // CrosshairMode.Normal = 0 shows both lines following mouse
        // CrosshairMode.Magnet = 1 snaps to nearest data point
        mode: CrosshairMode.Normal,
        vertLine: {
          color: "#6366f1",
          width: 1,
          style: 2, // Dashed line
          labelBackgroundColor: "#6366f1",
          labelVisible: true,
        },
        horzLine: {
          color: "#f59e0b", // Amber color for price line
          width: 1,
          style: 2, // Dashed line
          labelBackgroundColor: "#f59e0b",
          labelVisible: true, // Shows price label on right axis
        },
      },
    });

    const candlestickSeries = chart.addSeries(CandlestickSeries, {
      upColor: "#10b981",
      downColor: "#ef4444",
      borderVisible: false,
      wickUpColor: "#10b981",
      wickDownColor: "#ef4444",
    });

    // Prepare data: sort ascending and remove duplicates
    const preparedData = prepareChartData(data);

    const chartData = preparedData.map((record) => ({
      time: record.timestamp as UTCTimestamp,
      open: record.open,
      high: record.high,
      low: record.low,
      close: record.close,
    }));

    candlestickSeries.setData(chartData);

    // Volume
    const volumeSeries = chart.addSeries(HistogramSeries, {
      color: "#6366f1",
      priceFormat: {
        type: "volume",
      },
      priceScaleId: "",
    });

    volumeSeries.priceScale().applyOptions({
      scaleMargins: {
        top: 0.8,
        bottom: 0,
      },
    });

    const volumeData = preparedData.map((record) => ({
      time: record.timestamp as UTCTimestamp,
      value: record.volume,
      color: record.close >= record.open ? "#10b98133" : "#ef444433",
    }));

    volumeSeries.setData(volumeData);

    chart.timeScale().fitContent();

    chartRef.current = chart;

    // Resize handler
    const handleResize = () => {
      if (chartContainerRef.current && chartRef.current) {
        chartRef.current.applyOptions({
          width: chartContainerRef.current.clientWidth,
        });
      }
    };

    window.addEventListener("resize", handleResize);

    return () => {
      window.removeEventListener("resize", handleResize);
      chart.remove();
    };
  }, [data]);

  if (!data || data.length === 0) {
    return (
      <div className="h-[400px] flex items-center justify-center bg-slate-700/50 rounded-lg">
        <p className="text-gray-400">Dados históricos não disponíveis</p>
      </div>
    );
  }

  const hasLimitedData = data.length < 30;

  return (
    <div className="relative">
      <div
        ref={chartContainerRef}
        className="rounded-lg overflow-hidden"
        data-testid="stock-chart"
      />
      <div className="absolute top-2 right-2 px-2 py-1 bg-slate-800/80 rounded text-xs text-gray-400">
        {data.length} candles
      </div>
      {hasLimitedData && (
        <div className="mt-2 px-3 py-2 bg-yellow-500/10 border border-yellow-500/30 rounded-lg">
          <p className="text-yellow-400 text-xs">
            ⚠️ Dados limitados: A API Brapi pode retornar menos dados para
            intervalos intraday (15m, 1h) no plano gratuito. Para mais dados,
            considere usar o intervalo Diário ou uma API premium.
          </p>
        </div>
      )}
    </div>
  );
};
