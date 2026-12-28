<script setup lang="ts">
import homeCss from '../assets/css/home.css?raw'
import { routes } from '../data/main/routes'

useHead({ title: 'Gap Research Lab', htmlAttrs: { lang: 'ru' }, style: [{ innerHTML: homeCss }] })

const base = useRuntimeConfig().app.baseURL
const welcomeOpen = ref(false)
onMounted(() => { welcomeOpen.value = !localStorage.getItem('gapresearch.welcomeSeen') })
function closeWelcome() {
  welcomeOpen.value = false
  localStorage.setItem('gapresearch.welcomeSeen', '1')
}
</script>

<template>
  <div>
    <main class="hub-container">
      <h1 class="hub-title">Gap Research Lab</h1>
      <p class="hub-subtitle">Инженерная спецификация магии как технологии. Выберите путь: понять науку за фантастикой или помочь построить строгую спецификацию.</p>
      <div class="paths">
        <HomeRouteCard
          v-for="route in routes"
          :key="route.href"
          :href="`${base}${route.href}`"
          :icon="route.icon"
          :title="route.title"
          :description="route.description"
          :tag="route.tag"
        />
      </div>
    </main>
    <HomeWelcomeModal v-if="welcomeOpen" :lab-url="`${base}lab/`" @close="closeWelcome" />
  </div>
</template>
