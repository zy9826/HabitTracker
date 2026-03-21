<template>
  <div class="shell">
    <aside class="shell-sidebar">
      <div class="brand">
        <div class="brand-mark">HT</div>
        <div>
          <div class="brand-title">Habit Tracker</div>
          <div class="brand-subtitle">长期习惯打卡记录</div>
        </div>
      </div>

      <nav class="nav-list">
        <RouterLink
          v-for="item in navItems"
          :key="item.path"
          :to="item.path"
          class="nav-item"
          active-class="nav-item-active"
        >
          <span class="nav-label">{{ item.label }}</span>
          <span class="nav-desc">{{ item.description }}</span>
        </RouterLink>
      </nav>
    </aside>

    <main class="shell-main">
      <header class="topbar">
        <div>
          <div class="topbar-title">习惯追踪工作台</div>
          <div class="topbar-subtitle">围绕事项、打卡、分类、标签和隐私模式进行管理</div>
        </div>
        <div class="topbar-actions">
          <div class="user-chip">
            <strong>{{ authStore.currentUser?.username || '未登录' }}</strong>
          </div>
          <el-button plain @click="handleLogout">退出登录</el-button>
        </div>
      </header>

      <div class="shell-content">
        <RouterView />
      </div>
    </main>
  </div>
</template>

<script setup lang="ts">
import { useRouter } from 'vue-router';
import { useAuthStore } from '../../stores/auth';

const router = useRouter();
const authStore = useAuthStore();

const navItems = [
  {
    path: '/',
    label: '首页',
    description: '查看当日完成情况',
  },
  {
    path: '/calendar',
    label: '日历',
    description: '按日期或事项查看',
  },
  {
    path: '/items',
    label: '事项',
    description: '管理习惯事项与打卡',
  },
  {
    path: '/categories',
    label: '分类',
    description: '维护事项分类',
  },
  {
    path: '/tags',
    label: '标签',
    description: '维护事项标签',
  },
  {
    path: '/settings',
    label: '设置',
    description: '账户与隐私',
  },
];

function handleLogout() {
  authStore.logout();
  router.push({ name: 'login' });
}
</script>

<style scoped>
.shell {
  display: grid;
  grid-template-columns: 280px minmax(0, 1fr);
  min-height: 100vh;
}

.shell-sidebar {
  padding: 28px 18px;
  background: linear-gradient(180deg, #0f1725 0%, #18273d 100%);
  color: #f4f8fd;
}

.brand {
  display: flex;
  align-items: center;
  gap: 12px;
  padding: 8px 10px 22px;
}

.brand-mark {
  display: grid;
  place-items: center;
  width: 44px;
  height: 44px;
  border-radius: 14px;
  background: linear-gradient(135deg, #48c9ff, #7ef0c5);
  color: #08243a;
  font-weight: 800;
}

.brand-title {
  font-size: 18px;
  font-weight: 700;
}

.brand-subtitle {
  margin-top: 4px;
  color: rgba(244, 248, 253, 0.7);
  font-size: 13px;
}

.nav-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.nav-item {
  display: block;
  padding: 14px 16px;
  border-radius: 16px;
  color: rgba(244, 248, 253, 0.86);
  transition: background-color 0.2s ease, transform 0.2s ease;
}

.nav-item:hover,
.nav-item-active {
  background: rgba(255, 255, 255, 0.1);
  transform: translateX(2px);
}

.nav-label {
  display: block;
  font-weight: 700;
}

.nav-desc {
  display: block;
  margin-top: 4px;
  color: rgba(244, 248, 253, 0.66);
  font-size: 12px;
}

.shell-main {
  min-width: 0;
  padding: 20px;
}

.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 20px;
  padding: 18px 22px;
  border-radius: 22px;
  background: rgba(255, 255, 255, 0.82);
  box-shadow: 0 12px 32px rgba(53, 74, 112, 0.08);
}

.topbar-title {
  font-size: 20px;
  font-weight: 700;
}

.topbar-subtitle {
  margin-top: 6px;
  color: #6c7a90;
  font-size: 14px;
}

.topbar-actions {
  display: flex;
  align-items: center;
  gap: 12px;
}

.user-chip {
  padding: 10px 14px;
  border-radius: 999px;
  background: #edf6ff;
  color: #16436c;
}

.shell-content {
  min-width: 0;
}

@media (max-width: 960px) {
  .shell {
    grid-template-columns: 1fr;
  }

  .shell-sidebar {
    padding-bottom: 12px;
  }
}
</style>
