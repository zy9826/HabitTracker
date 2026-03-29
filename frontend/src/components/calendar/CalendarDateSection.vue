<template>
  <section class="content-section">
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
      v-if="!loading && dayTableData.length === 0"
      description="当天暂无打卡记录"
      style="margin-top: 20px;"
    />

    <el-table v-else :data="dayTableData" stripe v-loading="loading" style="margin-top: 20px;">
      <el-table-column prop="item_name" label="事项" min-width="180" />
      <el-table-column prop="category_name" label="分类" width="120" />
      <el-table-column prop="latestCheckinAtLabel" label="最近打卡时间" width="190" />
      <el-table-column prop="durationLabel" label="时长(分钟)" width="120" />
      <el-table-column prop="countLabel" label="次数" width="100" />
      <el-table-column prop="noteLabel" label="备注" min-width="220" />
    </el-table>
  </section>
</template>

<script setup lang="ts">
import type { PropType } from 'vue';
import type { CalendarDayResponse } from '../../api/calendar';
import type { DayTableRow } from './types';

defineProps({
  selectedDate: {
    type: String,
    required: true,
  },
  visibleRangeLabel: {
    type: String,
    required: true,
  },
  daySummary: {
    type: Object as PropType<CalendarDayResponse | null>,
    required: true,
  },
  dayTableData: {
    type: Array as PropType<DayTableRow[]>,
    required: true,
  },
  loading: {
    type: Boolean,
    required: true,
  },
});
</script>

<style scoped>
.calendar-section-title {
  font-size: 22px;
}
</style>
