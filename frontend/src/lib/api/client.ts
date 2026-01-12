import axios, { AxiosError, AxiosInstance } from 'axios';
import { ApiError } from '@/types';

const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || '';

export const apiClient: AxiosInstance = axios.create({
  baseURL: `${API_BASE_URL}/api/v1`,
  // headers: {
  //   'Content-Type': 'application/json',
  // },
});

// Error interceptor
apiClient.interceptors.response.use(
  (response) => response,
  (error: AxiosError<ApiError>) => {
    if (error.response?.data?.error) {
      const apiError = error.response.data.error;
      throw new Error(apiError.message);
    }
    throw error;
  }
);

export default apiClient;
