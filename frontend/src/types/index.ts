// Document types
export interface Document {
  id: string;
  filename: string;
  file_type: string;
  file_size: number;
  status: 'pending' | 'processing' | 'completed' | 'failed';
  chunk_count: number;
  created_at: string;
  processed_at: string | null;
  error_message: string | null;
}

export interface DocumentListResponse {
  items: Document[];
  total: number;
  page: number;
  limit: number;
  has_more: boolean;
}

// Chat types
export interface Citation {
  document_id: string;
  document_name: string;
  chunk_id: string;
  text_excerpt: string;
  relevance_score: number;
  page_number: number | null;
}

export interface QueryRequest {
  question: string;
  document_ids?: string[];
  max_citations?: number;
}

export interface QueryResponse {
  query_id: string;
  question: string;
  answer: string;
  citations: Citation[];
  confidence_score: number;
  processing_time_ms: number;
  created_at: string;
}

export interface StreamChunk {
  type: 'status' | 'token' | 'citation' | 'done' | 'error';
  content: string;
  metadata?: Record<string, unknown>;
}

// Message types for chat UI
export interface Message {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  citations?: Citation[];
  timestamp: Date;
  isStreaming?: boolean;
}

// API Error
export interface ApiError {
  error: {
    code: string;
    message: string;
  };
}
