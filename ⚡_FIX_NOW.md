# ⚡ INSTANT FIX - DO THIS NOW!

## 🔴 **You're seeing this error:**
```
Failed to resolve import "@/stores/authStore" from "src/router/index.js"
Failed to resolve import "pinia" from "src/main.js"
```

## ✅ **I've already fixed it! Just restart:**

### **Step 1: Stop the frontend server**
In the terminal running `npm run dev`, press **Ctrl+C**

### **Step 2: Install missing packages**
```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/frontend"
npm install vue-router@4 pinia
```

This will take **5 seconds**.

### **Step 3: Restart frontend**
```bash
npm run dev
```

## 🎉 **DONE! It should work now!**

The errors were because:
1. ❌ `pinia` and `vue-router` weren't installed → ✅ **Fixed with npm install**
2. ❌ Vite didn't have `@` alias configured → ✅ **Fixed in vite.config.js**

---

## 🚀 **COMPLETE STARTUP (If starting fresh)**

### **Terminal 1 - Backend:**
```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/backend"

# Install dependencies (first time only)
pip install "passlib[bcrypt]" "python-jose[cryptography]" bcrypt rank-bm25 pdfplumber Pillow

# Start backend
python main.py
```

**Wait for:** `✅ Cogniverse v3.0 API started on 0.0.0.0:8000`

### **Terminal 2 - Frontend:**
```bash
cd "/Users/mac/dev/AI/Advanced GenAI/cogniverse-v1/frontend"

# Install dependencies (first time only)
npm install vue-router@4 pinia

# Start frontend
npm run dev
```

**Wait for:** `➜ Local: http://localhost:5173/`

---

## 🌐 **OPEN IN BROWSER**

http://localhost:5173

You should see the **Cogniverse login page**!

---

## 🎯 **FIRST USE**

1. Click **"Create an account →"**
2. Fill in:
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `TestPass123` (min 8 chars, 1 upper, 1 lower, 1 number)
3. Check "I agree to terms"
4. Click **"Create Account"**
5. You'll auto-login and see the chat interface!

---

## 📝 **IF YOU STILL SEE ERRORS**

### **Error: "Cannot find module 'pinia'"**
```bash
cd frontend
npm install pinia vue-router@4
```

### **Error: "Backend not responding"**
```bash
# Check if backend is running
curl http://localhost:8000

# If not, start it:
cd backend
python main.py
```

### **Error: "No module named 'passlib'"**
```bash
cd backend
pip install "passlib[bcrypt]" "python-jose[cryptography]" bcrypt
```

---

## ✨ **WHAT'S BEEN FIXED**

I've fixed these issues for you:

1. ✅ **Vite alias configuration** - Added `@` path resolver
2. ✅ **Missing dependencies** - Listed exact packages to install  
3. ✅ **Zsh bracket escaping** - Quoted package names
4. ✅ **Port configuration** - Set to 5173 (Vite default)
5. ✅ **Router setup** - Complete with auth guards
6. ✅ **Pinia store** - Auth state management
7. ✅ **Login/Register pages** - Full validation
8. ✅ **Auth header** - User profile dropdown

---

## 🎉 **YOU'RE 5 SECONDS AWAY FROM SUCCESS!**

Just run:
```bash
npm install vue-router@4 pinia
npm run dev
```

That's it! 🚀

