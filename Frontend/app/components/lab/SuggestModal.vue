<script setup lang="ts">
import type { LabAuth, LabSuggestion, SuggestionPosition, SuggestionTarget, SuggestionType } from '../../types/lab'
const props = defineProps<{ target: SuggestionTarget; auth: LabAuth | null }>()
const emit = defineEmits(['close', 'login', 'guest'])
const type = ref<SuggestionType>(props.target.position ? 'new-thesis' : 'fix')
const position = ref<SuggestionPosition>(props.target.position || 'top')
const text = ref('')
const message = ref('')
const authRequired = ref(false)

function save() {
  if (!props.auth) { authRequired.value = true; return }
  const value = text.value.trim()
  if (!value) { message.value = 'Введите текст'; return }
  let suggestions: LabSuggestion[] = []
  try {
    const stored = JSON.parse(localStorage.getItem('gapresearch.suggestions') || '[]')
    if (Array.isArray(stored)) suggestions = stored
  } catch {}
  const item: LabSuggestion = { ref: props.target.ref, type: type.value, text: value, ts: Date.now() }
  if (type.value === 'new-thesis') item.position = position.value
  suggestions.push(item)
  localStorage.setItem('gapresearch.suggestions', JSON.stringify(suggestions))
  message.value = `Сохранено локально (${suggestions.length})`
  text.value = ''
}

function guest() { emit('guest'); authRequired.value = false }
</script>

<template>
  <LabModal @close="$emit('close')">
    <h3>{{ target.position ? 'Предложить новый тезис' : `Предложить: ${target.label}` }}</h3>
    <span class="modal-ref">{{ target.position ? '[новый тезис]' : `[${target.ref}]` }}</span>
    <div class="modal-body">
      <div class="suggest-box open">
        <div class="suggest-types">
          <label><input v-model="type" type="radio" value="fix"> Правка</label>
          <label><input v-model="type" type="radio" value="explain"> Объяснение</label>
          <label><input v-model="type" type="radio" value="limit"> Ограничение</label>
          <label><input v-model="type" type="radio" value="new-thesis"> Новый тезис</label>
        </div>
        <div v-if="target.position" class="suggest-position">
          <label><input v-model="position" type="radio" value="top"> В начало ROOT</label>
          <label><input v-model="position" type="radio" value="bottom"> В конец ROOT</label>
        </div>
        <textarea v-model="text" placeholder="Что именно поправить / объяснить / ограничить / добавить?" />
        <div class="suggest-actions">
          <button class="primary" @click="save">Сохранить (локально)</button>
          <button @click="$emit('close')">Отмена</button>
          <span class="suggest-msg">{{ message }}</span>
        </div>
        <div v-if="authRequired" class="auth-required show">
          Чтобы предложить, нужно войти.
          <button @click="$emit('login')">Войти</button>
          <button style="background:var(--ink-soft)" @click="guest">Гость</button>
        </div>
      </div>
    </div>
  </LabModal>
</template>
