<template>
  <div
    class="flex"
    :class="getMessageAlignment()"
  >
    <div
      class="max-w-[85%] rounded-2xl p-5 shadow-md"
      :class="getMessageStyle()"
    >
      <!-- System message -->
      <div v-if="message.role === 'system'" class="text-sm text-center italic text-gray-600">
        {{ message.content }}
      </div>

      <!-- User message -->
      <div v-else-if="message.role === 'user'" class="text-base">
        {{ message.content }}
      </div>
      
      <!-- Assistant message -->
      <div v-else>
        <div v-html="formatMarkdown(message.content)" class="prose prose-base max-w-none text-gray-800"></div>
        
        <!-- Sources (Optional - only if showTechnical is true) -->
        <div v-if="showTechnical && message.sources && message.sources.length > 0" class="mt-4 pt-4 border-t border-gray-200">
          <p class="text-sm font-semibold text-gray-700 mb-2 flex items-center gap-2">
            <span>📚</span> Referenced Information
          </p>
          <div class="space-y-2">
            <div
              v-for="(source, idx) in message.sources.slice(0, 2)"
              :key="idx"
              class="text-sm bg-blue-50 p-3 rounded-lg border border-blue-100"
            >
              <p class="font-medium text-gray-800 truncate">{{ source.document }}</p>
              <p class="text-gray-600 text-xs mt-1 line-clamp-2">{{ source.content }}</p>
            </div>
          </div>
        </div>

        <!-- Confidence Indicator (Simplified visual) -->
        <div v-if="message.confidence && message.confidence > 0.7" class="mt-3 flex items-center gap-2 text-sm text-green-600">
          <svg class="w-4 h-4" fill="currentColor" viewBox="0 0 20 20">
            <path fill-rule="evenodd" d="M10 18a8 8 0 100-16 8 8 0 000 16zm3.707-9.293a1 1 0 00-1.414-1.414L9 10.586 7.707 9.293a1 1 0 00-1.414 1.414l2 2a1 1 0 001.414 0l4-4z" clip-rule="evenodd" />
          </svg>
          <span>High confidence answer</span>
        </div>
      </div>
    </div>
  </div>
</template>

<script>
import { formatMarkdown } from '../utils/markdown'

export default {
  name: 'ChatMessage',
  
  props: {
    message: {
      type: Object,
      required: true
    },
    showTechnical: {
      type: Boolean,
      default: false
    }
  },
  
  methods: {
    formatMarkdown,
    
    getMessageAlignment() {
      if (this.message.role === 'system') return 'justify-center'
      return this.message.role === 'user' ? 'justify-end' : 'justify-start'
    },
    
    getMessageStyle() {
      if (this.message.role === 'system') {
        return 'bg-yellow-50 border border-yellow-200 text-gray-700'
      }
      return this.message.role === 'user' 
        ? 'bg-gradient-to-r from-purple-600 to-pink-600 text-white' 
        : 'bg-white border border-gray-200 text-gray-800'
    }
  }
}
</script>

<style scoped>
.prose {
  color: inherit;
  line-height: 1.7;
}

.prose p {
  margin-bottom: 0.75em;
}

.prose ul, .prose ol {
  margin-left: 1.5em;
  margin-bottom: 0.75em;
}

.prose li {
  margin-bottom: 0.25em;
}

.prose strong {
  font-weight: 600;
  color: #1f2937;
}

.prose code {
  background-color: rgba(99, 102, 241, 0.1);
  color: #6366f1;
  padding: 0.2em 0.4em;
  border-radius: 0.25em;
  font-size: 0.9em;
  font-family: 'Monaco', 'Courier New', monospace;
}

.prose pre {
  background-color: #1f2937;
  color: #f3f4f6;
  padding: 1em;
  border-radius: 0.5em;
  overflow-x: auto;
  margin: 1em 0;
}

.line-clamp-2 {
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
</style>
