<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">首页概览</h1>
        <p class="page-subtitle">按所选日期查看当日完成的事项与打卡汇总。</p>
      </div>
      <div style="display: flex; gap: 12px; align-items: center;">
        <el-date-picker
          v-model="selectedDate"
          type="date"
          value-format="YYYY-MM-DD"
          placeholder="选择日期"
          @change="handleDateChange"
        />
        <el-tag :type="appStore.privacyUnlocked ? 'success' : 'info'" size="large">
          {{ appStore.privacyUnlocked ? '隐私模式已解锁' : '隐私模式未解锁' }}
        </el-tag>
      </div>
    </div>

    <div class="card-grid">
      <article class="stat-card" v-for="stat in stats" :key="stat.label">
        <div class="stat-label">{{ stat.label }}</div>
        <div class="stat-value">{{ stat.value }}</div>
      </article>
    </div>

    <section class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title" style="font-size: 22px;">所选日期已完成事项</h2>
          <p class="page-subtitle">数据来源：`/calendar/day`</p>
        </div>
      </div>

      <el-alert
        v-if="errorMessage"
        :title="errorMessage"
        type="error"
        show-icon
        style="margin-bottom: 16px;"
      />

      <el-empty v-if="!loading && todayItems.length === 0" description="当天还没有打卡记录" />

      <el-table v-else :data="todayItems" stripe v-loading="loading">
        <el-table-column prop="item_name" label="事项" min-width="180" />
        <el-table-column prop="category_name" label="分类" width="120" />
        <el-table-column prop="latest_checkin_at" label="最近打卡时间" width="180" />
        <el-table-column prop="duration_minutes" label="时长(分钟)" width="120" />
        <el-table-column prop="count_value" label="次数" width="100" />
        <el-table-column prop="note" label="备注" min-width="220" />
      </el-table>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import { fetchCalendarDay } from '../api/calendar';
import { useAppStore } from '../stores/app';

const appStore = useAppStore();
const selectedDate = ref(appStore.selectedDate);
const loading = ref(false);
const errorMessage = ref('');
const summary = ref({
  active_item_count: 0,
  completed_item_count: 0,
  total_checkins: 0,
  completed_items: [] as Array<{
    item_id: number;
    item_name: string;
    category_name: string | null;
    latest_checkin_at: string;
    duration_minutes: number | null;
    count_value: number | null;
    note: string | null;
  }>,
});

const stats = computed(() => [
  { label: '活跃事项', value: summary.value.active_item_count },
  { label: '当日已打卡事项', value: summary.value.completed_item_count },
  { label: '当日打卡次数', value: summary.value.total_checkins },
  {
    label: '当日未打卡事项',
    value: Math.max(summary.value.active_item_count - summary.value.completed_item_count, 0),
  },
]);

const todayItems = computed(() =>
  summary.value.completed_items.map((item) => ({
    ...item,
    latest_checkin_at: new Date(item.latest_checkin_at).toLocaleString('zh-CN'),
    duration_minutes: item.duration_minutes ?? '-',
    count_value: item.count_value ?? '-',
    note: item.note || '-',
    category_name: item.category_name || '未分类',
  })),
);

async function loadSummary() {
  loading.value = true;
  errorMessage.value = '';
  try {
    summary.value = await fetchCalendarDay(selectedDate.value);
  } catch (error) {
    errorMessage.value = '首页数据加载失败，请确认后端服务已启动。';
    console.error(error);
  } finally {
    loading.value = false;
  }
}

function handleDateChange(value: string) {
  appStore.setSelectedDate(value);
  void loadSummary();
}

onMounted(async () => {
  await loadSummary();
});

watch(
  () => appStore.selectedDate,
  async (value) => {
    if (value !== selectedDate.value) {
      selectedDate.value = value;
      await loadSummary();
    }
  },
);

watch(
  () => appStore.privacyUnlocked,
  async () => {
    await loadSummary();
  },
);
</script>
