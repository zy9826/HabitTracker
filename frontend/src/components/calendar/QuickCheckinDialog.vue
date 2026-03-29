<template>
  <el-dialog :model-value="visible" title="新增打卡" width="520px" @update:model-value="emit('update:visible', $event)">
    <el-form label-width="96px">
      <el-form-item label="事项">
        <el-input :model-value="item?.name || ''" disabled />
      </el-form-item>
      <el-form-item label="打卡时间">
        <el-date-picker
          v-model="form.checkin_at"
          type="datetime"
          format="YYYY-MM-DD HH:mm"
          value-format="YYYY-MM-DDTHH:mm:ss"
          style="width: 100%;"
        />
      </el-form-item>
      <el-form-item label="次数">
        <el-input-number v-model="form.count_value" :min="1" :controls="true" />
      </el-form-item>
      <el-form-item label="时长">
        <el-input-number v-model="form.duration_minutes" :min="1" :controls="true" />
      </el-form-item>
      <el-form-item label="备注">
        <el-input
          v-model="form.note"
          type="textarea"
          :rows="3"
          maxlength="1000"
          show-word-limit
        />
      </el-form-item>
    </el-form>

    <template #footer>
      <el-button @click="emit('update:visible', false)">取消</el-button>
      <el-button type="primary" :loading="submitting" @click="emit('submit')">保存打卡</el-button>
    </template>
  </el-dialog>
</template>

<script setup lang="ts">
import type { PropType } from 'vue';
import type { ItemSummary } from '../../api/items';
import type { QuickCheckinFormState } from './types';

defineProps({
  visible: {
    type: Boolean,
    required: true,
  },
  item: {
    type: Object as PropType<ItemSummary | null>,
    required: true,
  },
  form: {
    type: Object as PropType<QuickCheckinFormState>,
    required: true,
  },
  submitting: {
    type: Boolean,
    required: true,
  },
});

const emit = defineEmits<{
  'update:visible': [value: boolean];
  submit: [];
}>();
</script>
