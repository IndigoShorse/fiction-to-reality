<script setup lang="ts">
const { auth, authOpen, restoreAuth, login, logout } = useLabAuth()
onMounted(restoreAuth)
</script>

<template>
  <div>
    <LabHeader :auth="auth" @auth="authOpen = true" />
    <slot />
    <LabAuthModal v-if="authOpen" :auth="auth" @close="authOpen = false" @login="login" @logout="logout" />
  </div>
</template>
