# Cogniverse Frontend

Modern Vue.js 3 frontend for the Cogniverse RAG Assistant.

## 📁 Project Structure

```
frontend/
├── src/
│   ├── components/          # Reusable Vue components
│   │   ├── ChatInput.vue           # Message input area
│   │   ├── ChatMessage.vue         # Individual message display
│   │   ├── DocumentSidebar.vue     # Document management sidebar
│   │   ├── LoadingIndicator.vue    # Loading animation
│   │   └── SettingsModal.vue       # Settings dialog
│   │
│   ├── services/            # API and business logic
│   │   └── api.js                  # API client (axios wrapper)
│   │
│   ├── utils/               # Utility functions
│   │   ├── markdown.js             # Markdown formatting
│   │   └── storage.js              # LocalStorage wrapper
│   │
│   ├── App.vue              # Main application component
│   ├── main.js              # Application entry point
│   └── style.css            # Global styles (Tailwind)
│
├── public/                  # Static assets
├── index.html              # HTML template
├── package.json            # Dependencies
├── vite.config.js          # Vite configuration
├── tailwind.config.js      # Tailwind CSS configuration
└── postcss.config.js       # PostCSS configuration
```

## 🧩 Component Architecture

### App.vue
Main application container that orchestrates all components.

**Responsibilities:**
- State management
- Component coordination
- API calls orchestration

**Key Methods:**
- `fetchModels()` - Load available LLM models
- `fetchDocuments()` - Load uploaded documents
- `handleSendQuery()` - Process user queries
- `handleFileUpload()` - Upload documents

### DocumentSidebar.vue
Document management sidebar component.

**Props:**
- `documents` - Array of uploaded documents
- `stats` - System statistics
- `uploading` - Upload state

**Events:**
- `@upload` - File uploaded
- `@delete` - Document deleted

### ChatMessage.vue
Individual message display component.

**Props:**
- `message` - Message object with content, sources, confidence

**Features:**
- Markdown rendering
- Source citations
- Confidence scores

### ChatInput.vue
Message input area component.

**Props:**
- `modelName` - Current model name
- `disabled` - Input disabled state

**Events:**
- `@send` - Message sent
- `@clear` - Clear chat requested

### SettingsModal.vue
Settings dialog component.

**Props:**
- `show` - Modal visibility
- `selectedModel` - Current model
- `availableModels` - Available models
- `userId` - Current user ID
- `sessionId` - Current session ID

**Events:**
- `@close` - Modal closed
- `@update:*` - Setting updated

### LoadingIndicator.vue
Simple loading animation component.

## 📦 Services

### api.js
Centralized API client for backend communication.

**Modules:**
- `documentAPI` - Document upload/list/delete
- `queryAPI` - Query sending (regular and streaming)
- `systemAPI` - System info, models, stats

**Example Usage:**
```javascript
import api from '@/services/api'

// Upload document
const result = await api.document.upload(file)

// Send query
const response = await api.query.send(query, model, userId, sessionId)

// Get models
const models = await api.system.getModels()
```

## 🛠️ Utilities

### markdown.js
Markdown formatting utilities.

**Functions:**
- `formatMarkdown(text)` - Convert markdown to HTML
- `stripMarkdown(text)` - Remove markdown formatting
- `truncateText(text, length)` - Truncate text

### storage.js
LocalStorage wrapper with typed getters/setters.

**Functions:**
- `storage.getUserId()` - Get user ID
- `storage.setUserId(id)` - Save user ID
- `storage.getSelectedModel()` - Get selected model
- `storage.setSelectedModel(model)` - Save selected model

## 🎨 Styling

### Tailwind CSS
Utility-first CSS framework for styling.

**Custom Theme (tailwind.config.js):**
```javascript
colors: {
  primary: {
    50-900: '...'  // Blue color scale
  }
}
```

**Common Classes:**
- `bg-primary-500` - Primary background
- `text-gray-800` - Dark text
- `rounded-lg` - Rounded corners
- `shadow-lg` - Large shadow

## 🚀 Development

### Install Dependencies
```bash
npm install
```

### Run Development Server
```bash
npm run dev
```

Access at: http://localhost:3000

### Build for Production
```bash
npm run build
```

Output in `dist/` directory.

### Preview Production Build
```bash
npm run preview
```

## 📝 Code Style

### Vue 3 Composition API
```vue
<script>
import { ref, onMounted } from 'vue'

export default {
  setup() {
    const data = ref(null)
    
    onMounted(() => {
      // Initialize
    })
    
    return { data }
  }
}
</script>
```

### Component Structure
```vue
<template>
  <!-- HTML template -->
</template>

<script>
// JavaScript logic
</script>

<style scoped>
/* Component-specific styles */
</style>
```

## 🔧 Configuration

### Vite Proxy (vite.config.js)
```javascript
server: {
  proxy: {
    '/api': {
      target: 'http://localhost:8000',
      changeOrigin: true
    }
  }
}
```

Routes all `/api/*` requests to backend.

## 📱 Responsive Design

- Desktop: Full layout with sidebar
- Tablet: Collapsed sidebar
- Mobile: Single column layout

## 🐛 Debugging

### Vue Devtools
Install Vue Devtools browser extension for debugging.

### Console Logs
Check browser console for errors:
```javascript
console.log('Debug:', data)
```

### Network Tab
Monitor API calls in browser Network tab.

## 🎯 Key Features

- ✅ Component-based architecture
- ✅ Centralized API client
- ✅ LocalStorage persistence
- ✅ Markdown support
- ✅ Responsive design
- ✅ Type-safe utilities
- ✅ Clean separation of concerns

## 📚 Resources

- [Vue.js 3 Docs](https://vuejs.org/)
- [Vite Docs](https://vitejs.dev/)
- [Tailwind CSS Docs](https://tailwindcss.com/)
- [Axios Docs](https://axios-http.com/)

## 🤝 Contributing

When adding new components:

1. Create component in `src/components/`
2. Add API methods to `src/services/api.js`
3. Add utilities to `src/utils/`
4. Import and use in `App.vue`
5. Update this README

## 📄 License

MIT License - Same as parent project.

