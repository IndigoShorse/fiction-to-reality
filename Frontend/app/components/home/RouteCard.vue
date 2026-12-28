<script setup lang="ts">
defineProps<{
  href: string
  icon: string
  title: string
  description: string
  tag: string
}>()
</script>

<template>
  <a :href="href" class="path-card">
    <div class="path-icon">{{ icon }}</div>
    <div class="path-title">{{ title }}</div>
    <div class="path-desc">{{ description }}</div>
    <div class="path-tag">{{ tag }}</div>
  </a>
</template>
