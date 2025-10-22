/**
 * Local storage utilities
 */

const KEYS = {
  USER_ID: 'cogniverse_user_id',
  SESSION_ID: 'cogniverse_session_id',
  SELECTED_MODEL: 'cogniverse_selected_model',
  SETTINGS: 'cogniverse_settings'
}

export const storage = {
  // Get item from localStorage
  get(key, defaultValue = null) {
    try {
      const item = localStorage.getItem(key)
      return item ? JSON.parse(item) : defaultValue
    } catch (error) {
      console.error('Error reading from localStorage:', error)
      return defaultValue
    }
  },

  // Set item in localStorage
  set(key, value) {
    try {
      localStorage.setItem(key, JSON.stringify(value))
    } catch (error) {
      console.error('Error writing to localStorage:', error)
    }
  },

  // Remove item from localStorage
  remove(key) {
    try {
      localStorage.removeItem(key)
    } catch (error) {
      console.error('Error removing from localStorage:', error)
    }
  },

  // Clear all items
  clear() {
    try {
      localStorage.clear()
    } catch (error) {
      console.error('Error clearing localStorage:', error)
    }
  },

  // Specific getters/setters
  getUserId() {
    return this.get(KEYS.USER_ID, 'default_user')
  },

  setUserId(userId) {
    this.set(KEYS.USER_ID, userId)
  },

  getSessionId() {
    return this.get(KEYS.SESSION_ID, 'default_session')
  },

  setSessionId(sessionId) {
    this.set(KEYS.SESSION_ID, sessionId)
  },

  getSelectedModel() {
    return this.get(KEYS.SELECTED_MODEL, 'gemma3:4b')
  },

  setSelectedModel(model) {
    this.set(KEYS.SELECTED_MODEL, model)
  },

  getSettings() {
    return this.get(KEYS.SETTINGS, {})
  },

  setSettings(settings) {
    this.set(KEYS.SETTINGS, settings)
  }
}

export default storage

