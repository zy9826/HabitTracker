<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">分类管理</h1>
        <p class="page-subtitle">维护事项分类，供事项表单直接选择。</p>
      </div>
      <el-button type="primary" @click="openCreateDialog">新建分类</el-button>
    </div>

    <section class="content-section">
      <el-alert v-if="errorMessage" :title="errorMessage" type="error" show-icon style="margin-bottom: 16px;" />

      <el-table :data="tableData" stripe>
        <el-table-column prop="name" label="名称" min-width="180" />
        <el-table-column prop="color" label="颜色" width="120">
          <template #default="{ row }">
            <div style="display: flex; align-items: center; gap: 8px;">
              <span
                style="display: inline-block; width: 16px; height: 16px; border-radius: 999px; border: 1px solid #dbe4f0;"
                :style="{ backgroundColor: row.color || '#dbe4f0' }"
              />
              <span>{{ row.color || '-' }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="sort_order" label="排序" width="100" />
        <el-table-column prop="createdAtLabel" label="创建时间" width="200" />
        <el-table-column label="操作" width="140">
          <template #default="{ row }">
            <el-button link type="primary" @click="openEditDialog(row.raw)">编辑</el-button>
            <el-button link type="danger" @click="handleDelete(row.raw.id)">删除</el-button>
          </template>
        </el-table-column>
      </el-table>
    </section>

    <el-dialog v-model="dialogVisible" :title="dialogMode === 'create' ? '新建分类' : '编辑分类'" width="460px">
      <el-form label-width="96px">
        <el-form-item label="名称">
          <el-input v-model="form.name" maxlength="50" show-word-limit />
        </el-form-item>
        <el-form-item label="颜色">
          <el-color-picker v-model="form.color" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="form.sort_order" :min="0" />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </section>
</template>

<script setup lang="ts">
import { ElMessage } from 'element-plus';
import { computed, onMounted, reactive, ref } from 'vue';
import {
  createCategory,
  deleteCategory,
  fetchCategories,
  updateCategory,
  type CategoryItem,
} from '../api/categories';
import { formatLocalDateTime } from '../utils/datetime';

type DialogMode = 'create' | 'edit';

const items = ref<CategoryItem[]>([]);
const dialogVisible = ref(false);
const dialogMode = ref<DialogMode>('create');
const submitting = ref(false);
const errorMessage = ref('');
const editingItem = ref<CategoryItem | null>(null);
const form = reactive({
  name: '',
  color: '#48c9ff',
  sort_order: 0,
});

const tableData = computed(() =>
  items.value.map((item) => ({
    raw: item,
    ...item,
    createdAtLabel: formatLocalDateTime(item.created_at),
  })),
);

function resetForm() {
  form.name = '';
  form.color = '#48c9ff';
  form.sort_order = 0;
}

async function loadCategories() {
  errorMessage.value = '';
  try {
    const response = await fetchCategories();
    items.value = response.items;
  } catch (error) {
    errorMessage.value = '分类加载失败，请确认后端服务已经启动。';
    console.error(error);
  }
}

function openCreateDialog() {
  dialogMode.value = 'create';
  editingItem.value = null;
  resetForm();
  dialogVisible.value = true;
}

function openEditDialog(item: CategoryItem) {
  dialogMode.value = 'edit';
  editingItem.value = item;
  form.name = item.name;
  form.color = item.color || '#48c9ff';
  form.sort_order = item.sort_order;
  dialogVisible.value = true;
}

async function handleSubmit() {
  if (!form.name.trim()) {
    ElMessage.warning('请先输入分类名称');
    return;
  }

  submitting.value = true;
  try {
    const payload = {
      name: form.name.trim(),
      color: form.color,
      sort_order: form.sort_order,
    };

    if (dialogMode.value === 'create') {
      await createCategory(payload);
      ElMessage.success('分类已创建');
    } else if (editingItem.value) {
      await updateCategory(editingItem.value.id, payload);
      ElMessage.success('分类已更新');
    }

    dialogVisible.value = false;
    resetForm();
    await loadCategories();
  } catch (error) {
    ElMessage.error('保存失败，请稍后重试');
    console.error(error);
  } finally {
    submitting.value = false;
  }
}

async function handleDelete(categoryId: number) {
  try {
    await deleteCategory(categoryId);
    ElMessage.success('分类已删除');
    await loadCategories();
  } catch (error) {
    ElMessage.error('删除失败，请稍后重试');
    console.error(error);
  }
}

onMounted(async () => {
  await loadCategories();
});
</script>
