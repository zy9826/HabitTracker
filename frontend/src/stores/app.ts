import { defineStore } from 'pinia';

export const useAppStore = defineStore('app', {
  state: () => ({
    privacyUnlocked: false,
    selectedDate: new Date().toISOString().slice(0, 10),
  }),
  actions: {
    setPrivacyUnlocked(value: boolean) {
      this.privacyUnlocked = value;
    },
    setSelectedDate(value: string) {
      this.selectedDate = value;
    },
  },
});

