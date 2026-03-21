<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">日历视图</h1>
        <p class="page-subtitle">默认按日期查看某天完成了哪些事项，也可以切换到事项视角查看当前范围内的完成情况。</p>
      </div>
      <div class="calendar-toolbar">
        <el-segmented v-model="viewMode" :options="viewOptions" />
        <el-segmented v-model="displayMode" :options="displayOptions" />
      </div>
    </div>

    <section class="content-section">
      <el-alert
        v-if="errorMessage"
        :title="errorMessage"
        type="error"
        show-icon
        style="margin-bottom: 16px;"
      />
      <FullCalendar ref="calendarRef" :options="calendarOptions" />
    </section>

    <section v-if="displayMode === 'date'" class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title" style="font-size: 22px;">按日期查看</h2>
          <p class="page-subtitle">当前选中日期：{{ selectedDate }}</p>
        </div>
        <el-tag type="info" size="large">{{ visibleRangeLabel }}</el-tag>
      </div>

      <div class="card-grid">
        <article class="stat-card">
          <div class="stat-label">活跃事项</div>
          <div class="stat-value">{{ daySummary?.active_item_count ?? 0 }}</div>
        </article>
        <article class="stat-card">
          <div class="stat-label">已完成事项</div>
          <div class="stat-value">{{ daySummary?.completed_item_count ?? 0 }}</div>
        </article>
        <article class="stat-card">
          <div class="stat-label">打卡次数</div>
          <div class="stat-value">{{ daySummary?.total_checkins ?? 0 }}</div>
        </article>
      </div>

      <el-empty
        v-if="!dateDetailLoading && dayTableData.length === 0"
        description="当天暂无打卡记录"
        style="margin-top: 20px;"
      />

      <el-table v-else :data="dayTableData" stripe v-loading="dateDetailLoading" style="margin-top: 20px;">
        <el-table-column prop="item_name" label="事项" min-width="180" />
        <el-table-column prop="category_name" label="分类" width="120" />
        <el-table-column prop="latest_checkin_at" label="最近打卡时间" width="180" />
        <el-table-column prop="duration_minutes" label="时长(分钟)" width="120" />
        <el-table-column prop="count_value" label="次数" width="100" />
        <el-table-column prop="note" label="备注" min-width="220" />
      </el-table>
    </section>

    <section v-else class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title" style="font-size: 22px;">按事项查看</h2>
          <p class="page-subtitle">查看某个事项在当前日历范围内的完成分布：{{ visibleRangeLabel }}</p>
        </div>
        <el-select
          v-model="selectedItemId"
          filterable
          clearable
          placeholder="请选择事项"
          style="width: 280px;"
        >
          <el-option
            v-for="item in selectableItems"
            :key="item.id"
            :label="item.name"
            :value="item.id"
          />
        </el-select>
      </div>

      <template v-if="selectedItem">
        <div class="card-grid">
          <article class="stat-card">
            <div class="stat-label">事项名称</div>
            <div class="stat-value" style="font-size: 24px;">{{ selectedItem.name }}</div>
          </article>
          <article class="stat-card">
            <div class="stat-label">有打卡的天数</div>
            <div class="stat-value">{{ itemRangeSummary.completedDays }}</div>
          </article>
          <article class="stat-card">
            <div class="stat-label">打卡次数</div>
            <div class="stat-value">{{ itemRangeSummary.totalCheckins }}</div>
          </article>
          <article class="stat-card">
            <div class="stat-label">累计时长(分钟)</div>
            <div class="stat-value">{{ itemRangeSummary.totalDuration }}</div>
          </article>
        </div>
      </template>

      <el-empty
        v-if="!selectedItemId"
        description="请选择一个事项查看当前范围内的完成情况"
        style="margin-top: 20px;"
      />

      <el-empty
        v-else-if="!itemDetailLoading && itemRangeRows.length === 0"
        description="当前范围内暂无打卡记录"
        style="margin-top: 20px;"
      />

      <el-table
        v-else
        :data="itemRangeRows"
        stripe
        v-loading="itemDetailLoading"
        style="margin-top: 20px;"
      >
        <el-table-column prop="checkin_date" label="日期" width="140" />
        <el-table-column prop="checkin_count" label="打卡次数" width="100" />
        <el-table-column prop="total_count_value" label="累计次数值" width="120" />
        <el-table-column prop="total_duration_minutes" label="累计时长(分钟)" width="140" />
        <el-table-column prop="latest_checkin_at" label="最近打卡时间" width="180" />
        <el-table-column prop="notes" label="备注摘要" min-width="220" />
      </el-table>
    </section>
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, ref, watch } from 'vue';
import zhCnLocale from '@fullcalendar/core/locales/zh-cn';
import FullCalendar from '@fullcalendar/vue3';
import dayGridPlugin from '@fullcalendar/daygrid';
import interactionPlugin from '@fullcalendar/interaction';
import timeGridPlugin from '@fullcalendar/timegrid';
import { fetchCalendarDay, fetchCalendarRange, type CalendarDayResponse, type CalendarEvent } from '../api/calendar';
import { fetchCheckins, type CheckinItem } from '../api/checkins';
import { fetchItems, type ItemSummary } from '../api/items';
import { useAppStore } from '../stores/app';

type CalendarViewMode = 'dayGridMonth' | 'timeGridWeek' | 'timeGridDay';
type DisplayMode = 'date' | 'item';
type CalendarDateClickArg = { dateStr: string };
type CalendarDatesSetArg = { start: Date; end: Date };
type CalendarEventClickArg = { event: { startStr: string } };

const appStore = useAppStore();
const calendarRef = ref<InstanceType<typeof FullCalendar> | null>(null);
const errorMessage = ref('');
const events = ref<CalendarEvent[]>([]);
const items = ref<ItemSummary[]>([]);
const itemCheckins = ref<CheckinItem[]>([]);
const daySummary = ref<CalendarDayResponse | null>(null);
const visibleRange = ref({
  start: '',
  end: '',
});
const selectedDate = ref(appStore.selectedDate);
const selectedItemId = ref<number | undefined>();
const viewMode = ref<CalendarViewMode>('dayGridMonth');
const displayMode = ref<DisplayMode>('date');
const calendarLoading = ref(false);
const dateDetailLoading = ref(false);
const itemDetailLoading = ref(false);

const viewOptions = [
  { label: '月', value: 'dayGridMonth' },
  { label: '周', value: 'timeGridWeek' },
  { label: '日', value: 'timeGridDay' },
];

const displayOptions = [
  { label: '日期视角', value: 'date' },
  { label: '事项视角', value: 'item' },
];

const selectableItems = computed(() =>
  items.value.filter((item) => item.status === 'active'),
);

const selectedItem = computed(() =>
  selectableItems.value.find((item) => item.id === selectedItemId.value) || null,
);

const visibleRangeLabel = computed(() => {
  if (!visibleRange.value.start || !visibleRange.value.end) {
    return '当前范围';
  }
  return `${visibleRange.value.start} 至 ${visibleRange.value.end}`;
});

const dayTableData = computed(() =>
  (daySummary.value?.completed_items || []).map((item) => ({
    ...item,
    latest_checkin_at: formatDateTime(item.latest_checkin_at),
    duration_minutes: item.duration_minutes ?? '-',
    count_value: item.count_value ?? '-',
    note: item.note || '-',
    category_name: item.category_name || '未分类',
  })),
);

const itemRangeRows = computed(() => {
  if (!visibleRange.value.start || !visibleRange.value.end) {
    return [];
  }

  const grouped = new Map<
    string,
    {
      checkin_date: string;
      checkin_count: number;
      total_count_value: number;
      total_duration_minutes: number;
      latest_checkin_at: string;
      notes: string[];
    }
  >();

  for (const checkin of itemCheckins.value) {
    if (
      checkin.checkin_date < visibleRange.value.start ||
      checkin.checkin_date > visibleRange.value.end
    ) {
      continue;
    }

    const current = grouped.get(checkin.checkin_date) || {
      checkin_date: checkin.checkin_date,
      checkin_count: 0,
      total_count_value: 0,
      total_duration_minutes: 0,
      latest_checkin_at: checkin.checkin_at,
      notes: [],
    };

    current.checkin_count += 1;
    current.total_count_value += checkin.count_value || 0;
    current.total_duration_minutes += checkin.duration_minutes || 0;
    if (new Date(checkin.checkin_at).getTime() > new Date(current.latest_checkin_at).getTime()) {
      current.latest_checkin_at = checkin.checkin_at;
    }
    if (checkin.note) {
      current.notes.push(checkin.note);
    }

    grouped.set(checkin.checkin_date, current);
  }

  return Array.from(grouped.values())
    .sort((a, b) => b.checkin_date.localeCompare(a.checkin_date))
    .map((row) => ({
      ...row,
      latest_checkin_at: formatDateTime(row.latest_checkin_at),
      total_count_value: row.total_count_value || '-',
      total_duration_minutes: row.total_duration_minutes || '-',
      notes: row.notes.length ? row.notes.join('；') : '-',
    }));
});

const itemRangeSummary = computed(() => {
  const completedDays = itemRangeRows.value.length;
  const totalCheckins = itemRangeRows.value.reduce((sum, row) => sum + row.checkin_count, 0);
  const totalDuration = itemRangeRows.value.reduce(
    (sum, row) => sum + (typeof row.total_duration_minutes === 'number' ? row.total_duration_minutes : 0),
    0,
  );

  return {
    completedDays,
    totalCheckins,
    totalDuration,
  };
});

const calendarOptions = computed(() => ({
  plugins: [dayGridPlugin, timeGridPlugin, interactionPlugin],
  initialView: viewMode.value,
  height: 'auto',
  locale: zhCnLocale,
  events: events.value,
  headerToolbar: false as false,
  datesSet: (info: CalendarDatesSetArg) => {
    visibleRange.value = {
      start: formatDate(info.start),
      end: formatDate(addDays(info.end, -1)),
    };
    void loadCalendarEvents();
  },
  dateClick: (info: CalendarDateClickArg) => {
    applySelectedDate(info.dateStr.slice(0, 10));
  },
  eventClick: (info: CalendarEventClickArg) => {
    applySelectedDate(info.event.startStr.slice(0, 10));
  },
}));

function addDays(date: Date, days: number) {
  const next = new Date(date);
  next.setDate(next.getDate() + days);
  return next;
}

function formatDate(date: Date) {
  const year = date.getFullYear();
  const month = String(date.getMonth() + 1).padStart(2, '0');
  const day = String(date.getDate()).padStart(2, '0');
  return `${year}-${month}-${day}`;
}

function formatDateTime(value: string) {
  return new Date(value).toLocaleString('zh-CN');
}

function applySelectedDate(date: string) {
  selectedDate.value = date;
  appStore.setSelectedDate(date);
  if (displayMode.value === 'date') {
    void loadDaySummary();
  }
}

function syncSelectedItem() {
  if (selectableItems.value.length === 0) {
    selectedItemId.value = undefined;
    itemCheckins.value = [];
    return;
  }

  const exists = selectableItems.value.some((item) => item.id === selectedItemId.value);
  if (!exists) {
    selectedItemId.value = selectableItems.value[0].id;
  }
}

async function loadItemsForSelection() {
  try {
    const response = await fetchItems();
    items.value = response.items;
    syncSelectedItem();
  } catch (error) {
    errorMessage.value = '事项列表加载失败，请确认后端服务已启动。';
    console.error(error);
  }
}

async function loadCalendarEvents() {
  if (!visibleRange.value.start || !visibleRange.value.end) {
    return;
  }

  calendarLoading.value = true;
  errorMessage.value = '';
  try {
    const response = await fetchCalendarRange(visibleRange.value.start, visibleRange.value.end);
    events.value = response.events;
  } catch (error) {
    errorMessage.value = '日历数据加载失败，请确认后端服务已启动。';
    console.error(error);
  } finally {
    calendarLoading.value = false;
  }
}

async function loadDaySummary() {
  if (!selectedDate.value) {
    return;
  }

  dateDetailLoading.value = true;
  errorMessage.value = '';
  try {
    daySummary.value = await fetchCalendarDay(selectedDate.value);
  } catch (error) {
    errorMessage.value = '日期详情加载失败，请确认后端服务已启动。';
    daySummary.value = null;
    console.error(error);
  } finally {
    dateDetailLoading.value = false;
  }
}

async function loadSelectedItemCheckins() {
  if (!selectedItemId.value) {
    itemCheckins.value = [];
    return;
  }

  itemDetailLoading.value = true;
  errorMessage.value = '';
  try {
    const response = await fetchCheckins(selectedItemId.value);
    itemCheckins.value = response.items;
  } catch (error) {
    errorMessage.value = '事项完成情况加载失败，请确认后端服务已启动。';
    itemCheckins.value = [];
    console.error(error);
  } finally {
    itemDetailLoading.value = false;
  }
}

watch(viewMode, (value) => {
  calendarRef.value?.getApi().changeView(value);
});

watch(displayMode, async (value) => {
  if (value === 'date') {
    await loadDaySummary();
    return;
  }

  syncSelectedItem();
  await loadSelectedItemCheckins();
});

watch(selectedItemId, async () => {
  if (displayMode.value === 'item') {
    await loadSelectedItemCheckins();
  }
});

watch(
  () => appStore.selectedDate,
  async (value) => {
    if (value !== selectedDate.value) {
      selectedDate.value = value;
      if (displayMode.value === 'date') {
        await loadDaySummary();
      }
    }
  },
);

watch(
  () => appStore.privacyUnlocked,
  async () => {
    await loadItemsForSelection();
    await loadCalendarEvents();
    if (displayMode.value === 'date') {
      await loadDaySummary();
    } else {
      await loadSelectedItemCheckins();
    }
  },
);

onMounted(async () => {
  await loadItemsForSelection();
  await loadDaySummary();
});
</script>

<style scoped>
.calendar-toolbar {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 12px;
}

@media (max-width: 960px) {
  .calendar-toolbar {
    width: 100%;
    justify-content: flex-start;
  }
}
</style>
