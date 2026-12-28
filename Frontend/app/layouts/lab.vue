<script setup lang="ts">
const { auth, authOpen, pending, error, restoreAuth, login, logout } = useLabAuth()
onMounted(restoreAuth)
</script>

<template>
  <div>
    <LabHeader :auth="auth" @auth="error = ''; authOpen = true" />
    <slot />
    <LabAuthModal v-if="authOpen" :auth="auth" :pending="pending" :error="error" @close="authOpen = false" @login="login" @logout="logout" />
  </div>
</template>
