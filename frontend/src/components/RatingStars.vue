<template>
  <div class="rating-stars">
    <el-rate
      v-model="localRating"
      :max="5"
      :allow-half="false"
      :disabled="disabled"
      :colors="colors"
      show-score
      score-template="{value}"
      @change="handleChange"
    />
  </div>
</template>

<script setup>
import { ref, watch } from 'vue'

const props = defineProps({
  modelValue: {
    type: Number,
    required: true
  },
  disabled: {
    type: Boolean,
    default: false
  }
})

const emit = defineEmits(['update:modelValue', 'change'])

const localRating = ref(props.modelValue)

const colors = ['#F7BA2A', '#F7BA2A', '#F7BA2A']

watch(() => props.modelValue, (newValue) => {
  localRating.value = newValue
})

const handleChange = (value) => {
  emit('update:modelValue', value)
  emit('change', value)
}
</script>

<style scoped>
.rating-stars {
  display: inline-block;
}

:deep(.el-rate__icon) {
  color: var(--gold-primary) !important;
  font-size: 24px;
  transition: all var(--transition-base);
}

:deep(.el-rate__icon:hover) {
  transform: scale(1.1);
  filter: brightness(1.2);
}

:deep(.el-rate__text) {
  color: var(--text-gold) !important;
  font-size: var(--text-lg);
  font-weight: 600;
  margin-left: var(--space-sm);
}
</style>
