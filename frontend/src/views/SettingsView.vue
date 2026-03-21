<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">账户与隐私</h1>
        <p class="page-subtitle">先把账户设置入口占住，后面我们直接接密码修改和隐私解锁流程。</p>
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
        <div class="stat-label">当前用户</div>
        <div class="stat-value">{{ authStore.currentUser?.username || '匿名' }}</div>
      </article>
    </div>

    <section class="content-section">
      <el-form label-width="120px">
        <el-form-item label="隐私模式">
          <el-switch
            :model-value="appStore.privacyUnlocked"
            inline-prompt
            active-text="开"
            inactive-text="关"
            @change="handlePrivacyChange"
          />
        </el-form-item>
        <el-form-item label="说明">
          <div>这里只是前端骨架状态切换，后端实际会话解锁后续接入 `/privacy/unlock`。</div>
        </el-form-item>
      </el-form>
    </section>
  </section>
</template>

<script setup lang="ts">
import { useAuthStore } from '../stores/auth';
import { useAppStore } from '../stores/app';

const appStore = useAppStore();
const authStore = useAuthStore();

function handlePrivacyChange(value: string | number | boolean) {
  appStore.setPrivacyUnlocked(Boolean(value));
}
</script>
