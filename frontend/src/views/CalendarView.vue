<template>
  <section>
    <div class="page-header">
      <div>
        <h1 class="page-title">日历视图</h1>
        <p class="page-subtitle">现在展示真实打卡记录，每个事件代表某事项在某天的打卡次数。</p>
      </div>
      <el-segmented v-model="viewMode" :options="viewOptions" />
    </div>

    <section class="content-section">
      <el-alert
        v-if="errorMessage"
        :title="errorMessage"
        type="error"
        show-icon
        style="margin-bottom: 16px;"
      />
      <FullCalendar :options="calendarOptions" />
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
import { fetchCalendarRange, type CalendarEvent } from '../api/calendar';
import { useAppStore } from '../stores/app';

const appStore = useAppStore();
const errorMessage = ref('');
const events = ref<CalendarEvent[]>([]);
const visibleRange = ref({
  start: '',
  end: '',
});
const viewMode = ref<'dayGridMonth' | 'timeGridWeek' | 'timeGridDay'>('dayGridMonth');

const viewOptions = [
  { label: '月', value: 'dayGridMonth' },
  { label: '周', value: 'timeGridWeek' },
  { label: '日', value: 'timeGridDay' },
];

const calendarOptions = computed(() => ({
  plugins: [dayGridPlugin, timeGridPlugin, interactionPlugin],
  initialView: viewMode.value,
  height: 'auto',
  locale: zhCnLocale,
  events: events.value,
  headerToolbar: false as false,
  datesSet: (info: { startStr: string; endStr: string }) => {
    visibleRange.value = {
      start: info.startStr.slice(0, 10),
      end: info.endStr.slice(0, 10),
    };
    void loadEvents();
  },
  eventClick: (info: { event: { startStr: string } }) => {
    appStore.setSelectedDate(info.event.startStr.slice(0, 10));
  },
}));

async function loadEvents() {
  if (!visibleRange.value.start || !visibleRange.value.end) {
    return;
  }

  errorMessage.value = '';
  try {
    const response = await fetchCalendarRange(visibleRange.value.start, visibleRange.value.end);
    events.value = response.events;
  } catch (error) {
    errorMessage.value = '日历数据加载失败，请确认后端服务已启动。';
    console.error(error);
  }
}

watch(viewMode, () => {
  void loadEvents();
});

onMounted(async () => {
  await loadEvents();
});
</script>
