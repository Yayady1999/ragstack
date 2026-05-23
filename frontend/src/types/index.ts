export interface DocumentMeta {
  id: string;
  filename: string;
  source: string;
  content_type: string;
  size_bytes: number;
  chunk_count: number;
  status: string;
  uploaded_at: string;
  error: string | null;
}

export interface SourceChunk {
  text: string;
  document: string;
  score: number;
}

export interface ChatResponse {
  answer: string;
  sources: SourceChunk[];
}

export interface RuntimeSettings {
  llm_provider: string;
  api_key: string;
  embedding_model: string;
  chat_model: string;
  chunk_size: number;
  chunk_overlap: number;
  top_k: number;
  temperature: number;
}

export interface TokenResponse {
  access_token: string;
  token_type: string;
  role: string;
}
