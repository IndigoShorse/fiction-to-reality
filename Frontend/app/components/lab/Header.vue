<script setup lang="ts">
import type { LabAuth } from '../../types/lab'
defineProps<{ auth: LabAuth | null }>()
defineEmits(['auth'])
const base = useRuntimeConfig().app.baseURL
</script>

<template>
  <header class="page-header">
    <div class="page-header-inner">
      <div class="page-header-title">
        <h1>Gap Research Lab</h1>
        <span class="page-header-version">v7.6 · Blueprint</span>
        <a :href="base" class="nav-link">← Hub</a>
        <a :href="`${base}lib/`" class="nav-link">Library</a>
        <span class="auth-status">{{ auth ? `вошли как ${auth.username}` : '' }}</span>
        <button class="auth-btn" :class="{ logged: auth }" @click="$emit('auth')">{{ auth ? 'Профиль' : 'Войти' }}</button>
      </div>
      <p class="page-header-lead">Инженерная спецификация магии как технологии. Мы не «объясняем» Гарри Поттера — мы достраиваем фантастический мир до строгости, достаточной, чтобы выявить гапы и сформулировать ТЗ для исследователей. Центр — тезисы концепта; края — два справочника: магиоведа (что это) и физика (почему так).</p>
      <div class="page-header-meta">
        <span><strong>Что это:</strong> портал с корневым документом (центр) и двумя справочниками — магиоведа (слева) и физика (справа).</span>
        <span><strong>Зачем:</strong> метод «гап → ТЗ» — описать → проверить → найти неописанное → дать задачу. Gap Research Lab — первый кейс; метод переносим.</span>
        <span><strong>Как читать:</strong> центр — тезисы; края — перекрёстные ссылки [M] и [F]. Наведение — тезис; клик — детали и ТЗ.</span>
      </div>
    </div>
  </header>
</template>
