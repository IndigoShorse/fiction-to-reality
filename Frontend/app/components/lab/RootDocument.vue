<script setup lang="ts">
import type { LabSection, SuggestionPosition } from '../../types/lab'
defineProps<{ sections: LabSection[]; active: boolean }>()
defineEmits<{ highlight: [references: string[]]; open: [reference: string]; suggest: [reference: string, label: string, position?: SuggestionPosition] }>()
</script>

<template>
  <main class="column center" :class="{ active }">
    <h1>Корневой документ</h1>
    <div class="subtitle">тезисы 0–4 · перекрёстные ссылки [M]/[F]</div>
    <button class="suggest-thesis-btn" @click="$emit('suggest', 'NEW_THESIS', '', 'top')">+ Предложить тезис (в начало)</button>
    <div v-for="section in sections" :key="section.num" class="section">
      <span class="num">{{ section.num }}</span><button class="title" @click="$emit('highlight', section.refs)">{{ section.title }}</button>
      <div class="body">{{ section.body }}</div>
      <div class="refs"><button v-for="reference in section.refs" :key="reference" @click="$emit('open', reference)">[{{ reference }}]</button></div>
      <button class="suggest-toggle" @click="$emit('suggest', section.refs[0] || section.num, section.title)">Предложить правку / объяснение / ограничение</button>
    </div>
    <button class="suggest-thesis-btn bottom" @click="$emit('suggest', 'NEW_THESIS', '', 'bottom')">+ Предложить тезис (в конец)</button>
  </main>
</template>
