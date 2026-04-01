export interface AnalyticsSummary {
  total_sessions: number;
  average_score: number | null;
  pass_rate: number;
  total_questions_evaluated: number;
}

export interface ScoreTrend {
  date: string;
  average_score: number;
  sessions: number;
  pass_rate: number;
}

export interface AgentPerformance {
  agent_name: string;
  total_sessions: number;
  average_score: number;
  pass_rate: number;
}

export interface HeatmapData {
  data: (number | null)[][];
  xAxisLabels: string[];
  yAxisLabels: string[];
}

export interface WordCloudItem {
  text: string;
  value: number;
}
