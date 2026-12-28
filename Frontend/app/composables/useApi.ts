import type { FetchOptions } from 'ofetch'

type ApiRequestOptions = Omit<FetchOptions, 'method'> & {
  method?: 'GET' | 'POST' | 'PUT' | 'PATCH' | 'DELETE' | 'HEAD' | 'OPTIONS'
}

const csrfRequests = new WeakMap<object, Promise<string>>()
const refreshRequests = new WeakMap<object, Promise<void>>()

function getCsrfCookie(): string | undefined {
  if (import.meta.server) return undefined
  const prefix = 'f2r_csrf='
  const entry = document.cookie.split('; ').find(cookie => cookie.startsWith(prefix))
  return entry ? decodeURIComponent(entry.slice(prefix.length)) : undefined
}

export function useApi() {
  const config = useRuntimeConfig()
  const app = useNuxtApp()
  const baseURL = config.public.apiBase

  async function csrfToken(): Promise<string> {
    const existing = getCsrfCookie()
    if (existing) return existing
    let pending = csrfRequests.get(app)
    if (!pending) {
      pending = $fetch<{ csrf_token: string }>('/auth/csrf', { baseURL, credentials: 'same-origin' })
        .then(result => result.csrf_token)
        .finally(() => csrfRequests.delete(app))
      csrfRequests.set(app, pending)
    }
    return pending
  }

  async function request<T>(path: string, options: ApiRequestOptions = {}, retry = true): Promise<T> {
    const method = (options.method || 'GET').toUpperCase()
    const headers = new Headers(options.headers)
    if (!['GET', 'HEAD', 'OPTIONS'].includes(method)) {
      headers.set('X-CSRF-Token', await csrfToken())
    }
    try {
      return await $fetch<T>(path, { ...options, headers, baseURL, credentials: 'same-origin' })
    } catch (error: unknown) {
      const status = (error as { statusCode?: number }).statusCode
      if (status !== 401 || !retry || path.startsWith('/auth/login') || path.startsWith('/auth/refresh') || path.startsWith('/auth/logout')) {
        throw error
      }
      let pending = refreshRequests.get(app)
      if (!pending) {
        pending = request('/auth/refresh', { method: 'POST' }, false)
          .then(() => undefined)
          .finally(() => refreshRequests.delete(app))
        refreshRequests.set(app, pending)
      }
      await pending
      return request<T>(path, options, false)
    }
  }

  return request
}
