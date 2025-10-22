# ⚡ Quick Start - Cogniverse v1.5

## 🎉 What You'll Experience

A clean, intelligent chat interface with **no document uploads** needed - just talk naturally!

---

## 🚀 Start the Application

### Option 1: Use the Start Script
```bash
cd cogniverse-v1
./start-local.sh
```

### Option 2: Manual Start

**Terminal 1 - Backend:**
```bash
cd cogniverse-v1/backend
python main.py
```

**Terminal 2 - Frontend:**
```bash
cd cogniverse-v1/frontend
npm run dev
```

---

## 🌐 Access the App

Open your browser to: **http://localhost:3000**

---

## ✨ First Steps

### 1. Welcome Screen
You'll see a beautiful welcome screen with:
- 4 feature cards explaining capabilities
- Example questions to get started
- Clean, modern design

### 2. Select a Role (Top Right)
Choose how the AI should behave:
- 💬 **General Assistant** - Balanced helper
- 🔬 **Research Expert** - Academic focus
- 👨‍🏫 **AI Tutor** - Educational mode
- 📊 **Data Analyst** - Analytical insights
- 🎨 **Creative Writer** - Imaginative responses

### 3. Ask Your First Question
Try these examples:
- "Explain quantum computing simply"
- "What's the latest in AI research?"
- "Help me understand transformers"

Or click the example buttons!

### 4. Continue the Conversation
- AI will suggest follow-up questions
- Switch roles anytime for different perspectives
- Chat naturally - no uploads needed!

---

## 🎯 Key Features

### ✅ No Document Upload
- Just ask questions directly
- AI uses its knowledge and reasoning
- No file management needed

### ✅ Role-Based Personalities
- 5 different expert modes
- Adaptive tone and style
- Switch anytime mid-conversation

### ✅ Smart Suggestions
- AI recommends follow-up questions
- Contextual and relevant
- Keeps conversation flowing

### ✅ Clean Interface
- No technical jargon
- No "chunks" or "embeddings"
- Just beautiful, natural conversation

### ✅ Memory Powered
- Remembers your conversation
- Can reference earlier topics
- Continuous context

---

## 💡 Example Conversations

### Research Mode
```
You: Explain how transformer architecture works

AI: [Detailed technical explanation with context]
💡 Suggested: "How does self-attention improve performance?"
💡 Suggested: "What are the limitations of transformers?"
```

### Tutor Mode
```
You: What is machine learning?

AI: [Step-by-step educational breakdown]
💡 Suggested: "Can you give me a real-world example?"
💡 Suggested: "How is it different from traditional programming?"
```

---

## ⚙️ Settings

Click the **Settings** button (⚙️) to:
- Choose between Gemma (local) or Gemini (cloud) models
- Set your user ID
- Manage session ID
- View available models

---

## 🎨 What You'll Notice

### Design Changes from v1.0:
- ❌ **Removed**: Document sidebar
- ❌ **Removed**: Technical stats (chunks, scores)
- ❌ **Removed**: Upload buttons
- ✅ **Added**: Role selector
- ✅ **Added**: Welcome screen
- ✅ **Added**: Suggested questions
- ✅ **Added**: Modern gradients and design

### Behavior Changes:
- More natural conversation flow
- Cleaner, simpler responses
- Focus on content, not metadata
- Intelligent suggestions

---

## 🐛 Troubleshooting

### Frontend shows old version?
```bash
# Hard refresh browser
Mac: Cmd + Shift + R
Windows: Ctrl + Shift + F5

# Or clear localStorage
# Open browser console (F12):
localStorage.clear()
location.reload()
```

### Models not showing correctly?
```bash
# Check backend is running new code:
curl http://localhost:8000/api/models

# Should see "gemini-2.5-flash" and "gemini-2.5-pro"
```

### Backend errors?
```bash
# Restart backend:
cd backend
python main.py

# Check logs in console
```

---

## 📱 Mobile Friendly

Cogniverse v1.5 works great on mobile too!
- Responsive design
- Touch-friendly buttons
- Optimized for smaller screens

---

## 🎓 Tips for Best Experience

1. **Be specific** in your questions
2. **Use roles** to get different perspectives
3. **Try suggestions** to explore topics deeper
4. **Switch roles** mid-conversation for variety
5. **Clear chat** to start fresh topics

---

## 🚀 Next Steps

After exploring v1.5:
1. Try all 5 roles
2. Have a multi-turn conversation
3. Test different types of questions
4. Explore suggested follow-ups
5. Check out the clean, modern interface

---

## 📚 Documentation

- **V1.5_UPGRADE.md** - Full changelog
- **README.md** - Complete project docs
- **POSTMAN_TESTING.md** - API testing
- **FINAL_FIX.md** - Gemini setup

---

**Enjoy Cogniverse v1.5!** 🎉✨

*"Hide complexity, showcase intelligence"*

