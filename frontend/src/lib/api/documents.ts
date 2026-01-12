import apiClient from './client';
import { Document, DocumentListResponse } from '@/types';

// export async function uploadDocument(file: File): Promise<Document> {
//   const formData = new FormData();
//   formData.append('file', file);

//   const response = await apiClient.post<Document>('/documents/upload', formData, {
//     headers: {
//       'Content-Type': 'multipart/form-data',
//     },
//   });

//   return response.data;
// }

export async function uploadDocument(file: File): Promise<Document> {
  const formData = new FormData();
  formData.append('file', file);

  // Remove the manual Content-Type header
  const response = await apiClient.post<Document>('/documents/upload', formData);

  return response.data;
}


export async function listDocuments(
  page: number = 1,
  limit: number = 10
): Promise<DocumentListResponse> {
  const response = await apiClient.get<DocumentListResponse>('/documents', {
    params: { page, limit },
  });

  return response.data;
}

export async function getDocument(id: string): Promise<Document> {
  const response = await apiClient.get<Document>(`/documents/${id}`);
  return response.data;
}

export async function deleteDocument(id: string): Promise<void> {
  await apiClient.delete(`/documents/${id}`);
}
