<script setup lang="ts">
const emit = defineEmits(['close'])
function onKeydown(event: KeyboardEvent) { if (event.key === 'Escape') emit('close') }
onMounted(() => document.addEventListener('keydown', onKeydown))
onBeforeUnmount(() => document.removeEventListener('keydown', onKeydown))
</script>

<template>
  <div class="modal-overlay show" @click.self="$emit('close')">
    <div class="modal" role="dialog" aria-modal="true">
      <button class="close" aria-label="Закрыть" @click="$emit('close')">&times;</button>
      <slot />
    </div>
  </div>
</template>
