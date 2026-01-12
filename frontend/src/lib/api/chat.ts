import apiClient from './client';
import { QueryRequest, QueryResponse, StreamChunk } from '@/types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || '';

export async function queryDocuments(request: QueryRequest): Promise<QueryResponse> {
  const response = await apiClient.post<QueryResponse>('/chat/query', request);
  return response.data;
}

export async function* streamQuery(
  request: QueryRequest
): AsyncGenerator<StreamChunk, void, unknown> {
  const response = await fetch(`${API_BASE_URL}/api/v1/chat/query/stream`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify(request),
  });

  if (!response.ok) {
    throw new Error(`HTTP error! status: ${response.status}`);
  }

  const reader = response.body?.getReader();
  if (!reader) {
    throw new Error('No response body');
  }

  const decoder = new TextDecoder();
  let buffer = '';

  while (true) {
    const { done, value } = await reader.read();

    if (done) break;

    buffer += decoder.decode(value, { stream: true });
    const lines = buffer.split('\n');
    buffer = lines.pop() || '';

    for (const line of lines) {
      if (line.startsWith('data: ')) {
        const data = line.slice(6);
        try {
          const chunk: StreamChunk = JSON.parse(data);
          yield chunk;
        } catch (e) {
          console.error('Failed to parse chunk:', data);
        }
      }
    }
  }
}
