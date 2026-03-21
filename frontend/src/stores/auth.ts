import { defineStore } from 'pinia';
import { fetchCurrentUser, login as loginRequest, register as registerRequest, type AuthUser } from '../api/auth';
import { AUTH_TOKEN_STORAGE_KEY } from '../constants/auth';
import { PRIVACY_TOKEN_STORAGE_KEY } from '../constants/privacy';
import { useAppStore } from './app';

interface Credentials {
  username: string;
  password: string;
  email?: string;
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: localStorage.getItem(AUTH_TOKEN_STORAGE_KEY) || '',
    currentUser: null as AuthUser | null,
    loading: false,
  }),
  getters: {
    isAuthenticated: (state) => Boolean(state.token),
  },
  actions: {
    clearPrivacySession() {
      sessionStorage.removeItem(PRIVACY_TOKEN_STORAGE_KEY);
    },
    resetPrivacyStore() {
      const appStore = useAppStore();
      appStore.resetPrivacyState();
    },
    setToken(token: string) {
      this.token = token;
      if (token) {
        localStorage.setItem(AUTH_TOKEN_STORAGE_KEY, token);
      } else {
        localStorage.removeItem(AUTH_TOKEN_STORAGE_KEY);
      }
    },
    async initialize() {
      if (!this.token) {
        return;
      }

      try {
        this.currentUser = await fetchCurrentUser();
      } catch {
        this.logout();
      }
    },
    async login(credentials: Credentials) {
      this.loading = true;
      try {
        this.clearPrivacySession();
        this.resetPrivacyStore();
        const response = await loginRequest(credentials.username, credentials.password);
        this.setToken(response.access_token);
        this.currentUser = response.user;
        await useAppStore().refreshPrivacyStatus();
      } finally {
        this.loading = false;
      }
    },
    async register(credentials: Credentials) {
      this.loading = true;
      try {
        this.clearPrivacySession();
        this.resetPrivacyStore();
        const response = await registerRequest(
          credentials.username,
          credentials.password,
          credentials.email,
        );
        this.setToken(response.access_token);
        this.currentUser = response.user;
        await useAppStore().refreshPrivacyStatus();
      } finally {
        this.loading = false;
      }
    },
    logout() {
      this.clearPrivacySession();
      this.resetPrivacyStore();
      this.setToken('');
      this.currentUser = null;
    },
  },
});
