<template>
  <div class="auth-page">
    <section class="auth-card">
      <div class="auth-header">
        <div class="auth-badge">HT</div>
        <h1>开始使用 Habit Tracker</h1>
        <p>先完成注册或登录，再进入你的习惯事项与打卡记录。</p>
      </div>

      <el-tabs v-model="activeTab" stretch>
        <el-tab-pane label="登录" name="login" />
        <el-tab-pane label="注册" name="register" />
      </el-tabs>

      <el-form label-position="top" @submit.prevent>
        <el-form-item label="用户名">
          <el-input v-model="form.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item v-if="activeTab === 'register'" label="邮箱">
          <el-input v-model="form.email" placeholder="可选，用于后续扩展" />
        </el-form-item>
        <el-form-item label="密码">
          <el-input v-model="form.password" type="password" show-password placeholder="请输入密码" />
        </el-form-item>

        <el-alert
          v-if="errorMessage"
          :title="errorMessage"
          type="error"
          show-icon
          style="margin-bottom: 16px;"
        />

        <el-button type="primary" :loading="authStore.loading" style="width: 100%;" @click="handleSubmit">
          {{ activeTab === 'login' ? '登录' : '注册并进入' }}
        </el-button>
      </el-form>
    </section>
  </div>
</template>

<script setup lang="ts">
import type { AxiosError } from 'axios';
import { ElMessage } from 'element-plus';
import { reactive, ref } from 'vue';
import { useRouter } from 'vue-router';
import { useAuthStore } from '../stores/auth';

const router = useRouter();
const authStore = useAuthStore();
const activeTab = ref<'login' | 'register'>('login');
const errorMessage = ref('');
const form = reactive({
  username: '',
  email: '',
  password: '',
});

function getErrorDetail(error: unknown, fallbackMessage: string) {
  const detail = (error as AxiosError<{ detail?: string }>).response?.data?.detail;
  return detail || fallbackMessage;
}

async function handleSubmit() {
  errorMessage.value = '';

  if (!form.username.trim() || !form.password.trim()) {
    errorMessage.value = '请输入用户名和密码';
    return;
  }

  try {
    if (activeTab.value === 'login') {
      await authStore.login({
        username: form.username.trim(),
        password: form.password,
      });
      ElMessage.success('登录成功');
    } else {
      await authStore.register({
        username: form.username.trim(),
        password: form.password,
        email: form.email.trim() || undefined,
      });
      ElMessage.success('注册成功');
    }
    router.push({ name: 'dashboard' });
  } catch (error) {
    errorMessage.value = getErrorDetail(error, '请求失败，请稍后重试');
    console.error(error);
  }
}
</script>

<style scoped>
.auth-page {
  display: grid;
  place-items: center;
  min-height: 100vh;
  padding: 24px;
}

.auth-card {
  width: min(100%, 460px);
  padding: 28px;
  border-radius: 24px;
  background: rgba(255, 255, 255, 0.92);
  box-shadow: 0 20px 60px rgba(33, 52, 88, 0.14);
}

.auth-header {
  margin-bottom: 20px;
  text-align: center;
}

.auth-header h1 {
  margin: 14px 0 8px;
  font-size: 28px;
}

.auth-header p {
  margin: 0;
  color: #6a7a92;
}

.auth-badge {
  display: inline-grid;
  place-items: center;
  width: 56px;
  height: 56px;
  border-radius: 18px;
  background: linear-gradient(135deg, #48c9ff, #7ef0c5);
  color: #08243a;
  font-size: 20px;
  font-weight: 800;
}
</style>
