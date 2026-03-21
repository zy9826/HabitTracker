import { defineStore } from 'pinia';
import { fetchPrivacyStatus } from '../api/privacy';
import { PRIVACY_TOKEN_STORAGE_KEY } from '../constants/privacy';

export const useAppStore = defineStore('app', {
  state: () => ({
    privacyUnlocked: Boolean(sessionStorage.getItem(PRIVACY_TOKEN_STORAGE_KEY)),
    privacyToken: sessionStorage.getItem(PRIVACY_TOKEN_STORAGE_KEY) || '',
    hasPrivacyPassword: false,
    selectedDate: new Date().toISOString().slice(0, 10),
  }),
  actions: {
    resetPrivacyState() {
      this.hasPrivacyPassword = false;
      this.setPrivacyToken('');
    },
    setPrivacyUnlocked(value: boolean) {
      this.privacyUnlocked = value;
    },
    setPrivacyToken(token: string) {
      this.privacyToken = token;
      this.privacyUnlocked = Boolean(token);
      if (token) {
        sessionStorage.setItem(PRIVACY_TOKEN_STORAGE_KEY, token);
      } else {
        sessionStorage.removeItem(PRIVACY_TOKEN_STORAGE_KEY);
      }
    },
    async refreshPrivacyStatus() {
      try {
        const status = await fetchPrivacyStatus();
        this.hasPrivacyPassword = status.has_privacy_password;
        this.privacyUnlocked = status.privacy_unlocked && Boolean(this.privacyToken);
        if (!status.privacy_unlocked && this.privacyToken) {
          this.setPrivacyToken('');
        }
      } catch {
        this.resetPrivacyState();
      }
    },
    setSelectedDate(value: string) {
      this.selectedDate = value;
    },
  },
});
