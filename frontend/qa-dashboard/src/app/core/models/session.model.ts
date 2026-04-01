export interface QASession {
  id: number;
  conversation_file?: string;
  agent_name: string;
  survey_id: number;
  survey_title?: string;
  campaign?: string;
  conversation_date: string;
  evaluated_at?: string;
  duration_seconds?: number;
  total_questions?: number;
  questions_passed?: number;
  average_score?: number;
}

export interface Evaluation {
  id: number;
  session_id: number;
  question_id: string;
  question_title?: string;
  question_text?: string;
  question_type?: string;
  category?: string;
  answer?: string;
  score?: number;
  passed?: boolean;
  evidence?: string;
  reasoning?: string;
}
