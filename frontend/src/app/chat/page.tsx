'use client';

import Link from 'next/link';
import { ArrowLeft, FileText } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { ChatInterface } from '@/components/chat/ChatInterface';

export default function ChatPage() {
  return (
    <div className="min-h-screen bg-gray-50 flex flex-col">
      {/* Header */}
      <header className="border-b border-gray-200 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-4">
              <Link href="/">
                <Button variant="ghost" size="sm">
                  <ArrowLeft className="h-4 w-4 mr-2" />
                  Back
                </Button>
              </Link>
              <h1 className="text-xl font-bold text-gray-900">Chat with Documents</h1>
            </div>
            <Link href="/documents">
              <Button variant="secondary">
                <FileText className="h-4 w-4 mr-2" />
                Documents
              </Button>
            </Link>
          </div>
        </div>
      </header>

      {/* Chat Interface */}
      <main className="flex-1 max-w-4xl w-full mx-auto">
        <ChatInterface />
      </main>
    </div>
  );
}
