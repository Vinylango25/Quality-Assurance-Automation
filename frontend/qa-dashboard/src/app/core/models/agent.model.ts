export interface Agent {
  name: string;
  total_sessions: number;
  average_score: number;
  pass_rate: number;
  campaign?: string[];
}

export interface AgentSummary {
  total_agents: number;
  avgQAScore: number;
  tickets_evaluated: number;
  total_agent_failed_tickets: number;
  total_agent_tickets: number;
}
