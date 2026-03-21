import axios from 'axios';
import { AUTH_TOKEN_STORAGE_KEY } from '../constants/auth';
import { PRIVACY_TOKEN_STORAGE_KEY } from '../constants/privacy';

const fallbackBaseUrl = 'http://localhost:8000/api/v1';

export const http = axios.create({
  baseURL: import.meta.env.VITE_API_BASE_URL || fallbackBaseUrl,
  timeout: 10000,
  withCredentials: true,
});

http.interceptors.request.use((config) => {
  const token = localStorage.getItem(AUTH_TOKEN_STORAGE_KEY);
  const privacyToken = sessionStorage.getItem(PRIVACY_TOKEN_STORAGE_KEY);
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  if (privacyToken) {
    config.headers['X-Privacy-Token'] = privacyToken;
  }
  return config;
});
