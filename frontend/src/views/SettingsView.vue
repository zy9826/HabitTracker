<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">账户与隐私</h1>
        <p class="page-subtitle">在这里设置隐私密码、控制隐私模式，并管理外部程序使用的访问令牌。</p>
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
      <article class="stat-card">
        <div class="stat-label">访问令牌</div>
        <div class="stat-value">{{ accessTokens.length }}</div>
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

    <section class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title" style="font-size: 22px;">外部访问令牌</h2>
          <p class="page-subtitle">用于外部程序通过 Bearer Token 调用接口。令牌只展示一次，请在创建后立即保存。</p>
        </div>
      </div>

      <el-form label-width="140px">
        <el-form-item label="令牌名称">
          <el-input v-model="accessTokenForm.name" maxlength="100" placeholder="例如：obsidian-sync" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="accessTokenForm.note"
            type="textarea"
            :rows="2"
            maxlength="1000"
            show-word-limit
            placeholder="可选备注"
          />
        </el-form-item>
        <el-form-item label="私密事项权限">
          <el-checkbox v-model="accessTokenForm.canAccessPrivateItems">
            允许此令牌访问私密事项
          </el-checkbox>
        </el-form-item>
        <el-form-item>
          <el-button type="primary" :loading="accessTokenSubmitting" @click="handleCreateAccessToken">
            创建访问令牌
          </el-button>
        </el-form-item>
      </el-form>

      <el-alert
        v-if="createdToken"
        title="新令牌仅展示一次，请立即复制保存。"
        type="warning"
        show-icon
        style="margin-bottom: 16px;"
      />

      <div v-if="createdToken" class="token-output">
        <el-input :model-value="createdToken" type="textarea" :rows="3" readonly />
        <div class="token-output-actions">
          <el-button type="primary" plain @click="handleCopyCreatedToken">复制令牌</el-button>
          <el-button @click="createdToken = null">清空展示</el-button>
        </div>
      </div>

      <el-table :data="accessTokenTableData" stripe v-loading="accessTokenLoading">
        <el-table-column prop="name" label="名称" min-width="180" />
        <el-table-column prop="token_prefix" label="前缀" width="180" />
        <el-table-column prop="privateAccessLabel" label="私密权限" width="120" />
        <el-table-column prop="createdAtLabel" label="创建时间" width="190" />
        <el-table-column prop="lastUsedAtLabel" label="最近使用" width="190" />
        <el-table-column prop="noteLabel" label="备注" min-width="180" />
        <el-table-column label="操作" width="120">
          <template #default="{ row }">
            <el-button link type="danger" @click="handleRevokeAccessToken(row.id)">撤销</el-button>
          </template>
        </el-table-column>
      </el-table>
    </section>
  </section>
</template>

<script setup lang="ts">
import type { AxiosError } from 'axios';
import { ElMessage } from 'element-plus';
import { computed, onMounted, reactive, ref } from 'vue';
import { createAccessToken, fetchAccessTokens, revokeAccessToken, type PersonalAccessTokenItem } from '../api/accessTokens';
import { lockPrivacy, unlockPrivacy, updatePrivacyPassword } from '../api/privacy';
import { formatLocalDateTime } from '../utils/datetime';
import { useAppStore } from '../stores/app';
import { useAuthStore } from '../stores/auth';

const appStore = useAppStore();
const authStore = useAuthStore();
const passwordSubmitting = ref(false);
const unlockSubmitting = ref(false);
const accessTokenLoading = ref(false);
const accessTokenSubmitting = ref(false);
const accessTokens = ref<PersonalAccessTokenItem[]>([]);
const createdToken = ref<string | null>(null);
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
});
const unlockForm = reactive({
  password: '',
});
const accessTokenForm = reactive({
  name: '',
  note: '',
  canAccessPrivateItems: false,
});

const accessTokenTableData = computed(() =>
  accessTokens.value.map((item) => ({
    ...item,
    privateAccessLabel: item.can_access_private_items ? '允许' : '禁止',
    createdAtLabel: formatLocalDateTime(item.created_at),
    lastUsedAtLabel: item.last_used_at ? formatLocalDateTime(item.last_used_at) : '-',
    noteLabel: item.note || '-',
  })),
);

function getErrorDetail(error: unknown, fallbackMessage: string) {
  const detail = (error as AxiosError<{ detail?: string }>).response?.data?.detail;
  return detail || fallbackMessage;
}

async function loadAccessTokens() {
  accessTokenLoading.value = true;
  try {
    const response = await fetchAccessTokens();
    accessTokens.value = response.items;
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '访问令牌加载失败'));
    console.error(error);
  } finally {
    accessTokenLoading.value = false;
  }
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

async function handleCreateAccessToken() {
  if (!accessTokenForm.name.trim()) {
    ElMessage.warning('请输入令牌名称');
    return;
  }

  accessTokenSubmitting.value = true;
  try {
    const response = await createAccessToken({
      name: accessTokenForm.name.trim(),
      note: accessTokenForm.note.trim() || undefined,
      can_access_private_items: accessTokenForm.canAccessPrivateItems,
    });
    createdToken.value = response.token;
    accessTokenForm.name = '';
    accessTokenForm.note = '';
    accessTokenForm.canAccessPrivateItems = false;
    await loadAccessTokens();
    ElMessage.success('访问令牌已创建');
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '访问令牌创建失败'));
    console.error(error);
  } finally {
    accessTokenSubmitting.value = false;
  }
}

async function handleRevokeAccessToken(tokenId: number) {
  try {
    await revokeAccessToken(tokenId);
    await loadAccessTokens();
    ElMessage.success('访问令牌已撤销');
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '访问令牌撤销失败'));
    console.error(error);
  }
}

async function handleCopyCreatedToken() {
  if (!createdToken.value) {
    return;
  }

  try {
    await navigator.clipboard.writeText(createdToken.value);
    ElMessage.success('访问令牌已复制');
  } catch (error) {
    ElMessage.error('复制失败，请手动复制');
    console.error(error);
  }
}

onMounted(async () => {
  await appStore.refreshPrivacyStatus();
  await loadAccessTokens();
});
</script>

<style scoped>
.token-output {
  margin-bottom: 16px;
}

.token-output-actions {
  display: flex;
  gap: 12px;
  margin-top: 12px;
}
</style>
