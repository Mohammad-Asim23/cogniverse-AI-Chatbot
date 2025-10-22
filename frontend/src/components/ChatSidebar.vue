<template>
  <div class="chat-sidebar bg-gray-900 text-white w-72 flex flex-col h-full border-r border-gray-700">
    <!-- Header -->
    <div class="p-4 border-b border-gray-700">
      <button
        @click="$emit('new-chat')"
        class="w-full flex items-center justify-center gap-2 px-4 py-3 bg-gradient-to-r from-purple-600 to-pink-600 hover:from-purple-700 hover:to-pink-700 rounded-lg font-semibold transition-all"
      >
        <span class="text-xl">+</span>
        New Chat
      </button>
    </div>

    <!-- Search -->
    <div class="p-4">
      <input
        v-model="searchQuery"
        type="text"
        placeholder="Search chats..."
        class="w-full px-3 py-2 bg-gray-800 border border-gray-700 rounded-lg focus:outline-none focus:border-purple-500 text-sm"
      />
    </div>

    <!-- Chat List -->
    <div class="flex-1 overflow-y-auto px-2">
      <div v-if="filteredChats.length === 0" class="text-center text-gray-500 py-8">
        <p>No chats yet</p>
        <p class="text-xs mt-2">Start a new conversation</p>
      </div>

      <div
        v-for="chat in filteredChats"
        :key="chat.id"
        :class="[
          'chat-item p-3 rounded-lg mb-2 cursor-pointer transition-all',
          currentChatId === chat.id
            ? 'bg-gradient-to-r from-purple-600/20 to-pink-600/20 border border-purple-500/50'
            : 'bg-gray-800 hover:bg-gray-750 border border-transparent'
        ]"
        @click="$emit('select-chat', chat.id)"
      >
        <div class="flex items-start justify-between">
          <div class="flex-1 min-w-0">
            <div class="flex items-center gap-2 mb-1">
              <span class="text-sm">{{ getRoleIcon(chat.role) }}</span>
              <h3 class="text-sm font-medium truncate">{{ chat.name }}</h3>
            </div>
            <div class="flex items-center gap-2 text-xs text-gray-400">
              <span>{{ chat.model.split('-')[0] }}</span>
              <span>•</span>
              <span>{{ chat.message_count }} msgs</span>
            </div>
            <p class="text-xs text-gray-500 mt-1">
              {{ formatDate(chat.updated_at) }}
            </p>
          </div>
          <button
            @click.stop="$emit('delete-chat', chat.id)"
            class="text-gray-500 hover:text-red-500 ml-2 transition-colors"
          >
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
            </svg>
          </button>
        </div>
      </div>
    </div>

    <!-- Footer -->
    <div class="p-4 border-t border-gray-700 text-xs text-gray-500">
      <div class="flex items-center justify-between">
        <span>{{ chats.length }} chat{{ chats.length !== 1 ? 's' : '' }}</span>
        <span>v2.0</span>
      </div>
    </div>
  </div>
</template>

<script>
import { ref, computed } from 'vue'

export default {
  name: 'ChatSidebar',
  props: {
    chats: {
      type: Array,
      default: () => []
    },
    currentChatId: {
      type: String,
      default: null
    }
  },
  emits: ['new-chat', 'select-chat', 'delete-chat'],
  setup(props) {
    const searchQuery = ref('')

    const filteredChats = computed(() => {
      if (!searchQuery.value) return props.chats

      const query = searchQuery.value.toLowerCase()
      return props.chats.filter(chat =>
        chat.name.toLowerCase().includes(query) ||
        chat.role.toLowerCase().includes(query)
      )
    })

    const getRoleIcon = (role) => {
      const icons = {
        general: '💬',
        research: '🔬',
        tutor: '👨‍🏫',
        analyst: '📊',
        creative: '🎨',
        healthcare: '🏥',
        code: '💻',
        legal: '⚖️',
        business: '💼',
        academic: '🎓'
      }
      return icons[role] || '💬'
    }

    const formatDate = (dateString) => {
      const date = new Date(dateString)
      const now = new Date()
      const diffMs = now - date
      const diffMins = Math.floor(diffMs / 60000)
      const diffHours = Math.floor(diffMs / 3600000)
      const diffDays = Math.floor(diffMs / 86400000)

      if (diffMins < 1) return 'Just now'
      if (diffMins < 60) return `${diffMins}m ago`
      if (diffHours < 24) return `${diffHours}h ago`
      if (diffDays < 7) return `${diffDays}d ago`
      
      return date.toLocaleDateString('en-US', { month: 'short', day: 'numeric' })
    }

    return {
      searchQuery,
      filteredChats,
      getRoleIcon,
      formatDate
    }
  }
}
</script>

<style scoped>
.chat-sidebar {
  box-shadow: 2px 0 10px rgba(0, 0, 0, 0.3);
}

.chat-item {
  transition: all 0.2s ease;
}

.chat-item:hover {
  transform: translateX(2px);
}

::-webkit-scrollbar {
  width: 6px;
}

::-webkit-scrollbar-track {
  background: #1f2937;
}

::-webkit-scrollbar-thumb {
  background: #4b5563;
  border-radius: 3px;
}

::-webkit-scrollbar-thumb:hover {
  background: #6b7280;
}
</style>

