'use client';

import { User, Bot, FileText, ExternalLink } from 'lucide-react';
import ReactMarkdown from 'react-markdown';
import { Message } from '@/types';
import { CitationCard } from './CitationCard';
import clsx from 'clsx';

interface MessageBubbleProps {
  message: Message;
}

export function MessageBubble({ message }: MessageBubbleProps) {
  const isUser = message.role === 'user';

  return (
    <div
      className={clsx(
        'flex items-start space-x-3',
        isUser ? 'flex-row-reverse space-x-reverse' : ''
      )}
    >
      {/* Avatar */}
      <div
        className={clsx(
          'flex-shrink-0 w-8 h-8 rounded-full flex items-center justify-center',
          isUser ? 'bg-primary-100' : 'bg-gray-100'
        )}
      >
        {isUser ? (
          <User className="h-5 w-5 text-primary-600" />
        ) : (
          <Bot className="h-5 w-5 text-gray-600" />
        )}
      </div>

      {/* Message content */}
      <div
        className={clsx(
          'flex-1 max-w-[80%]',
          isUser ? 'flex flex-col items-end' : ''
        )}
      >
        <div
          className={clsx(
            'rounded-lg px-4 py-3',
            isUser
              ? 'bg-primary-600 text-white'
              : 'bg-gray-100 text-gray-900'
          )}
        >
          {isUser ? (
            <p className="text-sm whitespace-pre-wrap">{message.content}</p>
          ) : (
            <div className="prose prose-sm max-w-none">
              {message.isStreaming && !message.content ? (
                <div className="flex items-center space-x-2">
                  <div className="flex space-x-1">
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '0ms' }} />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '150ms' }} />
                    <div className="w-2 h-2 bg-gray-400 rounded-full animate-bounce" style={{ animationDelay: '300ms' }} />
                  </div>
                  <span className="text-sm text-gray-500">Thinking...</span>
                </div>
              ) : (
                <ReactMarkdown
                  components={{
                    p: ({ children }) => <p className="mb-2 last:mb-0">{children}</p>,
                    ul: ({ children }) => <ul className="list-disc list-inside mb-2">{children}</ul>,
                    ol: ({ children }) => <ol className="list-decimal list-inside mb-2">{children}</ol>,
                    li: ({ children }) => <li className="mb-1">{children}</li>,
                    strong: ({ children }) => <strong className="font-semibold">{children}</strong>,
                    code: ({ children }) => (
                      <code className="bg-gray-200 px-1 py-0.5 rounded text-sm">{children}</code>
                    ),
                  }}
                >
                  {message.content}
                </ReactMarkdown>
              )}
              {message.isStreaming && message.content && (
                <span className="inline-block w-2 h-4 bg-gray-400 animate-pulse ml-1" />
              )}
            </div>
          )}
        </div>

        {/* Citations */}
        {!isUser && message.citations && message.citations.length > 0 && (
          <div className="mt-3 space-y-2">
            <p className="text-xs font-medium text-gray-500 flex items-center">
              <FileText className="h-3 w-3 mr-1" />
              Sources ({message.citations.length})
            </p>
            <div className="space-y-2">
              {message.citations.map((citation, index) => (
                <CitationCard key={`${citation.chunk_id}-${index}`} citation={citation} index={index + 1} />
              ))}
            </div>
          </div>
        )}

        {/* Timestamp */}
        <p className={clsx(
          'text-xs mt-1',
          isUser ? 'text-right text-gray-400' : 'text-gray-400'
        )}>
          {message.timestamp.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit',
          })}
        </p>
      </div>
    </div>
  );
}
