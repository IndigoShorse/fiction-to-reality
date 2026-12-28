import type { LabAuth } from '../types/lab'

export function useLabAuth() {
  const auth = useState<LabAuth | null>('lab-auth', () => null)
  const authOpen = useState('lab-auth-open', () => false)

  function restoreAuth() {
    try { auth.value = JSON.parse(localStorage.getItem('gapresearch.auth') || 'null') } catch { auth.value = null }
  }
  function setAuth(value: LabAuth | null) {
    auth.value = value
    if (value) localStorage.setItem('gapresearch.auth', JSON.stringify(value))
    else localStorage.removeItem('gapresearch.auth')
  }
  function login(value: LabAuth) { setAuth(value); authOpen.value = false }
  function logout() { setAuth(null); authOpen.value = false }

  return { auth, authOpen, restoreAuth, setAuth, login, logout }
}
