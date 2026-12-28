<script setup lang="ts">
import type { LabEntry } from '../../types/lab'
defineProps<{ reference: string; entry: LabEntry }>()
defineEmits<{ close: []; suggest: [reference: string, label: string] }>()
</script>

<template>
  <LabModal @close="$emit('close')">
    <h3>{{ entry.short }}</h3>
    <span class="modal-ref">[{{ reference }}]</span>
    <div class="modal-body">
      <div v-html="entry.full" />
      <div v-if="entry.tz" class="tz"><strong>ТЗ</strong>{{ entry.tz }}</div>
      <button class="suggest-toggle" @click="$emit('suggest', reference, entry.short)">Предложить правку / объяснение / ограничение</button>
    </div>
  </LabModal>
</template>
