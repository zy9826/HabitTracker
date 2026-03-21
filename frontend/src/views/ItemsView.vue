<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">事项管理</h1>
        <p class="page-subtitle">事项、打卡、历史记录都已经接到真实后端。</p>
      </div>
      <el-button type="primary" @click="dialogVisible = true">新建事项</el-button>
    </div>

    <section class="content-section">
      <el-form :inline="true">
        <el-form-item label="关键词">
          <el-input v-model="filters.keyword" placeholder="搜索事项名称" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="filters.category" placeholder="输入分类名称筛选" clearable />
        </el-form-item>
      </el-form>

      <el-alert
        v-if="errorMessage"
        :title="errorMessage"
        type="error"
        show-icon
        style="margin-top: 16px;"
      />

      <el-table :data="filteredItems" stripe style="margin-top: 20px;">
        <el-table-column prop="name" label="事项" min-width="180" />
        <el-table-column prop="category_name" label="分类" width="140" />
        <el-table-column prop="description" label="描述" min-width="260" />
        <el-table-column prop="status" label="状态" width="120" />
        <el-table-column prop="privacy" label="隐私" width="120" />
        <el-table-column prop="created_at" label="创建时间" width="200" />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openCheckinDialog(row)">打卡</el-button>
            <el-button link @click="openHistoryDrawer(row)">历史</el-button>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" title="新建事项" width="520px">
      <el-form label-width="96px">
        <el-form-item label="名称">
          <el-input v-model="createForm.name" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="createForm.category_name" maxlength="50" />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="createForm.color" />
        </el-form-item>
        <el-form-item label="私密">
          <el-switch v-model="createForm.is_private" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="createForm.description"
            type="textarea"
            :rows="3"
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleCreateItem">保存</el-button>
      </template>
    </el-dialog>

    <el-dialog v-model="checkinDialogVisible" title="新增打卡" width="520px">
      <el-form label-width="96px">
        <el-form-item label="事项">
          <el-input :model-value="selectedItem?.name || ''" disabled />
        </el-form-item>
        <el-form-item label="打卡时间">
          <el-date-picker
            v-model="checkinForm.checkin_at"
            type="datetime"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item label="次数">
          <el-input-number v-model="checkinForm.count_value" :min="1" :controls="true" />
        </el-form-item>
        <el-form-item label="时长">
          <el-input-number v-model="checkinForm.duration_minutes" :min="1" :controls="true" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input v-model="checkinForm.note" type="textarea" :rows="3" maxlength="1000" show-word-limit />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="checkinDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="checkinSubmitting" @click="handleCreateCheckin">保存打卡</el-button>
      </template>
    </el-dialog>

    <el-drawer v-model="historyDrawerVisible" size="720px" direction="rtl">
      <template #header>
        <div>
          <strong>{{ selectedItem?.name || '事项记录' }}</strong>
          <div style="margin-top: 6px; color: #6c7a90;">查看并管理该事项的历史打卡记录</div>
        </div>
      </template>

      <el-alert
        v-if="historyErrorMessage"
        :title="historyErrorMessage"
        type="error"
        show-icon
        style="margin-bottom: 16px;"
      />

      <el-empty v-if="!historyLoading && historyItemsDisplay.length === 0" description="暂无打卡记录" />

      <el-table v-else :data="historyItemsDisplay" stripe v-loading="historyLoading">
        <el-table-column prop="checkin_at" label="打卡时间" width="190" />
        <el-table-column prop="duration_minutes" label="时长" width="100" />
        <el-table-column prop="count_value" label="次数" width="100" />
        <el-table-column prop="note" label="备注" min-width="180" />
        <el-table-column label="操作" width="100">
          <template #default="{ row }">
            <el-button link type="danger" @click="handleDeleteCheckin(row.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </el-drawer>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from 'element-plus';
import { computed, onMounted, reactive, ref } from 'vue';
import { createCheckin, deleteCheckin, fetchCheckins, type CheckinItem } from '../api/checkins';
import { createItem, fetchItems, type ItemSummary } from '../api/items';
import { useAppStore } from '../stores/app';

const appStore = useAppStore();
const filters = reactive({
  keyword: '',
  category: '',
});

const items = ref<ItemSummary[]>([]);
const historyItems = ref<CheckinItem[]>([]);
const dialogVisible = ref(false);
const checkinDialogVisible = ref(false);
const historyDrawerVisible = ref(false);
const submitting = ref(false);
const checkinSubmitting = ref(false);
const historyLoading = ref(false);
const errorMessage = ref('');
const historyErrorMessage = ref('');
const selectedItem = ref<ItemSummary | null>(null);

const createForm = reactive({
  name: '',
  description: '',
  category_name: '',
  color: '#48c9ff',
  is_private: false,
});

const checkinForm = reactive({
  checkin_at: '',
  count_value: undefined as number | undefined,
  duration_minutes: undefined as number | undefined,
  note: '',
});

const filteredItems = computed(() =>
  items.value
    .filter((item) => {
      const keywordMatched = !filters.keyword || item.name.includes(filters.keyword);
      const categoryMatched = !filters.category || (item.category_name || '').includes(filters.category);
      return keywordMatched && categoryMatched;
    })
    .map((item) => ({
      ...item,
      privacy: item.is_private ? '私密' : '公开',
      created_at: new Date(item.created_at).toLocaleString('zh-CN'),
    })),
);

const historyItemsDisplay = computed(() =>
  historyItems.value.map((item) => ({
    ...item,
    checkin_at: new Date(item.checkin_at).toLocaleString('zh-CN'),
    duration_minutes: item.duration_minutes ?? '-',
    count_value: item.count_value ?? '-',
    note: item.note || '-',
  })),
);

async function loadItems() {
  errorMessage.value = '';
  try {
    const response = await fetchItems();
    items.value = response.items;
  } catch (error) {
    errorMessage.value = '事项加载失败，请先确认后端服务已经启动。';
    console.error(error);
  }
}

async function handleCreateItem() {
  if (!createForm.name.trim()) {
    ElMessage.warning('请先输入事项名称');
    return;
  }

  submitting.value = true;
  try {
    await createItem({
      name: createForm.name.trim(),
      description: createForm.description.trim() || undefined,
      category_name: createForm.category_name.trim() || undefined,
      color: createForm.color,
      is_private: createForm.is_private,
    });
    ElMessage.success('事项已创建');
    dialogVisible.value = false;
    createForm.name = '';
    createForm.description = '';
    createForm.category_name = '';
    createForm.color = '#48c9ff';
    createForm.is_private = false;
    await loadItems();
  } catch (error) {
    ElMessage.error('创建失败，请检查登录状态或后端服务');
    console.error(error);
  } finally {
    submitting.value = false;
  }
}

function openCheckinDialog(item: ItemSummary) {
  selectedItem.value = item;
  checkinForm.checkin_at = new Date().toISOString().slice(0, 19);
  checkinForm.count_value = undefined;
  checkinForm.duration_minutes = undefined;
  checkinForm.note = '';
  checkinDialogVisible.value = true;
}

async function openHistoryDrawer(item: ItemSummary) {
  selectedItem.value = item;
  historyDrawerVisible.value = true;
  historyLoading.value = true;
  historyErrorMessage.value = '';
  try {
    const response = await fetchCheckins(item.id);
    historyItems.value = response.items;
  } catch (error) {
    historyItems.value = [];
    historyErrorMessage.value = '打卡历史加载失败，请检查后端服务。';
    console.error(error);
  } finally {
    historyLoading.value = false;
  }
}

async function handleCreateCheckin() {
  if (!selectedItem.value) {
    return;
  }

  if (!checkinForm.checkin_at) {
    ElMessage.warning('请先选择打卡时间');
    return;
  }

  checkinSubmitting.value = true;
  try {
    await createCheckin({
      item_id: selectedItem.value.id,
      checkin_at: new Date(checkinForm.checkin_at).toISOString(),
      count_value: checkinForm.count_value,
      duration_minutes: checkinForm.duration_minutes,
      note: checkinForm.note.trim() || undefined,
    });
    ElMessage.success('打卡已保存');
    appStore.setSelectedDate(new Date(checkinForm.checkin_at).toISOString().slice(0, 10));
    checkinDialogVisible.value = false;
    if (historyDrawerVisible.value && selectedItem.value) {
      await openHistoryDrawer(selectedItem.value);
    }
  } catch (error) {
    ElMessage.error('打卡失败，请检查后端服务');
    console.error(error);
  } finally {
    checkinSubmitting.value = false;
  }
}

async function handleDeleteCheckin(checkinId: number) {
  if (!selectedItem.value) {
    return;
  }

  try {
    await deleteCheckin(checkinId);
    ElMessage.success('记录已删除');
    await openHistoryDrawer(selectedItem.value);
  } catch (error) {
    ElMessage.error('删除失败，请稍后重试');
    console.error(error);
  }
}

onMounted(async () => {
  await loadItems();
});
</script>
