# 🔄 Restart Guide - Cogniverse v1.5

## 🎯 Complete v1.5 Restart

Both frontend and backend have been upgraded. Follow these steps:

---

## 🚀 Quick Restart (Recommended)

### Step 1: Stop Everything
```bash
# Kill all services
lsof -ti:8000 | xargs kill -9  # Backend
lsof -ti:3000 | xargs kill -9  # Frontend
```

### Step 2: Start Backend (UPDATED!)
```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"
python main.py
```

**You should see:**
```
✅ Cogniverse v1.5 API started on 0.0.0.0:8000
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Step 3: Start Frontend (UPDATED!)
```bash
# Open new terminal
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/frontend"
npm run dev
```

**You should see:**
```
VITE v5.0.12  ready in 500 ms
➜  Local:   http://localhost:3000/
```

### Step 4: Verify!
Open: **http://localhost:3000**

---

## ✅ Success Indicators

### Backend (http://localhost:8000):
```bash
curl http://localhost:8000
```

**Should return:**
```json
{
  "name": "Cogniverse v1.5 API",
  "tagline": "Intelligent Contextual Assistant",
  "version": "1.5.0",
  "status": "running",
  "features": [
    "Role-based AI personalities",
    "Contextual understanding",
    "Memory-powered conversations",
    "Hybrid RAG (optional documents)"
  ]
}
```

### Frontend (http://localhost:3000):
- ✅ No document sidebar
- ✅ Role dropdown in header
- ✅ Purple/pink gradient
- ✅ Welcome screen with ✨
- ✅ Example questions
- ✅ Modern design

---

## 🧪 Test v1.5 Features

### Test 1: Backend Roles
```bash
curl http://localhost:8000/api/roles
```

**Should return 5 roles:**
- general, research, tutor, analyst, creative

### Test 2: Enhanced Query
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{
    "query": "What is AI?",
    "model": "gemini-2.5-flash",
    "role": "research"
  }'
```

**Should return** with `suggestions` field!

### Test 3: Frontend Role Selector
1. Open http://localhost:3000
2. Click role dropdown (top right)
3. Should see 5 options
4. Select "Research Expert"
5. Ask a question
6. Notice academic tone!

---

## 🐛 Troubleshooting

### Issue 1: Backend Shows Old Version

**Check:**
```bash
curl http://localhost:8000 | grep version
```

**Should show:** `"version": "1.5.0"`

**If not:**
```bash
cd backend
# Make sure you're in the right directory
pwd
# Should show: .../cogniverse-v1/backend

# Restart
python main.py
```

### Issue 2: Frontend Shows Old UI

**Solution:**
```bash
# Hard refresh browser
Mac: Cmd + Shift + R
Windows: Ctrl + Shift + F5

# Or clear cache
# Browser console (F12):
localStorage.clear()
location.reload()
```

### Issue 3: Import Error for EnhancedQueryService

**Check file exists:**
```bash
ls -la backend/services/enhanced_query_service.py
```

**If missing, file was not created**. Re-download or create manually.

### Issue 4: Role Dropdown Not Showing

**Check browser console (F12):**
- Look for JavaScript errors
- Ensure no CORS issues
- Verify API is reachable

**Fix:**
```bash
# Restart frontend with clean cache
cd frontend
rm -rf node_modules/.vite
npm run dev
```

---

## 🔄 Alternative: Use Startup Script

```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1"
./start-local.sh
```

**Note:** This might need updates for v1.5. Manual restart recommended.

---

## 📊 What's Running?

### Backend Services:
- FastAPI server on port 8000
- Enhanced query service with 5 roles
- Memory service with conversation history
- Optional document retrieval
- Gemini 2.5 + Gemma 3:4b models

### Frontend Services:
- Vite dev server on port 3000
- Vue.js 3 with Composition API
- Role-based UI
- Suggestion system
- Modern gradient design

---

## 🎯 Quick Verification Commands

```bash
# Check backend version
curl http://localhost:8000 | python3 -m json.tool | grep version

# Check available roles
curl http://localhost:8000/api/roles | python3 -m json.tool

# Check models
curl http://localhost:8000/api/models | python3 -m json.tool

# Test enhanced query
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"query":"hello","model":"gemini-2.5-flash","role":"general"}' \
  | python3 -m json.tool | head -20
```

---

## 📱 Browser Checklist

After restarting, verify in browser:

**Home Page (http://localhost:3000):**
- [ ] No document sidebar visible
- [ ] Header shows "Cogniverse" with gradient
- [ ] Role dropdown visible (top right)
- [ ] Settings button visible
- [ ] Welcome screen with 4 feature cards
- [ ] Example question buttons
- [ ] Modern purple/pink colors

**After Clicking Example:**
- [ ] Question sent
- [ ] Answer received
- [ ] Suggested questions appear below
- [ ] No technical details (chunks, scores)
- [ ] Clean chat bubbles

**Role Switching:**
- [ ] Can select different roles
- [ ] Role change notification appears
- [ ] Different tone in responses

---

## 🎉 Success!

If all checks pass:
- ✅ Backend v1.5 is running
- ✅ Frontend v1.5 is running
- ✅ All v1.5 features working
- ✅ Ready to use!

---

## 📚 Next Steps

1. **Read**: `BACKEND_V1.5_CHANGES.md` for API details
2. **Read**: `V1.5_SUMMARY.md` for feature overview
3. **Try**: All 5 roles with different questions
4. **Explore**: Suggested follow-up questions
5. **Enjoy**: The upgraded experience!

---

## 🔧 Full System Status Check

```bash
# Run this comprehensive check:
echo "=== Backend Check ==="
curl -s http://localhost:8000/health

echo -e "\n=== Version Check ==="
curl -s http://localhost:8000 | python3 -m json.tool | grep -A 2 version

echo -e "\n=== Roles Check ==="
curl -s http://localhost:8000/api/roles | python3 -m json.tool | grep -A 1 '"name"'

echo -e "\n=== Models Check ==="
curl -s http://localhost:8000/api/models | python3 -m json.tool | grep '"name"'

echo -e "\n=== Frontend Check ==="
curl -s http://localhost:3000 | grep -q "Cogniverse" && echo "✅ Frontend OK" || echo "❌ Frontend Issue"

echo -e "\n=== All Systems Check Complete ==="
```

---

**Cogniverse v1.5 is ready to go! 🚀✨**

Open: **http://localhost:3000**

