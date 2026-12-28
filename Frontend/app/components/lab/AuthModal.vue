<script setup lang="ts">
import type { LabAuth } from '../../types/lab'
defineProps<{ auth: LabAuth | null }>()
const emit = defineEmits<{ close: []; login: [auth: LabAuth]; logout: [] }>()
const email = ref('')
const name = ref('')
function login(registered = false) {
  const address = email.value.trim()
  if (!address) { window.alert('Введите email'); return }
  emit('login', { email: address, name: name.value.trim() || address, ...(registered ? { registered: true } : {}) })
}
</script>

<template>
  <LabModal class="auth-dialog" @close="$emit('close')">
    <div class="auth-modal">
      <h3>Вход</h3>
      <span class="modal-ref">заглушка · без бэкенда · данные в localStorage</span>
      <div class="modal-body">
        <label for="auth-email">Email</label>
        <input id="auth-email" v-model="email" type="email" placeholder="you@example.com" autocomplete="off">
        <label for="auth-name">Имя (для отображения)</label>
        <input id="auth-name" v-model="name" type="text" placeholder="Как к вам обращаться" autocomplete="off">
        <div class="auth-actions">
          <template v-if="!auth">
            <button class="primary" @click="login()">Войти</button>
            <button @click="login(true)">Зарегистрироваться</button>
            <button @click="$emit('login', { email: '', name: 'гость', guest: true })">Войти гостем</button>
          </template>
          <button v-else @click="$emit('logout')">Выйти</button>
        </div>
      </div>
    </div>
  </LabModal>
</template>
