<template>
  <section class="content-section">
    <div class="page-header">
      <div>
        <h2 class="page-title calendar-section-title">按事项查看</h2>
        <p class="page-subtitle">查看某个事项在当前日历范围内的完成分布：{{ visibleRangeLabel }}</p>
      </div>
      <el-select
        :model-value="selectedItemId"
        filterable
        clearable
        placeholder="请选择事项"
        style="width: 280px;"
        @update:model-value="emit('update:selected-item-id', $event)"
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
      v-else-if="!loading && itemRangeRows.length === 0"
      description="当前范围内暂无打卡记录"
      style="margin-top: 20px;"
    />

    <el-table v-else :data="itemRangeRows" stripe v-loading="loading" style="margin-top: 20px;">
      <el-table-column prop="checkin_date" label="日期" width="140" />
      <el-table-column prop="checkin_count" label="打卡次数" width="100" />
      <el-table-column prop="totalCountLabel" label="累计次数值" width="120" />
      <el-table-column prop="totalDurationLabel" label="累计时长(分钟)" width="140" />
      <el-table-column prop="latestCheckinAtLabel" label="最近打卡时间" width="190" />
      <el-table-column prop="notesLabel" label="备注摘要" min-width="220" />
    </el-table>
  </section>
</template>

<script setup lang="ts">
import type { PropType } from 'vue';
import type { CalendarItemRangeResponse } from '../../api/calendar';
import type { ItemSummary } from '../../api/items';
import type { ItemRangeRow } from './types';

defineProps({
  visibleRangeLabel: {
    type: String,
    required: true,
  },
  selectableItems: {
    type: Array as PropType<ItemSummary[]>,
    required: true,
  },
  selectedItemId: {
    type: Number as PropType<number | undefined>,
    default: undefined,
  },
  selectedItemRange: {
    type: Object as PropType<CalendarItemRangeResponse | null>,
    required: true,
  },
  itemRangeRows: {
    type: Array as PropType<ItemRangeRow[]>,
    required: true,
  },
  loading: {
    type: Boolean,
    required: true,
  },
});

const emit = defineEmits<{
  'update:selected-item-id': [value: number | undefined];
}>();
</script>

<style scoped>
.calendar-section-title {
  font-size: 22px;
}

.stat-text {
  font-size: 24px;
}
</style>
