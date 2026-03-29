<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">日历视图</h1>
        <p class="page-subtitle">默认按日期查看某天完成了哪些事项，也可以切换到事项视角查看一段时间内的完成情况。</p>
      </div>
      <div class="calendar-toolbar">
        <el-segmented v-model="viewMode" :options="viewOptions" />
        <el-segmented v-model="displayMode" :options="displayOptions" />
      </div>
    </div>

    <section class="content-section calendar-layout">
      <div class="calendar-main">
        <el-alert
          v-if="errorMessage"
          :title="errorMessage"
          type="error"
          show-icon
          style="margin-bottom: 16px;"
        />
        <FullCalendar ref="calendarRef" :options="calendarOptions" />
      </div>

      <CalendarSidebar
        :selected-date="selectedDate"
        :category-tree="categoryTree"
        :visible-item-ids="visibleItemIds"
        :collapsed-category-keys="collapsedCategoryKeys"
        @toggle-all-visible="toggleAllVisible"
        @expand-all-categories="expandAllCategories"
        @collapse-all-categories="collapseAllCategories"
        @toggle-category-visible="toggleCategoryVisible"
        @toggle-category-collapsed="toggleCategoryCollapsed"
        @toggle-item-visible="toggleItemVisible"
        @focus-item="focusItem"
        @open-quick-checkin="openQuickCheckinDialog"
      />
    </section>

    <QuickCheckinDialog
      v-model:visible="quickCheckinDialogVisible"
      :item="quickCheckinItem"
      :form="quickCheckinForm"
      :submitting="quickCheckinSubmitting"
      @submit="handleSubmitQuickCheckin"
    />

    <CalendarDateSection
      v-if="displayMode === 'date'"
      :selected-date="selectedDate"
      :visible-range-label="visibleRangeLabel"
      :day-summary="daySummary"
      :day-table-data="dayTableData"
      :loading="dateDetailLoading"
    />

    <CalendarItemSection
      v-else
      :visible-range-label="visibleRangeLabel"
      :selectable-items="selectableItems"
      :selected-item-id="selectedItemId"
      :selected-item-range="selectedItemRange"
      :item-range-rows="itemRangeRows"
      :loading="itemDetailLoading"
      @update:selected-item-id="selectedItemId = $event"
    />
  </section>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref, watch } from 'vue';
import { ElMessage } from 'element-plus';
import zhCnLocale from '@fullcalendar/core/locales/zh-cn';
import FullCalendar from '@fullcalendar/vue3';
import dayGridPlugin from '@fullcalendar/daygrid';
import interactionPlugin from '@fullcalendar/interaction';
import timeGridPlugin from '@fullcalendar/timegrid';
import {
  fetchCalendarDay,
  fetchCalendarItemRange,
  fetchCalendarRange,
  type CalendarDayResponse,
  type CalendarEvent,
  type CalendarItemRangeResponse,
} from '../api/calendar';
import { fetchCategories, type CategoryItem } from '../api/categories';
import { createCheckin } from '../api/checkins';
import { fetchItems, type ItemSummary } from '../api/items';
import { useAppStore } from '../stores/app';
import CalendarDateSection from '../components/calendar/CalendarDateSection.vue';
import CalendarItemSection from '../components/calendar/CalendarItemSection.vue';
import CalendarSidebar from '../components/calendar/CalendarSidebar.vue';
import QuickCheckinDialog from '../components/calendar/QuickCheckinDialog.vue';
import type { CategoryGroup, DayTableRow, ItemRangeRow, QuickCheckinFormState } from '../components/calendar/types';
import {
  formatLocalDate,
  formatLocalDateTime,
  formatDateTimeInputValueForDate,
  toApiDateTime,
} from '../utils/datetime';

type CalendarViewMode = 'dayGridMonth' | 'timeGridWeek' | 'timeGridDay';
type DisplayMode = 'date' | 'item';
type CalendarDateClickArg = { dateStr: string };
type CalendarDatesSetArg = { start: Date; end: Date };
type CalendarEventClickArg = { event: { startStr: string } };

const appStore = useAppStore();
const calendarRef = ref<InstanceType<typeof FullCalendar> | null>(null);
const errorMessage = ref('');
const rawEvents = ref<CalendarEvent[]>([]);
const items = ref<ItemSummary[]>([]);
const categories = ref<CategoryItem[]>([]);
const daySummary = ref<CalendarDayResponse | null>(null);
const selectedItemRange = ref<CalendarItemRangeResponse | null>(null);
const visibleRange = ref({
  start: '',
  end: '',
});
const selectedDate = ref(appStore.selectedDate);
const selectedItemId = ref<number | undefined>();
const viewMode = ref<CalendarViewMode>('dayGridMonth');
const displayMode = ref<DisplayMode>('date');
const dateDetailLoading = ref(false);
const itemDetailLoading = ref(false);
const visibleItemIds = ref<number[]>([]);
const collapsedCategoryKeys = ref<string[]>([]);
const quickCheckinDialogVisible = ref(false);
const quickCheckinSubmitting = ref(false);
const quickCheckinItem = ref<ItemSummary | null>(null);
const quickCheckinForm = reactive<QuickCheckinFormState>({
  checkin_at: '',
  count_value: undefined as number | undefined,
  duration_minutes: undefined as number | undefined,
  note: '',
});

const viewOptions = [
  { label: '月', value: 'dayGridMonth' },
  { label: '周', value: 'timeGridWeek' },
  { label: '日', value: 'timeGridDay' },
];

const displayOptions = [
  { label: '日期视角', value: 'date' },
  { label: '事项视角', value: 'item' },
];

const selectableItems = computed(() => items.value.filter((item) => item.status === 'active'));
const visibleItemIdSet = computed(() => new Set(visibleItemIds.value));

const categoryTree = computed<CategoryGroup[]>(() => {
  const activeItems = selectableItems.value;
  const categoryMap = new Map<number | null, ItemSummary[]>();

  for (const item of activeItems) {
    const key = item.category_id ?? null;
    const bucket = categoryMap.get(key) || [];
    bucket.push(item);
    categoryMap.set(key, bucket);
  }

  const groups: CategoryGroup[] = [];

  for (const category of categories.value) {
    const categoryItems = categoryMap.get(category.id) || [];
    if (categoryItems.length === 0) {
      continue;
    }
    groups.push(buildCategoryGroup(`category-${category.id}`, category.name, categoryItems));
    categoryMap.delete(category.id);
  }

  const uncategorizedItems = categoryMap.get(null) || [];
  if (uncategorizedItems.length > 0) {
    groups.push(buildCategoryGroup('category-none', '未分类', uncategorizedItems));
  }

  for (const [categoryId, categoryItems] of categoryMap.entries()) {
    if (categoryId === null || categoryItems.length === 0) {
      continue;
    }
    groups.push(
      buildCategoryGroup(
        `category-fallback-${categoryId}`,
        categoryItems[0].category_name || '未命名分类',
        categoryItems,
      ),
    );
  }

  return groups;
});

const calendarEvents = computed(() =>
  rawEvents.value.filter((event) => visibleItemIdSet.value.has(event.item_id)),
);

const visibleRangeLabel = computed(() => {
  if (!visibleRange.value.start || !visibleRange.value.end) {
    return '当前范围';
  }
  return `${visibleRange.value.start} 至 ${visibleRange.value.end}`;
});

const dayTableData = computed<DayTableRow[]>(() =>
  (daySummary.value?.completed_items || []).map((item) => ({
    ...item,
    latestCheckinAtLabel: formatLocalDateTime(item.latest_checkin_at),
    durationLabel: item.duration_minutes ?? '-',
    countLabel: item.count_value ?? '-',
    noteLabel: item.note || '-',
    category_name: item.category_name || '未分类',
  })),
);

const itemRangeRows = computed<ItemRangeRow[]>(() =>
  (selectedItemRange.value?.rows || []).map((row) => ({
    ...row,
    latestCheckinAtLabel: row.latest_checkin_at ? formatLocalDateTime(row.latest_checkin_at) : '-',
    totalCountLabel: row.total_count_value || '-',
    totalDurationLabel: row.total_duration_minutes || '-',
    notesLabel: row.notes.length ? row.notes.join('；') : '-',
  })),
);

const calendarOptions = computed(() => ({
  plugins: [dayGridPlugin, timeGridPlugin, interactionPlugin],
  initialView: viewMode.value,
  initialDate: selectedDate.value,
  height: 'auto',
  locale: zhCnLocale,
  events: calendarEvents.value,
  headerToolbar: {
    left: 'prev,next today',
    center: 'title',
    right: '',
  },
  buttonText: {
    today: '今天',
  },
  datesSet: (info: CalendarDatesSetArg) => {
    visibleRange.value = {
      start: formatLocalDate(info.start),
      end: formatLocalDate(addDays(info.end, -1)),
    };
    void loadCalendarEvents();
    if (displayMode.value === 'item') {
      void loadSelectedItemRange();
    }
  },
  dateClick: (info: CalendarDateClickArg) => {
    applySelectedDate(info.dateStr.slice(0, 10));
  },
  eventClick: (info: CalendarEventClickArg) => {
    applySelectedDate(info.event.startStr.slice(0, 10));
  },
}));

function buildCategoryGroup(key: string, label: string, categoryItems: ItemSummary[]) {
  const checkedCount = categoryItems.filter((item) => visibleItemIdSet.value.has(item.id)).length;
  return {
    key,
    label,
    items: categoryItems,
    checked: checkedCount === categoryItems.length,
    indeterminate: checkedCount > 0 && checkedCount < categoryItems.length,
  };
}

function addDays(date: Date, days: number) {
  const next = new Date(date);
  next.setDate(next.getDate() + days);
  return next;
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
    selectedItemRange.value = null;
    return;
  }

  const exists = selectableItems.value.some((item) => item.id === selectedItemId.value);
  if (!exists) {
    selectedItemId.value = selectableItems.value[0].id;
  }
}

function syncVisibleItems() {
  const activeIds = selectableItems.value.map((item) => item.id);
  if (activeIds.length === 0) {
    visibleItemIds.value = [];
    return;
  }

  if (visibleItemIds.value.length === 0) {
    visibleItemIds.value = [...activeIds];
    return;
  }

  const previousVisible = new Set(visibleItemIds.value);
  const nextVisible = activeIds.filter((id) => previousVisible.has(id));
  const newIds = activeIds.filter((id) => !previousVisible.has(id));
  visibleItemIds.value = [...nextVisible, ...newIds];
}

function syncCollapsedCategories() {
  const validKeys = new Set(categoryTree.value.map((group) => group.key));
  collapsedCategoryKeys.value = collapsedCategoryKeys.value.filter((key) => validKeys.has(key));
}

function isCategoryCollapsed(categoryKey: string) {
  return collapsedCategoryKeys.value.includes(categoryKey);
}

function toggleCategoryCollapsed(categoryKey: string) {
  if (isCategoryCollapsed(categoryKey)) {
    collapsedCategoryKeys.value = collapsedCategoryKeys.value.filter((key) => key !== categoryKey);
    return;
  }
  collapsedCategoryKeys.value = [...collapsedCategoryKeys.value, categoryKey];
}

function expandAllCategories() {
  collapsedCategoryKeys.value = [];
}

function collapseAllCategories() {
  collapsedCategoryKeys.value = categoryTree.value.map((group) => group.key);
}

function toggleItemVisible(itemId: number, checked: boolean | string | number) {
  const nextChecked = Boolean(checked);
  const nextVisible = new Set(visibleItemIds.value);

  if (nextChecked) {
    nextVisible.add(itemId);
  } else {
    nextVisible.delete(itemId);
  }

  visibleItemIds.value = selectableItems.value
    .map((item) => item.id)
    .filter((id) => nextVisible.has(id));
}

function toggleCategoryVisible(group: CategoryGroup, checked: boolean | string | number) {
  const nextChecked = Boolean(checked);
  const nextVisible = new Set(visibleItemIds.value);

  for (const item of group.items) {
    if (nextChecked) {
      nextVisible.add(item.id);
    } else {
      nextVisible.delete(item.id);
    }
  }

  visibleItemIds.value = selectableItems.value
    .map((item) => item.id)
    .filter((id) => nextVisible.has(id));
}

function toggleAllVisible(checked: boolean) {
  visibleItemIds.value = checked ? selectableItems.value.map((item) => item.id) : [];
}

function focusItem(itemId: number) {
  selectedItemId.value = itemId;
  displayMode.value = 'item';
}

async function loadItemsAndCategories() {
  try {
    const [itemResponse, categoryResponse] = await Promise.all([fetchItems(), fetchCategories()]);
    items.value = itemResponse.items;
    categories.value = categoryResponse.items;
    syncSelectedItem();
    syncVisibleItems();
    syncCollapsedCategories();
  } catch (error) {
    errorMessage.value = '事项列表加载失败，请确认后端服务已启动。';
    console.error(error);
  }
}

async function loadCalendarEvents() {
  if (!visibleRange.value.start || !visibleRange.value.end) {
    return;
  }

  errorMessage.value = '';
  try {
    const response = await fetchCalendarRange(visibleRange.value.start, visibleRange.value.end);
    rawEvents.value = response.events;
  } catch (error) {
    errorMessage.value = '日历数据加载失败，请确认后端服务已启动。';
    console.error(error);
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

async function loadSelectedItemRange() {
  if (!selectedItemId.value || !visibleRange.value.start || !visibleRange.value.end) {
    selectedItemRange.value = null;
    return;
  }

  itemDetailLoading.value = true;
  errorMessage.value = '';
  try {
    selectedItemRange.value = await fetchCalendarItemRange(
      selectedItemId.value,
      visibleRange.value.start,
      visibleRange.value.end,
    );
  } catch (error) {
    errorMessage.value = '事项完成情况加载失败，请确认后端服务已启动。';
    selectedItemRange.value = null;
    console.error(error);
  } finally {
    itemDetailLoading.value = false;
  }
}

async function refreshCalendarData() {
  await loadCalendarEvents();
  if (displayMode.value === 'date') {
    await loadDaySummary();
  } else {
    await loadSelectedItemRange();
  }
}

function openQuickCheckinDialog(item: ItemSummary) {
  quickCheckinItem.value = item;
  quickCheckinForm.checkin_at = formatDateTimeInputValueForDate(selectedDate.value);
  quickCheckinForm.count_value = undefined;
  quickCheckinForm.duration_minutes = undefined;
  quickCheckinForm.note = '';
  quickCheckinDialogVisible.value = true;
}

async function handleSubmitQuickCheckin() {
  if (!quickCheckinItem.value) {
    return;
  }

  if (!quickCheckinForm.checkin_at) {
    ElMessage.warning('请先选择打卡时间');
    return;
  }

  quickCheckinSubmitting.value = true;
  try {
    await createCheckin({
      item_id: quickCheckinItem.value.id,
      checkin_at: toApiDateTime(quickCheckinForm.checkin_at),
      count_value: quickCheckinForm.count_value,
      duration_minutes: quickCheckinForm.duration_minutes,
      note: quickCheckinForm.note.trim() || undefined,
    });
    ElMessage.success(`${quickCheckinItem.value.name} 已打卡`);
    appStore.setSelectedDate(quickCheckinForm.checkin_at.slice(0, 10));
    quickCheckinDialogVisible.value = false;
    await refreshCalendarData();
  } catch (error) {
    ElMessage.error('打卡失败，请稍后重试');
    console.error(error);
  } finally {
    quickCheckinSubmitting.value = false;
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
  await loadSelectedItemRange();
});

watch(selectedItemId, async () => {
  if (displayMode.value === 'item') {
    await loadSelectedItemRange();
  }
});

watch(
  () => appStore.selectedDate,
  async (value) => {
    if (value !== selectedDate.value) {
      selectedDate.value = value;
      calendarRef.value?.getApi().gotoDate(value);
      if (displayMode.value === 'date') {
        await loadDaySummary();
      }
    }
  },
);

watch(
  () => appStore.privacyUnlocked,
  async () => {
    await loadItemsAndCategories();
    await refreshCalendarData();
  },
);

onMounted(async () => {
  await loadItemsAndCategories();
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

.calendar-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  gap: 20px;
  align-items: start;
}

.calendar-main {
  min-width: 0;
}

:deep(.fc .fc-toolbar.fc-header-toolbar) {
  margin-bottom: 20px;
}

:deep(.fc .fc-toolbar-title) {
  font-size: 22px;
  font-weight: 700;
  color: #18212f;
}

:deep(.fc .fc-button-primary) {
  border-color: #1f8fff;
  background: #1f8fff;
}

:deep(.fc .fc-button-primary:disabled) {
  border-color: #9cc8ff;
  background: #9cc8ff;
}

@media (max-width: 1100px) {
  .calendar-layout {
    grid-template-columns: 1fr;
  }
}

@media (max-width: 960px) {
  .calendar-toolbar {
    width: 100%;
    justify-content: flex-start;
  }

  :deep(.fc .fc-toolbar) {
    align-items: flex-start;
    gap: 12px;
  }

  :deep(.fc .fc-toolbar-title) {
    font-size: 18px;
  }
}
</style>
