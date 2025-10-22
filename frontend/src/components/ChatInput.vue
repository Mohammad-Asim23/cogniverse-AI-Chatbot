<template>
  <div class="border-t border-gray-200 p-4">
    <div class="flex gap-2">
      <input
        v-model="inputText"
        @keypress.enter="handleSend"
        type="text"
        placeholder="Ask a question about your documents..."
        class="flex-1 px-4 py-3 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
        :disabled="disabled"
      />
      <button
        @click="handleSend"
        :disabled="disabled || !inputText.trim()"
        class="px-6 py-3 bg-primary-500 text-white rounded-lg hover:bg-primary-600 disabled:bg-gray-300 disabled:cursor-not-allowed transition-colors"
      >
        {{ disabled ? '⏳' : '📤' }}
      </button>
    </div>
    
    <div class="flex items-center justify-between mt-2 text-sm text-gray-500">
      <span>Model: {{ modelName }}</span>
      <button @click="$emit('clear')" class="text-red-500 hover:text-red-700">
        Clear Chat
      </button>
    </div>
  </div>
</template>

<script>
export default {
  name: 'ChatInput',
  
  props: {
    modelName: {
      type: String,
      required: true
    },
    disabled: {
      type: Boolean,
      default: false
    }
  },
  
  emits: ['send', 'clear'],
  
  data() {
    return {
      inputText: ''
    }
  },
  
  methods: {
    handleSend() {
      if (!this.inputText.trim() || this.disabled) return
      
      this.$emit('send', this.inputText.trim())
      this.inputText = ''
    }
  }
}
</script>

