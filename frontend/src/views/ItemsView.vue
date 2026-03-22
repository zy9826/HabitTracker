<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">事项管理</h1>
        <p class="page-subtitle">支持事项新增、编辑、归档、恢复、打卡和历史记录管理。</p>
      </div>
      <el-button type="primary" @click="openCreateDialog">新建事项</el-button>
    </div>

    <section class="content-section">
      <el-form :inline="true">
        <el-form-item label="关键词">
          <el-input v-model="filters.keyword" placeholder="搜索事项名称" clearable />
        </el-form-item>
        <el-form-item label="分类">
          <el-input v-model="filters.category" placeholder="输入分类名称筛选" clearable />
        </el-form-item>
        <el-form-item label="状态">
          <el-select v-model="filters.status" clearable placeholder="全部状态" style="width: 160px;">
            <el-option label="活跃" value="active" />
            <el-option label="已归档" value="archived" />
          </el-select>
        </el-form-item>
      </el-form>

      <el-alert
        v-if="!appStore.privacyUnlocked && appStore.hasPrivacyPassword"
        title="当前隐私模式处于锁定状态，私密事项不会显示。"
        type="info"
        show-icon
        style="margin-top: 16px;"
      />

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
        <el-table-column prop="tagDisplay" label="标签" min-width="180" />
        <el-table-column prop="description" label="描述" min-width="240" />
        <el-table-column prop="statusLabel" label="状态" width="120" />
        <el-table-column prop="privacyLabel" label="隐私" width="120" />
        <el-table-column prop="createdAtLabel" label="创建时间" width="200" />
        <el-table-column label="操作" width="260" fixed="right">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEditDialog(row.raw)">编辑</el-button>
            <el-button v-if="row.raw.status === 'active'" link type="primary" @click="openCheckinDialog(row.raw)">
              打卡
            </el-button>
            <el-button link @click="openHistoryDrawer(row.raw)">历史</el-button>
            <el-button
              v-if="row.raw.status === 'active'"
              link
              type="warning"
              @click="handleArchive(row.raw)"
            >
              归档
            </el-button>
            <el-button
              v-else
              link
              type="success"
              @click="handleActivate(row.raw)"
            >
              恢复
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" :title="dialogMode === 'create' ? '新建事项' : '编辑事项'" width="520px">
      <el-form label-width="96px">
        <el-form-item label="名称">
          <el-input v-model="itemForm.name" maxlength="100" show-word-limit />
        </el-form-item>
        <el-form-item label="分类">
          <el-select v-model="itemForm.category_id" clearable placeholder="请选择分类" style="width: 100%;">
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="标签">
          <el-select
            v-model="itemForm.tag_ids"
            multiple
            clearable
            collapse-tags
            collapse-tags-tooltip
            placeholder="请选择标签"
            style="width: 100%;"
          >
            <el-option v-for="tag in tags" :key="tag.id" :label="tag.name" :value="tag.id" />
          </el-select>
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="itemForm.color" />
        </el-form-item>
        <el-form-item label="私密">
          <el-switch v-model="itemForm.is_private" />
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="itemForm.description"
            type="textarea"
            :rows="3"
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmitItem">
          {{ dialogMode === 'create' ? '保存' : '更新' }}
        </el-button>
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
          <div style="margin-top: 6px; color: #6c7a90;">查看并管理该事项的历史打卡记录。</div>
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
        <el-table-column prop="checkinAtLabel" label="打卡时间" width="190" />
        <el-table-column prop="durationLabel" label="时长" width="100" />
        <el-table-column prop="countLabel" label="次数" width="100" />
        <el-table-column prop="noteLabel" label="备注" min-width="180" />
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
import type { AxiosError } from 'axios';
import { ElMessage, ElNotification } from 'element-plus';
import { computed, onMounted, reactive, ref, watch } from 'vue';
import { fetchCategories, type CategoryItem } from '../api/categories';
import { createCheckin, deleteCheckin, fetchCheckins, type CheckinItem } from '../api/checkins';
import {
  activateItem,
  archiveItem,
  createItem,
  fetchItems,
  type ItemSummary,
  updateItem,
} from '../api/items';
import { fetchTags, type TagItem } from '../api/tags';
import { useAppStore } from '../stores/app';
import { formatDateTimeInputValue, formatLocalDateTime, toApiDateTime } from '../utils/datetime';

type DialogMode = 'create' | 'edit';

const appStore = useAppStore();
const filters = reactive({
  keyword: '',
  category: '',
  status: '',
});

const items = ref<ItemSummary[]>([]);
const categories = ref<CategoryItem[]>([]);
const tags = ref<TagItem[]>([]);
const historyItems = ref<CheckinItem[]>([]);
const dialogVisible = ref(false);
const dialogMode = ref<DialogMode>('create');
const checkinDialogVisible = ref(false);
const historyDrawerVisible = ref(false);
const submitting = ref(false);
const checkinSubmitting = ref(false);
const historyLoading = ref(false);
const errorMessage = ref('');
const historyErrorMessage = ref('');
const selectedItem = ref<ItemSummary | null>(null);
const editingItem = ref<ItemSummary | null>(null);

const itemForm = reactive({
  name: '',
  description: '',
  category_id: undefined as number | undefined,
  tag_ids: [] as number[],
  color: '#48c9ff',
  is_private: false,
});

const checkinForm = reactive({
  checkin_at: '',
  count_value: undefined as number | undefined,
  duration_minutes: undefined as number | undefined,
  note: '',
});

function getErrorDetail(error: unknown, fallbackMessage: string) {
  const detail = (error as AxiosError<{ detail?: string }>).response?.data?.detail;
  return detail || fallbackMessage;
}

function showTopRightSuccess(message: string) {
  ElNotification({
    type: 'success',
    title: '操作成功',
    message,
    position: 'top-right',
    duration: 2200,
    showClose: false,
  });
}

const filteredItems = computed(() =>
  items.value
    .filter((item) => {
      const keywordMatched = !filters.keyword || item.name.includes(filters.keyword);
      const categoryMatched = !filters.category || (item.category_name || '').includes(filters.category);
      const statusMatched = !filters.status || item.status === filters.status;
      return keywordMatched && categoryMatched && statusMatched;
    })
    .map((item) => ({
      raw: item,
      ...item,
      privacyLabel: item.is_private ? '私密' : '公开',
      statusLabel: item.status === 'archived' ? '已归档' : '活跃',
      tagDisplay: item.tag_names.length ? item.tag_names.join('、') : '-',
      description: item.description || '-',
      category_name: item.category_name || '-',
      createdAtLabel: formatLocalDateTime(item.created_at),
    })),
);

const historyItemsDisplay = computed(() =>
  historyItems.value.map((item) => ({
    ...item,
    checkinAtLabel: formatLocalDateTime(item.checkin_at),
    durationLabel: item.duration_minutes ?? '-',
    countLabel: item.count_value ?? '-',
    noteLabel: item.note || '-',
  })),
);

function resetItemForm() {
  itemForm.name = '';
  itemForm.description = '';
  itemForm.category_id = undefined;
  itemForm.tag_ids = [];
  itemForm.color = '#48c9ff';
  itemForm.is_private = false;
}

async function loadItems() {
  errorMessage.value = '';
  try {
    const response = await fetchItems();
    items.value = response.items;
  } catch (error) {
    errorMessage.value = getErrorDetail(error, '事项加载失败，请确认后端服务已经启动。');
    console.error(error);
  }
}

async function loadItemRelations() {
  try {
    const [categoryResponse, tagResponse] = await Promise.all([fetchCategories(), fetchTags()]);
    categories.value = categoryResponse.items;
    tags.value = tagResponse.items;
  } catch (error) {
    console.error(error);
  }
}

function openCreateDialog() {
  dialogMode.value = 'create';
  editingItem.value = null;
  resetItemForm();
  dialogVisible.value = true;
}

function openEditDialog(item: ItemSummary) {
  dialogMode.value = 'edit';
  editingItem.value = item;
  itemForm.name = item.name;
  itemForm.description = item.description || '';
  itemForm.category_id = item.category_id || undefined;
  itemForm.tag_ids = [...item.tag_ids];
  itemForm.color = item.color;
  itemForm.is_private = item.is_private;
  dialogVisible.value = true;
}

async function handleSubmitItem() {
  if (!itemForm.name.trim()) {
    ElMessage.warning('请先输入事项名称');
    return;
  }

  submitting.value = true;
  try {
    const payload = {
      name: itemForm.name.trim(),
      description: itemForm.description.trim() || undefined,
      category_id: itemForm.category_id,
      tag_ids: itemForm.tag_ids,
      color: itemForm.color,
      is_private: itemForm.is_private,
    };

    if (dialogMode.value === 'create') {
      await createItem(payload);
      ElMessage.success('事项已创建');
    } else if (editingItem.value) {
      await updateItem(editingItem.value.id, payload);
      ElMessage.success('事项已更新');
    }

    dialogVisible.value = false;
    resetItemForm();
    await loadItems();
  } catch (error) {
    ElMessage.error(
      getErrorDetail(
        error,
        dialogMode.value === 'create' ? '创建失败，请稍后重试' : '更新失败，请稍后重试',
      ),
    );
    console.error(error);
  } finally {
    submitting.value = false;
  }
}

async function handleArchive(item: ItemSummary) {
  try {
    await archiveItem(item.id);
    showTopRightSuccess('事项已归档');
    await loadItems();
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '归档失败，请稍后重试'));
    console.error(error);
  }
}

async function handleActivate(item: ItemSummary) {
  try {
    await activateItem(item.id);
    showTopRightSuccess('事项已恢复');
    await loadItems();
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '恢复失败，请稍后重试'));
    console.error(error);
  }
}

function openCheckinDialog(item: ItemSummary) {
  selectedItem.value = item;
  checkinForm.checkin_at = formatDateTimeInputValue();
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
    historyErrorMessage.value = getErrorDetail(error, '打卡历史加载失败，请稍后重试');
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
      checkin_at: toApiDateTime(checkinForm.checkin_at),
      count_value: checkinForm.count_value,
      duration_minutes: checkinForm.duration_minutes,
      note: checkinForm.note.trim() || undefined,
    });
    ElMessage.success('打卡已保存');
    appStore.setSelectedDate(checkinForm.checkin_at.slice(0, 10));
    checkinDialogVisible.value = false;
    if (historyDrawerVisible.value && selectedItem.value) {
      await openHistoryDrawer(selectedItem.value);
    }
    await loadItems();
  } catch (error) {
    ElMessage.error(getErrorDetail(error, '打卡失败，请稍后重试'));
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
    ElMessage.error(getErrorDetail(error, '删除失败，请稍后重试'));
    console.error(error);
  }
}

watch(
  () => appStore.privacyUnlocked,
  async () => {
    await loadItems();
    if (historyDrawerVisible.value && selectedItem.value) {
      await openHistoryDrawer(selectedItem.value);
    }
  },
);

onMounted(async () => {
  await Promise.all([loadItems(), loadItemRelations()]);
});
</script>
