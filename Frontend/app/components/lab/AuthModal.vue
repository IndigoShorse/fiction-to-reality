<script setup lang="ts">
import type { LabAuth } from '../../types/lab'
defineProps<{ auth: LabAuth | null; pending: boolean; error: string }>()
const emit = defineEmits<{ close: []; login: [username: string, password: string]; logout: [] }>()
const username = ref('')
const password = ref('')
function login() {
  if (!username.value.trim() || !password.value) return
  emit('login', username.value.trim(), password.value)
}
</script>

<template>
  <LabModal class="auth-dialog" @close="$emit('close')">
    <div class="auth-modal">
      <h3>{{ auth ? 'Профиль' : 'Вход' }}</h3>
      <form class="modal-body" @submit.prevent="login">
        <template v-if="!auth">
          <label for="auth-username">Логин</label>
          <input id="auth-username" v-model="username" type="text" autocomplete="username" required>
          <label for="auth-password">Пароль</label>
          <input id="auth-password" v-model="password" type="password" autocomplete="current-password" required>
        </template>
        <p v-else>{{ auth.username }}</p>
        <p v-if="error" class="auth-error" role="alert">{{ error }}</p>
        <div class="auth-actions">
          <button v-if="!auth" class="primary" type="submit" :disabled="pending">{{ pending ? 'Вход…' : 'Войти' }}</button>
          <button v-else type="button" :disabled="pending" @click="$emit('logout')">{{ pending ? 'Выход…' : 'Выйти' }}</button>
        </div>
      </form>
    </div>
  </LabModal>
</template>
