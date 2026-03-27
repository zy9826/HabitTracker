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

      <aside class="calendar-sidebar">
        <div class="sidebar-card">
          <div class="sidebar-header">
            <div>
              <h3 class="sidebar-title">快捷打卡</h3>
              <p class="sidebar-subtitle">当前选中日期：{{ selectedDate }}</p>
            </div>
            <div class="sidebar-actions">
              <el-button link type="primary" @click="toggleAllVisible(true)">全部显示</el-button>
              <el-button link @click="expandAllCategories">全部展开</el-button>
              <el-button link @click="collapseAllCategories">全部折叠</el-button>
            </div>
          </div>

          <el-empty
            v-if="categoryTree.length === 0"
            description="暂无可展示的活跃事项"
            :image-size="84"
          />

          <div v-else class="category-tree">
            <section
              v-for="group in categoryTree"
              :key="group.key"
              class="category-group"
            >
              <div class="category-row">
                <el-checkbox
                  :model-value="group.checked"
                  :indeterminate="group.indeterminate"
                  @change="toggleCategoryVisible(group, $event)"
                >
                  <span class="category-name">{{ group.label }}</span>
                </el-checkbox>
                <div class="category-meta">
                  <span class="category-count">{{ group.items.length }} 项</span>
                  <el-button link type="primary" @click="toggleCategoryCollapsed(group.key)">
                    {{ isCategoryCollapsed(group.key) ? '展开' : '折叠' }}
                  </el-button>
                </div>
              </div>

              <div v-show="!isCategoryCollapsed(group.key)" class="item-list">
                <div
                  v-for="item in group.items"
                  :key="item.id"
                  class="item-row"
                >
                  <div class="item-main">
                    <el-checkbox
                      :model-value="isItemVisible(item.id)"
                      @change="toggleItemVisible(item.id, $event)"
                    />
                    <button class="item-link" type="button" @click="focusItem(item.id)">
                      <span class="item-color" :style="{ backgroundColor: item.color }" />
                      <span class="item-name">{{ item.name }}</span>
                    </button>
                  </div>
                  <el-button
                    size="small"
                    type="primary"
                    plain
                    @click="openQuickCheckinDialog(item)"
                  >
                    打卡
                  </el-button>
                </div>
              </div>
            </section>
          </div>
        </div>
      </aside>
    </section>

    <el-dialog v-model="quickCheckinDialogVisible" title="新增打卡" width="520px">
      <el-form label-width="96px">
        <el-form-item label="事项">
          <el-input :model-value="quickCheckinItem?.name || ''" disabled />
        </el-form-item>
        <el-form-item label="打卡时间">
          <el-date-picker
            v-model="quickCheckinForm.checkin_at"
            type="datetime"
            format="YYYY-MM-DD HH:mm"
            value-format="YYYY-MM-DDTHH:mm:ss"
            style="width: 100%;"
          />
        </el-form-item>
        <el-form-item label="次数">
          <el-input-number v-model="quickCheckinForm.count_value" :min="1" :controls="true" />
        </el-form-item>
        <el-form-item label="时长">
          <el-input-number v-model="quickCheckinForm.duration_minutes" :min="1" :controls="true" />
        </el-form-item>
        <el-form-item label="备注">
          <el-input
            v-model="quickCheckinForm.note"
            type="textarea"
            :rows="3"
            maxlength="1000"
            show-word-limit
          />
        </el-form-item>
      </el-form>

      <template #footer>
        <el-button @click="quickCheckinDialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="quickCheckinSubmitting" @click="handleSubmitQuickCheckin">
          保存打卡
        </el-button>
      </template>
    </el-dialog>

    <section v-if="displayMode === 'date'" class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title calendar-section-title">按日期查看</h2>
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
        <el-table-column prop="latestCheckinAtLabel" label="最近打卡时间" width="190" />
        <el-table-column prop="durationLabel" label="时长(分钟)" width="120" />
        <el-table-column prop="countLabel" label="次数" width="100" />
        <el-table-column prop="noteLabel" label="备注" min-width="220" />
      </el-table>
    </section>

    <section v-else class="content-section">
      <div class="page-header">
        <div>
          <h2 class="page-title calendar-section-title">按事项查看</h2>
          <p class="page-subtitle">查看某个事项在当前日历范围内的完成分布：{{ visibleRangeLabel }}</p>
        </div>
        <el-select
          v-model="selectedItemId"
          filterable
          clearable
          placeholder="请选择事项"
          style="width: 280px;"
        >
          <el-option v-for="item in selectableItems" :key="item.id" :label="item.name" :value="item.id" />
        </el-select>
      </div>

      <template v-if="selectedItemRange">
        <div class="card-grid">
          <article class="stat-card">
            <div class="stat-label">事项名称</div>
            <div class="stat-value stat-text">{{ selectedItemRange.item_name }}</div>
          </article>
          <article class="stat-card">
            <div class="stat-label">有打卡的天数</div>
            <div class="stat-value">{{ selectedItemRange.completed_days }}</div>
          </article>
          <article class="stat-card">
            <div class="stat-label">打卡次数</div>
            <div class="stat-value">{{ selectedItemRange.total_checkins }}</div>
          </article>
          <article class="stat-card">
            <div class="stat-label">累计时长(分钟)</div>
            <div class="stat-value">{{ selectedItemRange.total_duration_minutes }}</div>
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
        <el-table-column prop="totalCountLabel" label="累计次数值" width="120" />
        <el-table-column prop="totalDurationLabel" label="累计时长(分钟)" width="140" />
        <el-table-column prop="latestCheckinAtLabel" label="最近打卡时间" width="190" />
        <el-table-column prop="notesLabel" label="备注摘要" min-width="220" />
      </el-table>
    </section>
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
type CategoryGroup = {
  key: string;
  label: string;
  items: ItemSummary[];
  checked: boolean;
  indeterminate: boolean;
};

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
const quickCheckinForm = reactive({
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

const dayTableData = computed(() =>
  (daySummary.value?.completed_items || []).map((item) => ({
    ...item,
    latestCheckinAtLabel: formatLocalDateTime(item.latest_checkin_at),
    durationLabel: item.duration_minutes ?? '-',
    countLabel: item.count_value ?? '-',
    noteLabel: item.note || '-',
    category_name: item.category_name || '未分类',
  })),
);

const itemRangeRows = computed(() =>
  (selectedItemRange.value?.rows || []).map((row) => ({
    ...row,
    latestCheckinAtLabel: formatLocalDateTime(row.latest_checkin_at),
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

function isItemVisible(itemId: number) {
  return visibleItemIdSet.value.has(itemId);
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

.calendar-sidebar {
  min-width: 0;
}

.sidebar-card {
  border: 1px solid #e6edf5;
  border-radius: 18px;
  background: linear-gradient(180deg, #f8fbff 0%, #ffffff 100%);
  padding: 16px;
}

.sidebar-header {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.sidebar-actions {
  display: flex;
  flex-wrap: wrap;
  justify-content: flex-end;
  gap: 4px;
}

.sidebar-title {
  margin: 0;
  font-size: 18px;
  font-weight: 700;
}

.sidebar-subtitle {
  margin: 4px 0 0;
  color: #66758c;
  font-size: 13px;
}

.category-tree {
  display: flex;
  flex-direction: column;
  gap: 14px;
}

.category-group {
  border: 1px solid #ebf0f6;
  border-radius: 14px;
  background: rgba(255, 255, 255, 0.88);
  padding: 12px;
}

.category-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}

.category-meta {
  display: flex;
  align-items: center;
  gap: 8px;
}

.category-name {
  font-weight: 600;
  color: #18212f;
}

.category-count {
  color: #6f8099;
  font-size: 12px;
}

.item-list {
  margin-top: 10px;
  padding-left: 10px;
  display: flex;
  flex-direction: column;
  gap: 10px;
  border-left: 2px solid #edf3fb;
}

.item-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
}

.item-main {
  min-width: 0;
  display: flex;
  align-items: center;
  gap: 8px;
}

.item-link {
  min-width: 0;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  border: none;
  background: transparent;
  padding: 0;
  color: #2b3950;
  cursor: pointer;
}

.item-link:hover .item-name {
  color: #1f8fff;
}

.item-color {
  width: 10px;
  height: 10px;
  border-radius: 999px;
  flex-shrink: 0;
}

.item-name {
  max-width: 150px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
  transition: color 0.2s ease;
}

.calendar-section-title {
  font-size: 22px;
}

.stat-text {
  font-size: 24px;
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

  .sidebar-actions {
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
