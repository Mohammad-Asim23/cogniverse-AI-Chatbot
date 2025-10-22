# 🔑 APIs & Configuration Guide - Cogniverse Final Version

## 📋 **Quick Summary**

This guide lists ALL APIs, databases, and configurations needed for Cogniverse Final Version.

---

## 🎯 **Priority Levels**

| Priority | Meaning | Action |
|----------|---------|--------|
| 🔴 **REQUIRED** | Must have to run | Get now |
| 🟡 **RECOMMENDED** | For key features | Get soon |
| 🟢 **OPTIONAL** | Nice to have | Get later |

---

## 1️⃣ **REQUIRED - Must Have**

### 🔴 **Gemini API** (REQUIRED)
**What:** Google's LLM for cloud inference  
**Why:** Primary LLM for complex reasoning  
**Cost:** FREE (1,500 requests/day)  
**Get it:** https://makersuite.google.com/app/apikey  
**Config:** `GEMINI_API_KEY`

```bash
# Add to backend/.env
GEMINI_API_KEY=your_actual_api_key_here
```

---

### 🔴 **Neo4j** (REQUIRED)
**What:** Graph database  
**Why:** Knowledge graph, relationship reasoning  
**Cost:** FREE (local)  
**Get it:** Already installed (Docker)  
**Config:** `NEO4J_PASSWORD`

```bash
# You set this when you installed Neo4j
NEO4J_URI=bolt://localhost:7687
NEO4J_USERNAME=neo4j
NEO4J_PASSWORD=your_neo4j_password
```

---

### 🔴 **JWT Secret Keys** (REQUIRED)
**What:** For user authentication tokens  
**Why:** Secure login system  
**Cost:** FREE (you generate them)  
**Generate:**

```bash
# Run these in terminal:
openssl rand -hex 32  # Use for SECRET_KEY
openssl rand -hex 32  # Use for JWT_SECRET_KEY
```

**Config:**
```bash
SECRET_KEY=your_generated_key_1
JWT_SECRET_KEY=your_generated_key_2
```

---

## 2️⃣ **RECOMMENDED - Key Features**

### 🟡 **PubMed Email** (RECOMMENDED)
**What:** Email for PubMed API compliance  
**Why:** Medical research tool  
**Cost:** FREE (just email)  
**Get it:** Use any valid email  
**Config:** `PUBMED_EMAIL=your_email@example.com`

---

### 🟡 **PostgreSQL** (RECOMMENDED for production)
**What:** Production database  
**Why:** Better than SQLite for multi-user  
**Cost:** FREE (local) or $15-50/month (cloud)  
**Get it:** 
- Local: `brew install postgresql` (Mac)
- Cloud: Supabase.com (free tier)

**Config:**
```bash
DATABASE_URL=postgresql://user:password@localhost/cogniverse
```

---

### 🟡 **Redis** (RECOMMENDED)
**What:** Caching & session storage  
**Why:** 10x faster responses  
**Cost:** FREE (local)  
**Get it:** `brew install redis` (Mac)  
**Config:**

```bash
REDIS_ENABLED=True
REDIS_HOST=localhost
REDIS_PORT=6379
```

---

## 3️⃣ **OPTIONAL - Enhanced Features**

### 🟢 **OpenAI API** (OPTIONAL)
**What:** GPT-4 access  
**Why:** Alternative LLM, potentially better for some tasks  
**Cost:** Pay-per-use (~$0.03/1K tokens for GPT-4)  
**Get it:** https://platform.openai.com/api-keys  
**Config:** `OPENAI_API_KEY`

---

### 🟢 **Anthropic Claude** (OPTIONAL)
**What:** Claude 3 API  
**Why:** Another excellent LLM option  
**Cost:** Pay-per-use  
**Get it:** https://console.anthropic.com/  
**Config:** `ANTHROPIC_API_KEY`

---

### 🟢 **SERP API** (OPTIONAL)
**What:** Google Search API  
**Why:** Better web search than DuckDuckGo  
**Cost:** 100 searches/month FREE, then $50/month  
**Get it:** https://serpapi.com/  
**Config:** `SERP_API_KEY`

---

### 🟢 **Weaviate** (OPTIONAL)
**What:** Advanced vector database  
**Why:** Faster, more features than FAISS  
**Cost:** FREE (local) or cloud pricing  
**Get it:** https://weaviate.io/  
**Config:**

```bash
WEAVIATE_URL=http://localhost:8080
WEAVIATE_API_KEY=your_key
```

---

### 🟢 **AWS S3** (OPTIONAL)
**What:** Cloud file storage  
**Why:** Store uploaded files, backups  
**Cost:** ~$0.023/GB/month  
**Get it:** https://aws.amazon.com/s3/  
**Config:**

```bash
AWS_ACCESS_KEY_ID=your_access_key
AWS_SECRET_ACCESS_KEY=your_secret_key
S3_BUCKET_NAME=cogniverse-storage
```

---

### 🟢 **SendGrid / SMTP** (OPTIONAL)
**What:** Email service  
**Why:** Send notifications, password resets  
**Cost:** FREE (100 emails/day with SendGrid)  
**Get it:** https://sendgrid.com/ or use Gmail SMTP  
**Config:**

```bash
# Option 1: Gmail SMTP (free)
SMTP_HOST=smtp.gmail.com
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password

# Option 2: SendGrid
SENDGRID_API_KEY=your_sendgrid_key
```

---

### 🟢 **Sentry** (OPTIONAL)
**What:** Error tracking & monitoring  
**Why:** Catch bugs in production  
**Cost:** FREE tier available  
**Get it:** https://sentry.io/  
**Config:** `SENTRY_DSN=your_sentry_url`

---

## 📊 **Database Comparison**

| Database | Use Case | Cost | Complexity |
|----------|----------|------|------------|
| **SQLite** | Development | FREE | ⭐ Easy |
| **PostgreSQL** | Production | FREE (local) | ⭐⭐ Medium |
| **MySQL** | Alternative | FREE | ⭐⭐ Medium |
| **Supabase** | Managed Postgres | FREE tier | ⭐ Easy |

---

## 🎯 **What You Need RIGHT NOW**

To get started **today**, you only need:

### ✅ **Minimum Config** (5 minutes):

```bash
# backend/.env
GEMINI_API_KEY=your_gemini_key_here
NEO4J_PASSWORD=your_neo4j_password
SECRET_KEY=$(openssl rand -hex 32)
JWT_SECRET_KEY=$(openssl rand -hex 32)
PUBMED_EMAIL=your_email@example.com
```

That's it! Everything else has defaults that work!

---

## 🚀 **Setup Steps**

### **Step 1: Copy config template**
```bash
cp CONFIG_TEMPLATE.env backend/.env
```

### **Step 2: Add required keys**
Edit `backend/.env` and add:
1. Your Gemini API key
2. Your Neo4j password
3. Generate two secret keys
4. Add your email for PubMed

### **Step 3: Optional - Add more**
As you need features, add:
- OpenAI key (for GPT-4)
- PostgreSQL (for production)
- Redis (for caching)
- SERP API (for better search)
- AWS (for cloud storage)

---

## 💡 **Cost Breakdown**

| Service | Free Tier | Paid Plan |
|---------|-----------|-----------|
| **Gemini** | 1,500 req/day | Pay-per-use |
| **Neo4j** | Unlimited (local) | $65+/month (cloud) |
| **PostgreSQL** | Unlimited (local) | $15-50/month (cloud) |
| **Redis** | Unlimited (local) | $10-30/month (cloud) |
| **OpenAI** | N/A | ~$0.03/1K tokens |
| **SERP API** | 100/month | $50/month |
| **Supabase** | 500MB DB | $25/month |
| **SendGrid** | 100 emails/day | $20/month |

**Total FREE tier: Fully functional!** 🎉

**Total with all paid: ~$200-400/month** (enterprise-grade)

---

## 🔒 **Security Notes**

1. **NEVER commit .env to git!**
2. Use strong, random keys (not "password123")
3. Rotate secrets every 90 days
4. Use environment variables in production
5. Enable HTTPS in production
6. Keep API keys secret
7. Monitor API usage for abuse
8. Set up rate limiting

---

## 📚 **Quick Links**

| Service | Link |
|---------|------|
| Gemini API | https://makersuite.google.com/app/apikey |
| OpenAI | https://platform.openai.com/api-keys |
| Anthropic | https://console.anthropic.com/ |
| SERP API | https://serpapi.com/ |
| Supabase | https://supabase.com/ |
| SendGrid | https://sendgrid.com/ |
| Sentry | https://sentry.io/ |
| AWS | https://aws.amazon.com/ |

---

## ✅ **Checklist**

```
[ ] Got Gemini API key
[ ] Neo4j password set
[ ] Generated SECRET_KEY
[ ] Generated JWT_SECRET_KEY
[ ] Added PubMed email
[ ] Copied CONFIG_TEMPLATE.env to backend/.env
[ ] Filled in required values
[ ] Tested backend starts: python main.py
[ ] (Optional) Got OpenAI key
[ ] (Optional) Set up PostgreSQL
[ ] (Optional) Installed Redis
```

---

## 🎊 **You're Ready!**

With just the **required** items (5 minutes setup), you can run the full system!

Add optional services as you need them later.

**Next:** Implement authentication system! 🔐

