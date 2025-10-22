# Frontend v2.0 Changes Summary

## Key Changes Required in App.vue

### 1. Add Imports
```javascript
import ChatSidebar from './components/ChatSidebar.vue'
```

### 2. Add New State
```javascript
const chats = ref([])
const currentChatId = ref(null)
const sidebarVisible = ref(true)
```

### 3. Load Chats on Mount
```javascript
const loadChats = async () => {
  try {
    const chatList = await api.chat.listChats(userId.value)
    chats.value = chatList.sort((a, b) =>
      new Date(b.updated_at) - new Date(a.updated_at)
    )
  } catch (error) {
    console.error('Error loading chats:', error)
  }
}

onMounted(async () => {
  await fetchModels()
  await loadChats()
})
```

### 4. Chat Management Functions
```javascript
const createNewChat = async () => {
  try {
    const chat = await api.chat.createChat(
      userId.value,
      selectedModel.value,
      selectedRole.value
    )
    currentChatId.value = chat.id
    messages.value = []
    await loadChats()
  } catch (error) {
    console.error('Error creating chat:', error)
  }
}

const selectChat = async (chatId) => {
  try {
    const chat = await api.chat.getChat(chatId)
    currentChatId.value = chatId
    messages.value = chat.messages.map(msg => ({
      role: msg.query ? 'user' : 'assistant',
      content: msg.query || msg.answer
    }))
    selectedModel.value = chat.session.model
    selectedRole.value = chat.session.role
  } catch (error) {
    console.error('Error loading chat:', error)
  }
}

const deleteChat = async (chatId) => {
  if (!confirm('Delete this chat?')) return
  try {
    await api.chat.deleteChat(chatId)
    if (currentChatId.value === chatId) {
      currentChatId.value = null
      messages.value = []
    }
    await loadChats()
  } catch (error) {
    console.error('Error deleting chat:', error)
  }
}
```

### 5. Auto-Create Chat on Role/Model Change
```javascript
const handleRoleChange = async (newRole) => {
  if (currentChatId.value && selectedRole.value !== newRole) {
    // Create new chat when role changes
    await createNewChat()
  }
  selectedRole.value = newRole
}

const handleModelChange = async (newModel) => {
  if (currentChatId.value && selectedModel.value !== newModel) {
    // Create new chat when model changes
    await createNewChat()
  }
  selectedModel.value = newModel
}
```

### 6. Update Template
```html
<div class="app-container flex h-screen">
  <!-- Sidebar -->
  <ChatSidebar
    v-if="sidebarVisible"
    :chats="chats"
    :current-chat-id="currentChatId"
    @new-chat="createNewChat"
    @select-chat="selectChat"
    @delete-chat="deleteChat"
  />
  
  <!-- Main Content -->
  <div class="main-content flex-1">
    <!-- Existing content -->
  </div>
</div>
```

## Files to Update
1. `/frontend/src/App.vue` - Main changes
2. `/frontend/src/services/api.js` - Already done ✅
3. `/frontend/src/components/ChatSidebar.vue` - Already created ✅

