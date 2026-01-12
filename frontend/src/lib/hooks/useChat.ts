'use client';

import { useState, useCallback } from 'react';
import { streamQuery, queryDocuments } from '../api/chat';
import { Message, Citation, QueryRequest } from '@/types';

export function useChat() {
  const [messages, setMessages] = useState<Message[]>([]);
  const [isLoading, setIsLoading] = useState(false);

  const sendMessage = useCallback(
    async (question: string, documentIds?: string[], useStreaming = true) => {
      const userMessage: Message = {
        id: crypto.randomUUID(),
        role: 'user',
        content: question,
        timestamp: new Date(),
      };

      setMessages((prev) => [...prev, userMessage]);
      setIsLoading(true);

      const assistantMessageId = crypto.randomUUID();
      const assistantMessage: Message = {
        id: assistantMessageId,
        role: 'assistant',
        content: '',
        citations: [],
        timestamp: new Date(),
        isStreaming: true,
      };

      setMessages((prev) => [...prev, assistantMessage]);

      const request: QueryRequest = {
        question,
        document_ids: documentIds,
        max_citations: 5,
      };

      try {
        if (useStreaming) {
          let content = '';
          const citations: Citation[] = [];

          for await (const chunk of streamQuery(request)) {
            if (chunk.type === 'token') {
              content += chunk.content;
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === assistantMessageId
                    ? { ...m, content, isStreaming: true }
                    : m
                )
              );
            } else if (chunk.type === 'citation' && chunk.metadata) {
              citations.push(chunk.metadata as unknown as Citation);
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === assistantMessageId ? { ...m, citations } : m
                )
              );
            } else if (chunk.type === 'done') {
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === assistantMessageId
                    ? { ...m, isStreaming: false }
                    : m
                )
              );
            } else if (chunk.type === 'error') {
              setMessages((prev) =>
                prev.map((m) =>
                  m.id === assistantMessageId
                    ? {
                        ...m,
                        content: `Error: ${chunk.content}`,
                        isStreaming: false,
                      }
                    : m
                )
              );
            }
          }
        } else {
          const response = await queryDocuments(request);
          setMessages((prev) =>
            prev.map((m) =>
              m.id === assistantMessageId
                ? {
                    ...m,
                    content: response.answer,
                    citations: response.citations,
                    isStreaming: false,
                  }
                : m
            )
          );
        }
      } catch (error) {
        const errorMessage = error instanceof Error ? error.message : 'An error occurred';
        setMessages((prev) =>
          prev.map((m) =>
            m.id === assistantMessageId
              ? { ...m, content: `Error: ${errorMessage}`, isStreaming: false }
              : m
          )
        );
      } finally {
        setIsLoading(false);
      }
    },
    []
  );

  const clearMessages = useCallback(() => {
    setMessages([]);
  }, []);

  return {
    messages,
    isLoading,
    sendMessage,
    clearMessages,
  };
}
