<template>
  <aside class="w-80 bg-white rounded-xl shadow-lg p-6 overflow-y-auto">
    <h2 class="text-lg font-bold mb-4 text-gray-800">📚 Documents</h2>
    
    <!-- Upload Section -->
    <div class="mb-6">
      <label class="block text-sm font-medium text-gray-700 mb-2">
        Upload Document
      </label>
      <div class="border-2 border-dashed border-gray-300 rounded-lg p-4 text-center hover:border-primary-400 transition-colors">
        <input
          type="file"
          ref="fileInput"
          @change="handleFileChange"
          accept=".pdf,.txt,.docx"
          class="hidden"
        />
        <button
          @click="$refs.fileInput.click()"
          class="w-full py-2 px-4 bg-primary-500 text-white rounded-lg hover:bg-primary-600 transition-colors disabled:bg-gray-300 disabled:cursor-not-allowed"
          :disabled="uploading"
        >
          {{ uploading ? 'Uploading...' : '📎 Choose File' }}
        </button>
        <p class="text-xs text-gray-500 mt-2">PDF, TXT, DOCX</p>
      </div>
    </div>

    <!-- Documents List -->
    <div class="space-y-2">
      <div v-if="documents.length === 0" class="text-center text-gray-400 py-8">
        No documents uploaded yet
      </div>
      <div
        v-for="doc in documents"
        :key="doc.document_id"
        class="p-3 bg-gray-50 rounded-lg hover:bg-gray-100 transition-colors"
      >
        <div class="flex items-start justify-between">
          <div class="flex-1">
            <p class="text-sm font-medium text-gray-800 truncate" :title="doc.document_name">
              {{ doc.document_name }}
            </p>
            <p class="text-xs text-gray-500">
              {{ doc.chunk_count }} chunks
            </p>
          </div>
          <button
            @click="$emit('delete', doc.document_id)"
            class="text-red-500 hover:text-red-700 ml-2"
            title="Delete document"
          >
            🗑️
          </button>
        </div>
      </div>
    </div>

    <!-- Stats -->
    <div v-if="stats" class="mt-6 pt-6 border-t border-gray-200">
      <h3 class="text-sm font-semibold text-gray-700 mb-2">Statistics</h3>
      <div class="space-y-1 text-sm text-gray-600">
        <p>📊 Total Chunks: {{ stats.total_chunks }}</p>
        <p>🔧 Model: {{ stats.embedding_model?.split('/').pop() }}</p>
      </div>
    </div>
  </aside>
</template>

<script>
export default {
  name: 'DocumentSidebar',
  
  props: {
    documents: {
      type: Array,
      required: true
    },
    stats: {
      type: Object,
      default: null
    },
    uploading: {
      type: Boolean,
      default: false
    }
  },
  
  emits: ['upload', 'delete'],
  
  methods: {
    handleFileChange(event) {
      const file = event.target.files[0]
      if (file) {
        this.$emit('upload', file)
        // Clear the input
        this.$refs.fileInput.value = ''
      }
    }
  }
}
</script>

