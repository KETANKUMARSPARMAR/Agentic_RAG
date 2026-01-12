'use client';

import Link from 'next/link';
import { FileText, MessageSquare, Upload, Search } from 'lucide-react';
import { Button } from '@/components/ui/Button';
import { Card, CardContent } from '@/components/ui/Card';

export default function HomePage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-50 to-white">
      {/* Header */}
      <header className="border-b border-gray-200 bg-white">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-4">
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <div className="w-10 h-10 bg-primary-600 rounded-lg flex items-center justify-center">
                <Search className="h-6 w-6 text-white" />
              </div>
              <h1 className="text-xl font-bold text-gray-900">Agentic RAG Q&A</h1>
            </div>
            <nav className="flex items-center space-x-4">
              <Link href="/documents">
                <Button variant="ghost">Documents</Button>
              </Link>
              <Link href="/chat">
                <Button>Start Chat</Button>
              </Link>
            </nav>
          </div>
        </div>
      </header>

      {/* Hero */}
      <main className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <div className="text-center mb-16">
          <h2 className="text-4xl font-bold text-gray-900 mb-4">
            Intelligent Document Q&A
          </h2>
          <p className="text-lg text-gray-600 max-w-2xl mx-auto">
            Upload your documents and ask questions. Our AI-powered system will find
            relevant information and provide accurate answers with citations.
          </p>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-3 gap-8 mb-16">
          <Card>
            <CardContent className="p-6 text-center">
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                <Upload className="h-6 w-6 text-primary-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Upload Documents
              </h3>
              <p className="text-sm text-gray-600">
                Support for PDF, TXT, and DOCX files. Documents are automatically
                processed and indexed for search.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6 text-center">
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                <Search className="h-6 w-6 text-primary-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Intelligent Search
              </h3>
              <p className="text-sm text-gray-600">
                Advanced semantic search finds relevant content across all your
                documents using AI embeddings.
              </p>
            </CardContent>
          </Card>

          <Card>
            <CardContent className="p-6 text-center">
              <div className="w-12 h-12 bg-primary-100 rounded-lg flex items-center justify-center mx-auto mb-4">
                <MessageSquare className="h-6 w-6 text-primary-600" />
              </div>
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Get Answers
              </h3>
              <p className="text-sm text-gray-600">
                Ask natural language questions and receive comprehensive answers
                with source citations.
              </p>
            </CardContent>
          </Card>
        </div>

        {/* CTA */}
        <div className="text-center">
          <div className="inline-flex space-x-4">
            <Link href="/documents">
              <Button variant="secondary" size="lg">
                <FileText className="h-5 w-5 mr-2" />
                Manage Documents
              </Button>
            </Link>
            <Link href="/chat">
              <Button size="lg">
                <MessageSquare className="h-5 w-5 mr-2" />
                Start Asking Questions
              </Button>
            </Link>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="border-t border-gray-200 bg-white mt-16">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-6">
          <p className="text-center text-sm text-gray-500">
            Powered by LangGraph, QDrant, and Ollama
          </p>
        </div>
      </footer>
    </div>
  );
}
