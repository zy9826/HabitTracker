<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">账户与隐私</h1>
        <p class="page-subtitle">在这里设置隐私密码，并控制本次登录会话的隐私模式解锁状态。</p>
      </div>
    </div>

    <div class="card-grid">
      <article class="stat-card">
        <div class="stat-label">登录状态</div>
        <div class="stat-value">{{ authStore.currentUser ? '已登录' : '未登录' }}</div>
      </article>
      <article class="stat-card">
        <div class="stat-label">隐私模式</div>
        <div class="stat-value">{{ appStore.privacyUnlocked ? '已解锁' : '未解锁' }}</div>
      </article>
      <article class="stat-card">
        <div class="stat-label">隐私密码</div>
        <div class="stat-value">{{ appStore.hasPrivacyPassword ? '已设置' : '未设置' }}</div>
      </article>
    </div>

    <section class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title" style="font-size: 22px;">隐私密码</h2>
          <p class="page-subtitle">首次设置无需输入旧密码；后续修改时需要先校验旧隐私密码。</p>
        </div>
      </div>

      <el-form label-width="140px">
        <el-form-item v-if="appStore.hasPrivacyPassword" label="旧隐私密码">
          <el-input v-model="passwordForm.oldPassword" type="password" show-password />
        </el-form-item>
        <el-form-item label="新隐私密码">
          <el-input v-model="passwordForm.newPassword" type="password" show-password />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="passwordSubmitting" @click="handleSavePrivacyPassword">
            保存隐私密码
          </el-button>
        </el-form-item>
      </el-form>
    </section>

    <section class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title" style="font-size: 22px;">隐私模式</h2>
          <p class="page-subtitle">解锁后，本次登录会话内可以查看和操作私密事项；登出后需要重新解锁。</p>
        </div>
      </div>

      <el-form label-width="140px">
        <el-form-item label="当前状态">
          <el-tag :type="appStore.privacyUnlocked ? 'success' : 'info'">
            {{ appStore.privacyUnlocked ? '已解锁' : '未解锁' }}
          </el-tag>
        </el-form-item>
        <el-form-item v-if="!appStore.privacyUnlocked" label="隐私密码">
          <el-input v-model="unlockForm.password" type="password" show-password />
        </el-form-item>
        <el-form-item>
          <el-button
            v-if="!appStore.privacyUnlocked"
            type="primary"
            :loading="unlockSubmitting"
            @click="handleUnlockPrivacy"
          >
            解锁隐私模式
          </el-button>
          <el-button v-else plain @click="handleLockPrivacy">锁定隐私模式</el-button>
        </el-form-item>
      </el-form>
    </section>
  </section>
</template>

<script setup lang="ts">
import type { AxiosError } from 'axios';
import { ElMessage } from 'element-plus';
import { onMounted, reactive, ref } from 'vue';
import { lockPrivacy, unlockPrivacy, updatePrivacyPassword } from '../api/privacy';
import { useAppStore } from '../stores/app';
import { useAuthStore } from '../stores/auth';

const appStore = useAppStore();
const authStore = useAuthStore();
const passwordSubmitting = ref(false);
const unlockSubmitting = ref(false);
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
});
const unlockForm = reactive({
  password: '',
});

function getErrorDetail(error: unknown, fallbackMessage: string) {
  const detail = (error as AxiosError<{ detail?: string }>).response?.data?.detail;
  return detail || fallbackMessage;
}

async function handleSavePrivacyPassword() {
  if (!passwordForm.newPassword.trim()) {
    ElMessage.warning('请输入新的隐私密码');
    return;
  }

  passwordSubmitting.value = true;
  try {
    await updatePrivacyPassword(
      passwordForm.oldPassword.trim() || undefined,
      passwordForm.newPassword.trim(),
    );
    passwordForm.oldPassword = '';
    passwordForm.newPassword = '';
    await appStore.refreshPrivacyStatus();
    ElMessage.success('隐私密码已保存');
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '保存失败，请检查输入后重试'));
    console.error(error);
  } finally {
    passwordSubmitting.value = false;
  }
}

async function handleUnlockPrivacy() {
  if (!unlockForm.password.trim()) {
    ElMessage.warning('请输入隐私密码');
    return;
  }

  unlockSubmitting.value = true;
  try {
    const response = await unlockPrivacy(unlockForm.password.trim());
    appStore.setPrivacyToken(response.privacy_token);
    await appStore.refreshPrivacyStatus();
    unlockForm.password = '';
    ElMessage.success('隐私模式已解锁');
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '解锁失败，请确认隐私密码是否正确'));
    console.error(error);
  } finally {
    unlockSubmitting.value = false;
  }
}

async function handleLockPrivacy() {
  try {
    await lockPrivacy();
  } finally {
    appStore.setPrivacyToken('');
    await appStore.refreshPrivacyStatus();
    ElMessage.success('隐私模式已锁定');
  }
}

onMounted(async () => {
  await appStore.refreshPrivacyStatus();
});
</script>
