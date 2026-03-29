<template>
  <aside class="calendar-sidebar">
    <div class="sidebar-card">
      <div class="sidebar-header">
        <div>
          <h3 class="sidebar-title">快捷打卡</h3>
          <p class="sidebar-subtitle">当前选中日期：{{ selectedDate }}</p>
        </div>
        <div class="sidebar-actions">
          <el-button link type="primary" @click="emit('toggle-all-visible', true)">全部显示</el-button>
          <el-button link @click="emit('expand-all-categories')">全部展开</el-button>
          <el-button link @click="emit('collapse-all-categories')">全部折叠</el-button>
        </div>
      </div>

      <el-empty
        v-if="categoryTree.length === 0"
        description="暂无可展示的活跃事项"
        :image-size="84"
      />

      <div v-else class="category-tree">
        <section v-for="group in categoryTree" :key="group.key" class="category-group">
          <div class="category-row">
            <el-checkbox
              :model-value="group.checked"
              :indeterminate="group.indeterminate"
              @change="emit('toggle-category-visible', group, $event)"
            >
              <span class="category-name">{{ group.label }}</span>
            </el-checkbox>
            <div class="category-meta">
              <span class="category-count">{{ group.items.length }} 项</span>
              <el-button link type="primary" @click="emit('toggle-category-collapsed', group.key)">
                {{ isCategoryCollapsed(group.key) ? '展开' : '折叠' }}
              </el-button>
            </div>
          </div>

          <div v-show="!isCategoryCollapsed(group.key)" class="item-list">
            <div v-for="item in group.items" :key="item.id" class="item-row">
              <div class="item-main">
                <el-checkbox
                  :model-value="isItemVisible(item.id)"
                  @change="emit('toggle-item-visible', item.id, $event)"
                />
                <button class="item-link" type="button" @click="emit('focus-item', item.id)">
                  <span class="item-color" :style="{ backgroundColor: item.color }" />
                  <span class="item-name">{{ item.name }}</span>
                </button>
              </div>
              <el-button size="small" type="primary" plain @click="emit('open-quick-checkin', item)">
                打卡
              </el-button>
            </div>
          </div>
        </section>
      </div>
    </div>
  </aside>
</template>

<script setup lang="ts">
import { computed, type PropType } from 'vue';
import type { ItemSummary } from '../../api/items';
import type { CategoryGroup } from './types';

const props = defineProps({
  selectedDate: {
    type: String,
    required: true,
  },
  categoryTree: {
    type: Array as PropType<CategoryGroup[]>,
    required: true,
  },
  visibleItemIds: {
    type: Array as PropType<number[]>,
    required: true,
  },
  collapsedCategoryKeys: {
    type: Array as PropType<string[]>,
    required: true,
  },
});

const emit = defineEmits<{
  'toggle-all-visible': [checked: boolean];
  'expand-all-categories': [];
  'collapse-all-categories': [];
  'toggle-category-visible': [group: CategoryGroup, checked: boolean | string | number];
  'toggle-category-collapsed': [categoryKey: string];
  'toggle-item-visible': [itemId: number, checked: boolean | string | number];
  'focus-item': [itemId: number];
  'open-quick-checkin': [item: ItemSummary];
}>();

const visibleItemIdSet = computed(() => new Set(props.visibleItemIds));

function isItemVisible(itemId: number) {
  return visibleItemIdSet.value.has(itemId);
}

function isCategoryCollapsed(categoryKey: string) {
  return props.collapsedCategoryKeys.includes(categoryKey);
}
</script>

<style scoped>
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

@media (max-width: 960px) {
  .sidebar-actions {
    width: 100%;
    justify-content: flex-start;
  }
}
</style>
