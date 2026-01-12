'use client';

import { useState } from 'react';
import { FileText, Trash2, Clock, CheckCircle, AlertCircle, Loader } from 'lucide-react';
import { useDocuments, useDeleteDocument } from '@/lib/hooks/useDocuments';
import { Button } from '../ui/Button';
import { Card, CardContent } from '../ui/Card';
import { LoadingSpinner } from '../ui/LoadingSpinner';
import { Document } from '@/types';

function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

function formatDate(dateString: string): string {
  return new Date(dateString).toLocaleDateString('en-US', {
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

function StatusBadge({ status }: { status: Document['status'] }) {
  const config = {
    pending: { icon: Clock, color: 'text-yellow-600 bg-yellow-50', label: 'Pending' },
    processing: { icon: Loader, color: 'text-blue-600 bg-blue-50', label: 'Processing' },
    completed: { icon: CheckCircle, color: 'text-green-600 bg-green-50', label: 'Completed' },
    failed: { icon: AlertCircle, color: 'text-red-600 bg-red-50', label: 'Failed' },
  };

  const { icon: Icon, color, label } = config[status];

  return (
    <span className={`inline-flex items-center px-2 py-1 rounded-full text-xs font-medium ${color}`}>
      <Icon className={`h-3 w-3 mr-1 ${status === 'processing' ? 'animate-spin' : ''}`} />
      {label}
    </span>
  );
}

function DocumentCard({ document, onDelete }: { document: Document; onDelete: () => void }) {
  const [isDeleting, setIsDeleting] = useState(false);

  const handleDelete = async () => {
    if (!confirm('Are you sure you want to delete this document?')) return;
    setIsDeleting(true);
    await onDelete();
    setIsDeleting(false);
  };

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-4">
        <div className="flex items-start justify-between">
          <div className="flex items-start space-x-3">
            <div className="p-2 bg-gray-100 rounded-lg">
              <FileText className="h-6 w-6 text-gray-600" />
            </div>
            <div>
              <h3 className="font-medium text-gray-900 truncate max-w-xs">
                {document.filename}
              </h3>
              <div className="flex items-center space-x-2 mt-1 text-xs text-gray-500">
                <span>{document.file_type.toUpperCase()}</span>
                <span>-</span>
                <span>{formatFileSize(document.file_size)}</span>
                {document.chunk_count > 0 && (
                  <>
                    <span>-</span>
                    <span>{document.chunk_count} chunks</span>
                  </>
                )}
              </div>
              <p className="text-xs text-gray-400 mt-1">
                Uploaded {formatDate(document.created_at)}
              </p>
              {document.error_message && (
                <p className="text-xs text-red-500 mt-1">{document.error_message}</p>
              )}
            </div>
          </div>

          <div className="flex items-center space-x-2">
            <StatusBadge status={document.status} />
            <Button
              variant="ghost"
              size="sm"
              onClick={handleDelete}
              disabled={isDeleting}
              className="text-red-600 hover:text-red-700 hover:bg-red-50"
            >
              {isDeleting ? (
                <LoadingSpinner size="sm" />
              ) : (
                <Trash2 className="h-4 w-4" />
              )}
            </Button>
          </div>
        </div>
      </CardContent>
    </Card>
  );
}

export function DocumentList() {
  const [page, setPage] = useState(1);
  const { data, isLoading, error, refetch } = useDocuments(page, 10);
  const deleteMutation = useDeleteDocument();

  if (isLoading) {
    return (
      <div className="flex justify-center py-8">
        <LoadingSpinner size="lg" />
      </div>
    );
  }

  if (error) {
    return (
      <div className="text-center py-8">
        <AlertCircle className="mx-auto h-12 w-12 text-red-400" />
        <p className="mt-2 text-sm text-red-600">Failed to load documents</p>
        <Button variant="secondary" size="sm" onClick={() => refetch()} className="mt-4">
          Retry
        </Button>
      </div>
    );
  }

  if (!data || data.items.length === 0) {
    return (
      <div className="text-center py-8">
        <FileText className="mx-auto h-12 w-12 text-gray-400" />
        <p className="mt-2 text-sm text-gray-500">No documents uploaded yet</p>
        <p className="text-xs text-gray-400">Upload your first document to get started</p>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      <div className="space-y-3">
        {data.items.map((document) => (
          <DocumentCard
            key={document.id}
            document={document}
            onDelete={() => deleteMutation.mutateAsync(document.id)}
          />
        ))}
      </div>

      {data.total > 10 && (
        <div className="flex justify-between items-center pt-4">
          <p className="text-sm text-gray-500">
            Showing {(page - 1) * 10 + 1}-{Math.min(page * 10, data.total)} of {data.total}
          </p>
          <div className="space-x-2">
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setPage((p) => Math.max(1, p - 1))}
              disabled={page === 1}
            >
              Previous
            </Button>
            <Button
              variant="secondary"
              size="sm"
              onClick={() => setPage((p) => p + 1)}
              disabled={!data.has_more}
            >
              Next
            </Button>
          </div>
        </div>
      )}
    </div>
  );
}
