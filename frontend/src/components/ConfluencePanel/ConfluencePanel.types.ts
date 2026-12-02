import type { ConfluenceData } from "@/types/stock.types";

export type ConfluencePanelProps = {
  data: ConfluenceData;
};

export type DirectionStyle = {
  bg: string;
  text: string;
  label: string;
  icon: string;
};
