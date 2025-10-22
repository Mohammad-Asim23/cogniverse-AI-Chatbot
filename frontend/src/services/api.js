import axios from 'axios'

const API_BASE = '/api'

// Create axios instance with default config
const apiClient = axios.create({
  baseURL: API_BASE,
  headers: {
    'Content-Type': 'application/json'
  }
})

// Document API
export const documentAPI = {
  async upload(file, category = null) {
    const formData = new FormData()
    formData.append('file', file)
    if (category) {
      formData.append('category', category)
    }
    
    const response = await axios.post(`${API_BASE}/documents/upload`, formData, {
      headers: {
        'Content-Type': 'multipart/form-data'
      }
    })
    return response.data
  },

  async list() {
    const response = await apiClient.get('/documents')
    return response.data.documents
  },

  async delete(documentId) {
    const response = await apiClient.delete(`/documents/${documentId}`)
    return response.data
  }
}

// Query API
export const queryAPI = {
  async send(query, model, userId, sessionId, role = 'general') {
    const response = await apiClient.post('/query', {
      query,
      model,
      user_id: userId,
      session_id: sessionId,
      role: role
    })
    return response.data
  },

  async stream(query, model, userId, sessionId, role = 'general') {
    return fetch(`${API_BASE}/query/stream`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json'
      },
      body: JSON.stringify({
        query,
        model,
        user_id: userId,
        session_id: sessionId,
        role: role,
        stream: true
      })
    })
  }
}

// System API
export const systemAPI = {
  async getModels() {
    const response = await apiClient.get('/models')
    return response.data
  },

  async getStats() {
    const response = await apiClient.get('/stats')
    return response.data
  },

  async clearMemory(userId, sessionId) {
    const response = await apiClient.delete(`/memory/${userId}/${sessionId}`)
    return response.data
  },

  async healthCheck() {
    const response = await apiClient.get('/health')
    return response.data
  }
}

// Chat Session API (v2.0)
export const chatAPI = {
  async createChat(userId, model, role, name = 'New Chat') {
    const response = await apiClient.post(`/chats/new?user_id=${userId}&model=${model}&role=${role}&name=${encodeURIComponent(name)}`)
    return response.data
  },

  async listChats(userId, limit = 50) {
    const response = await apiClient.get(`/chats/list?user_id=${userId}&limit=${limit}`)
    return response.data.chats
  },

  async getChat(sessionId) {
    const response = await apiClient.get(`/chats/${sessionId}`)
    return response.data
  },

  async updateChat(sessionId, name) {
    const response = await apiClient.put(`/chats/${sessionId}?name=${encodeURIComponent(name)}`)
    return response.data
  },

  async deleteChat(sessionId) {
    const response = await apiClient.delete(`/chats/${sessionId}`)
    return response.data
  }
}

export default {
  document: documentAPI,
  query: queryAPI,
  system: systemAPI,
  chat: chatAPI
}

