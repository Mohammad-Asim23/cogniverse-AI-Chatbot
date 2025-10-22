/**
 * Authentication Store - Pinia
 * Manages user authentication state and JWT tokens
 */

import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

const API_BASE = 'http://localhost:8000'

export const useAuthStore = defineStore('auth', () => {
  // State
  const user = ref(null)
  const token = ref(localStorage.getItem('token'))
  const refreshToken = ref(localStorage.getItem('refreshToken'))
  const loading = ref(false)
  const error = ref(null)

  // Computed
  const isAuthenticated = computed(() => !!token.value)
  const userEmail = computed(() => user.value?.email || '')
  const userName = computed(() => user.value?.username || '')

  // Actions
  async function register(userData) {
    loading.value = true
    error.value = null

    try {
      const response = await fetch(`${API_BASE}/api/auth/register`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify(userData),
      })

      const data = await response.json()

      if (!response.ok) {
        let errorMsg = 'Registration failed'
        
        // Handle different error formats
        if (data.detail) {
          if (Array.isArray(data.detail) && data.detail.length > 0) {
            errorMsg = data.detail[0].msg || data.detail[0] || 'Registration failed'
          } else if (typeof data.detail === 'string') {
            errorMsg = data.detail
          }
        } else if (data.message) {
          errorMsg = data.message
        }
        
        throw new Error(errorMsg)
      }

      // Auto-login after successful registration
      await login(userData.email, userData.password)

      return { success: true }
    } catch (err) {
      // Better error handling
      let errorMessage = 'Registration failed. Please try again.'
      
      if (err.message) {
        errorMessage = err.message
      } else if (err.response?.data?.detail) {
        errorMessage = err.response.data.detail
      } else if (typeof err === 'string') {
        errorMessage = err
      }
      
      error.value = errorMessage
      throw new Error(errorMessage)
    } finally {
      loading.value = false
    }
  }

  async function login(email, password) {
    loading.value = true
    error.value = null

    try {
      const response = await fetch(`${API_BASE}/api/auth/login`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ email, password }),
      })

      const data = await response.json()

      if (!response.ok) {
        throw new Error(data.detail || 'Login failed')
      }

      // Store tokens
      token.value = data.access_token
      refreshToken.value = data.refresh_token
      localStorage.setItem('token', data.access_token)
      localStorage.setItem('refreshToken', data.refresh_token)

      // Fetch user profile
      await fetchUser()

      return { success: true }
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  async function fetchUser() {
    if (!token.value) return

    try {
      const response = await fetch(`${API_BASE}/api/auth/me`, {
        headers: {
          Authorization: `Bearer ${token.value}`,
        },
      })

      if (response.ok) {
        user.value = await response.json()
      } else if (response.status === 401) {
        // Token expired, try to refresh
        await refresh()
      }
    } catch (err) {
      console.error('Failed to fetch user:', err)
    }
  }

  async function refresh() {
    if (!refreshToken.value) {
      logout()
      return
    }

    try {
      const response = await fetch(`${API_BASE}/api/auth/refresh`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({ refresh_token: refreshToken.value }),
      })

      const data = await response.json()

      if (response.ok) {
        token.value = data.access_token
        refreshToken.value = data.refresh_token
        localStorage.setItem('token', data.access_token)
        localStorage.setItem('refreshToken', data.refresh_token)
        await fetchUser()
      } else {
        logout()
      }
    } catch (err) {
      console.error('Token refresh failed:', err)
      logout()
    }
  }

  async function updateProfile(updates) {
    loading.value = true
    error.value = null

    try {
      const response = await fetch(`${API_BASE}/api/auth/me`, {
        method: 'PUT',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token.value}`,
        },
        body: JSON.stringify(updates),
      })

      if (!response.ok) {
        const data = await response.json()
        throw new Error(data.detail || 'Update failed')
      }

      user.value = await response.json()
      return { success: true }
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  async function changePassword(oldPassword, newPassword) {
    loading.value = true
    error.value = null

    try {
      const response = await fetch(`${API_BASE}/api/auth/change-password`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token.value}`,
        },
        body: JSON.stringify({
          old_password: oldPassword,
          new_password: newPassword,
        }),
      })

      if (!response.ok) {
        const data = await response.json()
        throw new Error(data.detail || 'Password change failed')
      }

      return { success: true }
    } catch (err) {
      error.value = err.message
      throw err
    } finally {
      loading.value = false
    }
  }

  function logout() {
    user.value = null
    token.value = null
    refreshToken.value = null
    localStorage.removeItem('token')
    localStorage.removeItem('refreshToken')
  }

  // Initialize - fetch user if token exists
  if (token.value) {
    fetchUser()
  }

  return {
    // State
    user,
    token,
    loading,
    error,
    // Computed
    isAuthenticated,
    userEmail,
    userName,
    // Actions
    register,
    login,
    logout,
    fetchUser,
    refresh,
    updateProfile,
    changePassword,
  }
})

