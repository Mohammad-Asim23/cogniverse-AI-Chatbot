<template>
  <div class="h-screen flex flex-col bg-gradient-to-br from-slate-50 to-slate-100">
    <!-- Sidebar Toggle Button (Mobile) -->
    <button
      v-if="!showSidebar"
      @click="showSidebar = true"
      class="fixed top-20 left-4 z-50 lg:hidden bg-purple-600 text-white p-3 rounded-full shadow-lg"
    >
      <svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 6h16M4 12h16M4 18h16" />
      </svg>
    </button>
    
    <!-- Header -->
    <header class="bg-gradient-to-r from-indigo-600 via-purple-600 to-pink-600 text-white shadow-xl">
      <div class="container mx-auto px-6 py-5">
        <div class="flex items-center justify-between">
          <div class="flex items-center space-x-4">
            <div class="w-12 h-12 bg-white rounded-xl flex items-center justify-center shadow-lg transform hover:scale-105 transition-transform">
              <span class="text-3xl">🧠</span>
            </div>
            <div>
              <h1 class="text-3xl font-bold tracking-tight">Cogniverse</h1>
              <p class="text-sm text-purple-100">Intelligent Contextual Assistant v2.0</p>
            </div>
          </div>
          
          <div class="flex items-center gap-4">
            <!-- Role Selector -->
            <div class="relative">
              <select
                v-model="selectedRole"
                @change="handleRoleChange"
                class="appearance-none bg-white/20 backdrop-blur-sm text-white px-4 py-2 pr-10 rounded-lg border border-white/30 focus:outline-none focus:ring-2 focus:ring-white/50 cursor-pointer hover:bg-white/30 transition-colors"
              >
                <option value="general" class="text-gray-800">💬 General Assistant</option>
                <option value="research" class="text-gray-800">🔬 Research Expert</option>
                <option value="tutor" class="text-gray-800">👨‍🏫 AI Tutor</option>
                <option value="analyst" class="text-gray-800">📊 Data Analyst</option>
                <option value="creative" class="text-gray-800">🎨 Creative Writer</option>
                <option value="healthcare" class="text-gray-800">⚕️ Healthcare Assistant</option>
                <option value="code" class="text-gray-800">💻 Code Assistant</option>
                <option value="legal" class="text-gray-800">⚖️ Legal Advisor</option>
                <option value="business" class="text-gray-800">💼 Business Consultant</option>
                <option value="academic" class="text-gray-800">🎓 Academic Researcher</option>
              </select>
              <div class="absolute right-3 top-1/2 -translate-y-1/2 pointer-events-none">
                <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </div>
            </div>
            
            <button 
              @click="showSettings = !showSettings"
              class="px-5 py-2 bg-white/20 backdrop-blur-sm hover:bg-white/30 rounded-lg transition-all border border-white/30 font-medium"
            >
              ⚙️ Settings
            </button>

            <!-- User Profile Dropdown -->
            <div class="relative">
              <button
                @click="showUserMenu = !showUserMenu"
                class="flex items-center gap-2 px-4 py-2 bg-white/20 backdrop-blur-sm hover:bg-white/30 rounded-lg transition-all border border-white/30"
              >
                <div class="w-8 h-8 bg-white rounded-full flex items-center justify-center text-purple-600 font-bold">
                  {{ userInitials }}
                </div>
                <svg class="w-4 h-4 text-white" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
                </svg>
              </button>

              <!-- Dropdown Menu -->
              <div
                v-if="showUserMenu"
                class="absolute right-0 mt-2 w-56 bg-white rounded-lg shadow-xl border border-gray-200 py-2 z-50"
              >
                <div class="px-4 py-3 border-b border-gray-100">
                  <p class="text-sm font-medium text-gray-900">{{ userName || 'User' }}</p>
                  <p class="text-xs text-gray-500">{{ userEmail || 'user@example.com' }}</p>
                </div>
                <button
                  @click="handleLogout"
                  class="w-full text-left px-4 py-2 text-sm text-red-600 hover:bg-red-50 flex items-center gap-2"
                >
                  <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                    <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17 16l4-4m0 0l-4-4m4 4H7m6 4v1a3 3 0 01-3 3H6a3 3 0 01-3-3V7a3 3 0 013-3h4a3 3 0 013 3v1" />
                  </svg>
                  Logout
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </header>

    <!-- Main Layout with Sidebar -->
    <div class="flex-1 flex overflow-hidden">
      <!-- Chat Sidebar -->
      <ChatSidebar
        v-if="showSidebar"
        :chats="chatsList"
        :current-chat-id="currentChatId"
        @new-chat="createNewChat"
        @select-chat="selectChat"
        @delete-chat="deleteChat"
        class="flex-shrink-0"
      />
      
      <!-- Main Chat Area -->
      <div class="flex-1 container mx-auto px-6 py-8 flex flex-col overflow-hidden max-w-5xl">
      <main class="flex-1 flex flex-col bg-white rounded-2xl shadow-2xl overflow-hidden">
        <!-- Messages -->
        <div ref="messagesContainer" class="flex-1 overflow-y-auto p-8 space-y-6">
          <!-- Welcome Message -->
          <div v-if="messages.length === 0" class="h-full flex items-center justify-center">
            <div class="text-center max-w-2xl">
              <div class="text-7xl mb-6">✨</div>
              <h2 class="text-3xl font-bold text-gray-800 mb-4">
                Welcome to Cogniverse v2.0
              </h2>
              <p class="text-lg text-gray-600 mb-6">
                Your intelligent AI assistant with contextual understanding
              </p>
              <div class="grid grid-cols-2 gap-4 text-left">
                <div class="p-4 bg-gradient-to-br from-blue-50 to-blue-100 rounded-xl">
                  <div class="text-2xl mb-2">💡</div>
                  <p class="text-sm font-semibold text-gray-800">Ask Anything</p>
                  <p class="text-xs text-gray-600">No need to upload documents</p>
                </div>
                <div class="p-4 bg-gradient-to-br from-purple-50 to-purple-100 rounded-xl">
                  <div class="text-2xl mb-2">🧠</div>
                  <p class="text-sm font-semibold text-gray-800">Smart Reasoning</p>
                  <p class="text-xs text-gray-600">Contextual understanding</p>
                </div>
                <div class="p-4 bg-gradient-to-br from-pink-50 to-pink-100 rounded-xl">
                  <div class="text-2xl mb-2">📚</div>
                  <p class="text-sm font-semibold text-gray-800">Memory Powered</p>
                  <p class="text-xs text-gray-600">Remembers conversations</p>
                </div>
                <div class="p-4 bg-gradient-to-br from-indigo-50 to-indigo-100 rounded-xl">
                  <div class="text-2xl mb-2">🎯</div>
                  <p class="text-sm font-semibold text-gray-800">Role-Based</p>
                  <p class="text-xs text-gray-600">Adapts to your needs</p>
                </div>
              </div>
              <div class="mt-8">
                <p class="text-sm text-gray-500 mb-3">Try asking:</p>
                <div class="flex flex-wrap gap-2 justify-center">
                  <button
                    v-for="example in exampleQuestions"
                    :key="example"
                    @click="askExample(example)"
                    class="px-4 py-2 bg-gray-100 hover:bg-gray-200 rounded-lg text-sm text-gray-700 transition-colors"
                  >
                    {{ example }}
                  </button>
                </div>
              </div>
            </div>
          </div>

          <!-- Messages -->
          <ChatMessage
            v-for="(message, index) in messages"
            :key="index"
            :message="message"
            :show-technical="false"
          />

          <!-- Loading indicator -->
          <LoadingIndicator v-if="loading" />
          
          <!-- Suggested Questions -->
          <div v-if="suggestedQuestions.length > 0 && !loading" class="flex flex-wrap gap-2 px-4">
            <button
              v-for="(question, idx) in suggestedQuestions"
              :key="idx"
              @click="askExample(question)"
              class="px-3 py-2 bg-gradient-to-r from-blue-50 to-purple-50 hover:from-blue-100 hover:to-purple-100 rounded-lg text-sm text-gray-700 border border-blue-200 transition-all"
            >
              💡 {{ question }}
            </button>
          </div>
        </div>

        <!-- Input Area -->
        <div class="border-t border-gray-200 p-6 bg-gradient-to-r from-gray-50 to-gray-100">
          <div class="flex gap-3 mb-3">
            <input
              v-model="queryText"
              @keypress.enter="sendQuery"
              type="text"
              placeholder="Ask me anything... I can reason, remember, and help you explore ideas."
              class="flex-1 px-5 py-4 border-2 border-gray-300 rounded-xl focus:outline-none focus:ring-2 focus:ring-purple-500 focus:border-transparent transition-all text-gray-800 placeholder-gray-400"
              :disabled="loading"
            />
            <button
              @click="sendQuery"
              :disabled="loading || !queryText.trim()"
              class="px-8 py-4 bg-gradient-to-r from-purple-600 to-pink-600 text-white rounded-xl hover:from-purple-700 hover:to-pink-700 disabled:from-gray-300 disabled:to-gray-400 disabled:cursor-not-allowed transition-all shadow-lg hover:shadow-xl transform hover:scale-105 disabled:transform-none font-semibold"
            >
              {{ loading ? '⏳ Thinking...' : '✨ Send' }}
            </button>
          </div>
          
          <div class="flex items-center justify-between text-sm">
            <div class="flex items-center gap-4 text-gray-600">
              <span class="flex items-center gap-2">
                <span class="w-2 h-2 bg-green-500 rounded-full animate-pulse"></span>
                {{ selectedModel }}
              </span>
              <span class="text-gray-400">•</span>
              <span>{{ getRoleDescription(selectedRole) }}</span>
            </div>
            <button 
              @click="clearChat" 
              class="text-purple-600 hover:text-purple-800 font-medium transition-colors"
            >
              🗑️ Clear Chat
            </button>
          </div>
        </div>
      </main>
      </div>
    </div>

    <!-- Settings Modal -->
    <SettingsModal
      :show="showSettings"
      :selected-model="selectedModel"
      :available-models="availableModels"
      :user-id="userId"
      :session-id="sessionId"
      @close="showSettings = false"
      @update:selectedModel="updateSelectedModel"
      @update:userId="updateUserId"
      @update:sessionId="updateSessionId"
    />
  </div>
</template>

<script>
import { ref, computed, onMounted, nextTick } from 'vue'
import { useRouter } from 'vue-router'
import { useAuthStore } from './stores/authStore'
import ChatMessage from './components/ChatMessage.vue'
import ChatSidebar from './components/ChatSidebar.vue'
import SettingsModal from './components/SettingsModal.vue'
import LoadingIndicator from './components/LoadingIndicator.vue'
import api from './services/api'
import { storage } from './utils/storage'

export default {
  name: 'App',
  
  components: {
    ChatMessage,
    ChatSidebar,
    SettingsModal,
    LoadingIndicator
  },
  
  setup() {
    // Auth and Router
    const router = useRouter()
    const authStore = useAuthStore()
    
    // User state
    const showUserMenu = ref(false)
    const userName = computed(() => authStore.user?.full_name || authStore.user?.username || 'User')
    const userEmail = computed(() => authStore.user?.email || 'user@example.com')
    const userInitials = computed(() => {
      const name = userName.value
      if (name === 'User') return '?'
      const parts = name.split(' ')
      if (parts.length >= 2) {
        return (parts[0][0] + parts[1][0]).toUpperCase()
      }
      return name.substring(0, 2).toUpperCase()
    })

    // Logout function
    const handleLogout = () => {
      if (confirm('Are you sure you want to logout?')) {
        authStore.logout()
        router.push('/login')
      }
    }

    // State
    const messages = ref([])
    const loading = ref(false)
    const showSettings = ref(false)
    const showSidebar = ref(true) // v2.0: Sidebar visibility
    const chatsList = ref([]) // v2.0: List of all chats
    const currentChatId = ref(null) // v2.0: Current active chat
    const selectedModel = ref(storage.getSelectedModel() || 'gemma3:4b') // Default to gemma3:4b
    const selectedRole = ref(storage.get('selected_role', 'general') || 'general') // Default to general
    const availableModels = ref([])
    const userId = ref(storage.getUserId())
    const sessionId = ref(storage.getSessionId())
    const messagesContainer = ref(null)
    const queryText = ref('')
    const suggestedQuestions = ref([])
    const isLoadingHistory = ref(false) // v2.0: Loading chat history

    const exampleQuestions = [
      "Explain quantum computing simply",
      "What's the latest in AI research?",
      "Help me understand transformers"
    ]

    // Fetch available models
    const fetchModels = async () => {
      try {
        const models = await api.system.getModels()
        availableModels.value = models
        
        if (models.length > 0) {
          const available = models.find(m => m.available)
          if (available && !selectedModel.value) {
            selectedModel.value = available.name
            storage.setSelectedModel(available.name)
          }
        }
      } catch (error) {
        console.error('Error fetching models:', error)
      }
    }

    // Send query with enhanced context
    const sendQuery = async () => {
      if (!queryText.value.trim() || loading.value) return

      const query = queryText.value.trim()
      queryText.value = ''

      // Add user message
      messages.value.push({
        role: 'user',
        content: query
      })

      scrollToBottom()
      loading.value = true

      try {
        // Send query with role parameter (backend handles role-based prompting)
        const response = await api.query.send(
          query,
          selectedModel.value,
          userId.value,
          sessionId.value,
          selectedRole.value
        )

        // Add assistant message (simplified - no technical details)
        messages.value.push({
          role: 'assistant',
          content: response.answer,
          sources: response.sources || [],
          confidence: response.confidence_score
        })

        // Use suggestions from backend response
        if (response.suggestions && response.suggestions.length > 0) {
          suggestedQuestions.value = response.suggestions
        } else {
          // Fallback to local generation if backend doesn't provide suggestions
          generateSuggestedQuestions(query, response.answer)
        }

        scrollToBottom()
      } catch (error) {
        console.error('Error sending query:', error)
        messages.value.push({
          role: 'assistant',
          content: "I apologize, but I encountered an issue processing your request. Please try again or rephrase your question."
        })
      } finally {
        loading.value = false
      }
    }

    // Generate suggested follow-up questions
    const generateSuggestedQuestions = (query, answer) => {
      // Simple heuristic-based suggestions (can be enhanced with LLM later)
      const suggestions = []
      
      if (query.toLowerCase().includes('what') || query.toLowerCase().includes('explain')) {
        suggestions.push("Can you provide an example?")
        suggestions.push("How does this work in practice?")
      }
      
      if (query.toLowerCase().includes('how')) {
        suggestions.push("What are the alternatives?")
        suggestions.push("Why is this approach used?")
      }
      
      suggestions.push("Tell me more about this")
      
      suggestedQuestions.value = suggestions.slice(0, 3)
    }

    // Ask example question
    const askExample = (question) => {
      queryText.value = question
      sendQuery()
    }

    // Clear chat
    const clearChat = async () => {
      if (!confirm('Clear conversation history?')) return
      
      messages.value = []
      suggestedQuestions.value = []
      
      try {
        await api.system.clearMemory(userId.value, sessionId.value)
      } catch (error) {
        console.error('Error clearing memory:', error)
      }
    }

    // Handle role change - create new chat session
    const handleRoleChange = async () => {
      storage.set('selected_role', selectedRole.value)
      
      // Create new chat session when role changes
      if (messages.value.length > 0) {
        try {
          const newChat = await api.chat.createChat(
            userId.value,
            selectedModel.value,
            selectedRole.value,
            `${getRoleDescription(selectedRole.value)} Chat`
          )
          
          // Add to list and select it
          chatsList.value.unshift(newChat)
          currentChatId.value = newChat.id
          sessionId.value = newChat.id
          storage.setSessionId(newChat.id)
          
          // Clear current chat and start fresh
          messages.value = []
          suggestedQuestions.value = []
          
          messages.value.push({
            role: 'system',
            content: `🎭 Started new chat with ${getRoleDescription(selectedRole.value)} mode`
          })
        } catch (error) {
          console.error('Error creating new chat:', error)
          // Fallback to just showing message
          messages.value.push({
            role: 'system',
            content: `🎭 Switched to ${getRoleDescription(selectedRole.value)} mode`
          })
        }
      }
    }

    // Get role description
    const getRoleDescription = (role) => {
      const descriptions = {
        general: 'General Assistant',
        research: 'Research Expert Mode',
        tutor: 'AI Tutor Mode',
        analyst: 'Data Analyst Mode',
        creative: 'Creative Writer Mode',
        healthcare: 'Healthcare Assistant',
        code: 'Code Assistant',
        legal: 'Legal Advisor',
        business: 'Business Consultant',
        academic: 'Academic Researcher'
      }
      return descriptions[role] || 'General Assistant'
    }

    // Update selected model - create new chat session
    const updateSelectedModel = async (model) => {
      selectedModel.value = model
      storage.setSelectedModel(model)
      
      // Create new chat session when model changes
      if (messages.value.length > 0) {
        try {
          const newChat = await api.chat.createChat(
            userId.value,
            model,
            selectedRole.value,
            `${model} Chat`
          )
          
          // Add to list and select it
          chatsList.value.unshift(newChat)
          currentChatId.value = newChat.id
          sessionId.value = newChat.id
          storage.setSessionId(newChat.id)
          
          // Clear current chat and start fresh
          messages.value = []
          suggestedQuestions.value = []
          
          messages.value.push({
            role: 'system',
            content: `🔄 Started new chat with ${model}`
          })
        } catch (error) {
          console.error('Error creating new chat:', error)
        }
      }
    }

    // Update user ID
    const updateUserId = (id) => {
      userId.value = id
      storage.setUserId(id)
    }

    // Update session ID
    const updateSessionId = (id) => {
      sessionId.value = id
      storage.setSessionId(id)
    }

    // Scroll to bottom
    const scrollToBottom = async () => {
      await nextTick()
      if (messagesContainer.value) {
        messagesContainer.value.scrollTop = messagesContainer.value.scrollHeight
      }
    }

    // ========== v2.0: Chat Management ==========
    
    // Fetch all chats for current user
    const fetchChats = async () => {
      try {
        const chats = await api.chat.listChats(userId.value)
        chatsList.value = chats
        
        // Set current chat if none selected
        if (!currentChatId.value && chats.length > 0) {
          currentChatId.value = chats[0].id
          sessionId.value = chats[0].id
        }
      } catch (error) {
        console.error('Error fetching chats:', error)
      }
    }

    // Create new chat
    const createNewChat = async () => {
      try {
        const newChat = await api.chat.createChat(
          userId.value,
          selectedModel.value,
          selectedRole.value,
          `${getRoleDescription(selectedRole.value)} Chat`
        )
        
        // Add to list and select it
        chatsList.value.unshift(newChat)
        currentChatId.value = newChat.id
        sessionId.value = newChat.id
        storage.setSessionId(newChat.id)
        
        // Clear current messages
        messages.value = []
        suggestedQuestions.value = []
        
        console.log('✅ Created new chat:', newChat.name)
      } catch (error) {
        console.error('Error creating chat:', error)
      }
    }

    // Select a chat from sidebar
    const selectChat = async (chatId) => {
      try {
        isLoadingHistory.value = true
        currentChatId.value = chatId
        sessionId.value = chatId
        storage.setSessionId(chatId)
        
        // Get chat details
        const chat = await api.chat.getChat(chatId)
        
        // Update role and model if different (without triggering auto-create)
        if (chat.role !== selectedRole.value) {
          selectedRole.value = chat.role
          storage.set('selected_role', chat.role)
        }
        if (chat.model !== selectedModel.value) {
          selectedModel.value = chat.model
          storage.setSelectedModel(chat.model)
        }
        
        // Load chat history from backend
        await loadChatHistory(chatId)
        
        console.log('✅ Switched to chat:', chat.name)
      } catch (error) {
        console.error('Error selecting chat:', error)
        messages.value = []
      } finally {
        isLoadingHistory.value = false
      }
    }

    // Load chat history for a session
    const loadChatHistory = async (chatId) => {
      try {
        // Get chat details including messages from backend
        const chatData = await api.chat.getChat(chatId)
        
        // Convert backend messages to frontend format
        if (chatData.messages && chatData.messages.length > 0) {
          messages.value = chatData.messages.flatMap(msg => [
            {
              role: 'user',
              content: msg.query,
              timestamp: msg.timestamp
            },
            {
              role: 'assistant',
              content: msg.answer,
              timestamp: msg.timestamp,
              sources: msg.meta_data?.sources || [],
              confidence: msg.meta_data?.confidence_score
            }
          ])
          
          console.log(`✅ Loaded ${chatData.messages.length} messages from history`)
        } else {
          messages.value = []
          console.log('📭 No message history for this chat')
        }
        
        suggestedQuestions.value = []
        await scrollToBottom()
      } catch (error) {
        console.error('Error loading chat history:', error)
        messages.value = []
      }
    }

    // Delete a chat
    const deleteChat = async (chatId) => {
      if (!confirm('Delete this chat? This cannot be undone.')) return
      
      try {
        await api.chat.deleteChat(chatId)
        
        // Remove from list
        chatsList.value = chatsList.value.filter(c => c.id !== chatId)
        
        // If deleted chat was current, switch to another
        if (currentChatId.value === chatId) {
          if (chatsList.value.length > 0) {
            await selectChat(chatsList.value[0].id)
          } else {
            // No chats left, create a new one
            await createNewChat()
          }
        }
        
        console.log('✅ Deleted chat')
      } catch (error) {
        console.error('Error deleting chat:', error)
      }
    }

    // Initialize
    onMounted(async () => {
      await fetchModels()
      await fetchChats()
      
      // Create first chat if none exist
      if (chatsList.value.length === 0) {
        await createNewChat()
      }
    })

    return {
      // Auth
      showUserMenu,
      userName,
      userEmail,
      userInitials,
      handleLogout,
      // State
      messages,
      loading,
      showSettings,
      showSidebar,
      chatsList,
      currentChatId,
      selectedModel,
      selectedRole,
      availableModels,
      userId,
      sessionId,
      messagesContainer,
      queryText,
      suggestedQuestions,
      exampleQuestions,
      isLoadingHistory,
      // Actions
      sendQuery,
      askExample,
      clearChat,
      handleRoleChange,
      getRoleDescription,
      updateSelectedModel,
      updateUserId,
      updateSessionId,
      createNewChat,
      selectChat,
      deleteChat,
      fetchChats,
      loadChatHistory
    }
  }
}
</script>
