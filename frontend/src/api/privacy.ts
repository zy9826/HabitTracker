import { http } from './http';

interface PrivacyStatusResponse {
  privacy_unlocked: boolean;
  has_privacy_password: boolean;
}

interface PrivacyUnlockResponse {
  privacy_unlocked: boolean;
  privacy_token: string;
}

export async function fetchPrivacyStatus() {
  const { data } = await http.get<PrivacyStatusResponse>('/privacy/status');
  return data;
}

export async function updatePrivacyPassword(oldPrivacyPassword: string | undefined, newPrivacyPassword: string) {
  await http.put('/users/me/privacy-password', {
    old_privacy_password: oldPrivacyPassword || undefined,
    new_privacy_password: newPrivacyPassword,
  });
}

export async function unlockPrivacy(privacyPassword: string) {
  const { data } = await http.post<PrivacyUnlockResponse>('/privacy/unlock', {
    privacy_password: privacyPassword,
  });
  return data;
}

export async function lockPrivacy() {
  await http.post('/privacy/lock');
}
