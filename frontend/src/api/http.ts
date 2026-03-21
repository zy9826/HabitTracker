import axios from 'axios';
import { AUTH_TOKEN_STORAGE_KEY } from '../constants/auth';

const fallbackBaseUrl = 'http://localhost:8000/api/v1';

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || fallbackBaseUrl,
  timeout: 10000,
  withCredentials: true,
});

http.interceptors.request.use((config) => {
  const token = localStorage.getItem(AUTH_TOKEN_STORAGE_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});
