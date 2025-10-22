<template>
  <div
    v-if="show"
    class="fixed inset-0 bg-black/50 flex items-center justify-center z-50"
    @click.self="$emit('close')"
  >
    <div class="bg-white rounded-xl shadow-2xl p-6 w-full max-w-md">
      <h2 class="text-xl font-bold mb-4">⚙️ Settings</h2>
      
      <div class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            LLM Model
          </label>
          <select
            :value="selectedModel"
            @change="$emit('update:selectedModel', $event.target.value)"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          >
            <option
              v-for="model in availableModels"
              :key="model.name"
              :value="model.name"
              :disabled="!model.available"
            >
              {{ model.name }} - {{ model.type }} {{ !model.available ? '(unavailable)' : '' }}
            </option>
          </select>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            User ID
          </label>
          <input
            :value="userId"
            @input="$emit('update:userId', $event.target.value)"
            type="text"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            Session ID
          </label>
          <input
            :value="sessionId"
            @input="$emit('update:sessionId', $event.target.value)"
            type="text"
            class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary-500"
          />
        </div>
      </div>

      <div class="mt-6 flex justify-end gap-2">
        <button
          @click="$emit('close')"
          class="px-4 py-2 bg-gray-200 text-gray-700 rounded-lg hover:bg-gray-300 transition-colors"
        >
          Close
        </button>
      </div>
    </div>
  </div>
</template>

<script>
export default {
  name: 'SettingsModal',
  
  props: {
    show: {
      type: Boolean,
      required: true
    },
    selectedModel: {
      type: String,
      required: true
    },
    availableModels: {
      type: Array,
      required: true
    },
    userId: {
      type: String,
      required: true
    },
    sessionId: {
      type: String,
      required: true
    }
  },
  
  emits: ['close', 'update:selectedModel', 'update:userId', 'update:sessionId']
}
</script>

