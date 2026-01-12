'use client';

import { useState } from 'react';
import { FileText, ChevronDown, ChevronUp } from 'lucide-react';
import { Citation } from '@/types';
import clsx from 'clsx';

interface CitationCardProps {
  citation: Citation;
  index: number;
}

export function CitationCard({ citation, index }: CitationCardProps) {
  const [isExpanded, setIsExpanded] = useState(false);

  return (
    <div className="border border-gray-200 rounded-lg overflow-hidden bg-white">
      <button
        onClick={() => setIsExpanded(!isExpanded)}
        className="w-full px-3 py-2 flex items-center justify-between text-left hover:bg-gray-50 transition-colors"
      >
        <div className="flex items-center space-x-2">
          <span className="flex-shrink-0 w-5 h-5 bg-primary-100 text-primary-700 rounded text-xs font-medium flex items-center justify-center">
            {index}
          </span>
          <FileText className="h-4 w-4 text-gray-400" />
          <span className="text-sm font-medium text-gray-700 truncate max-w-xs">
            {citation.document_name}
          </span>
          {citation.page_number && (
            <span className="text-xs text-gray-400">p.{citation.page_number}</span>
          )}
        </div>
        <div className="flex items-center space-x-2">
          <span className="text-xs text-gray-500">
            {(citation.relevance_score * 100).toFixed(0)}% relevant
          </span>
          {isExpanded ? (
            <ChevronUp className="h-4 w-4 text-gray-400" />
          ) : (
            <ChevronDown className="h-4 w-4 text-gray-400" />
          )}
        </div>
      </button>

      {isExpanded && (
        <div className="px-3 py-2 border-t border-gray-100 bg-gray-50">
          <p className="text-xs text-gray-600 leading-relaxed whitespace-pre-wrap">
            {citation.text_excerpt}
          </p>
        </div>
      )}
    </div>
  );
}
