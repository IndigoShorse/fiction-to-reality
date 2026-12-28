import type { LabAuth } from '../types/lab'

function errorMessage(error: unknown): string {
  const status = (error as { statusCode?: number }).statusCode
  if (status === 401) return 'Неверный логин или пароль.'
  if (status === 429) return 'Слишком много попыток входа. Попробуйте позже.'
  return 'Не удалось связаться с сервером. Попробуйте ещё раз.'
}

export function useLabAuth() {
  const api = useApi()
  const auth = useState<LabAuth | null>('lab-auth', () => null)
  const authOpen = useState('lab-auth-open', () => false)
  const pending = useState('lab-auth-pending', () => false)
  const error = useState('lab-auth-error', () => '')

  async function restoreAuth() {
    localStorage.removeItem('gapresearch.auth')
    try {
      auth.value = await api<LabAuth>('/auth/me')
    } catch (cause) {
      auth.value = null
      if ((cause as { statusCode?: number }).statusCode !== 401) error.value = errorMessage(cause)
    }
  }

  async function login(username: string, password: string) {
    error.value = ''
    pending.value = true
    try {
      auth.value = await api<LabAuth>('/auth/login', { method: 'POST', body: { username, password } })
      authOpen.value = false
    } catch (cause) {
      error.value = errorMessage(cause)
    } finally {
      pending.value = false
    }
  }

  async function logout() {
    error.value = ''
    pending.value = true
    try {
      await api('/auth/logout', { method: 'POST' })
      auth.value = null
      authOpen.value = false
    } catch (cause) {
      error.value = errorMessage(cause)
    } finally {
      pending.value = false
    }
  }

  return { auth, authOpen, pending, error, restoreAuth, login, logout }
}
