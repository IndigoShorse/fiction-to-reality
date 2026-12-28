/// <reference types="node" />
import { env } from 'node:process'

// https://nuxt.com/docs/api/configuration/nuxt-config
export default defineNuxtConfig({
  modules: ['@pinia/nuxt'],
  compatibilityDate: '2025-07-15',
  devtools: { enabled: true },
  runtimeConfig: {
    public: {
      apiBase: '/api',
    },
  },
  app: { baseURL: env.BASE_URL || '/' },
  nitro: { prerender: { routes: ['/', '/lab/', '/lib/', '/lib/dvoe-menya/'] } }
})
