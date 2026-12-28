<script setup lang="ts">
import type { LabEntries } from '../../types/lab'
defineProps<{ title: string; entries: LabEntries; highlighted: string[]; active: boolean }>()
defineEmits<{ open: [reference: string] }>()
</script>

<template>
  <aside class="column side" :class="{ active }">
    <h2>{{ title }}</h2>
    <button v-for="(entry, key) in entries" :key="key" class="item" :class="{ active: highlighted.includes(key) }" :title="entry.short" @click="$emit('open', key)">
      <span class="ref">[{{ key }}]</span>{{ entry.short }}
    </button>
  </aside>
</template>
