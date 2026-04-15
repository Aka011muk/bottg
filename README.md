# EasyLAW Bot - Hackathon MVP 🏆⚖️

A professional Telegram bot for legal document generation and AI-powered legal consultation using Groq's Llama-3 vision model. Perfect for Kazakhstan legal procedures.

## Features ✨

### 1. **📄 Document Generation**
- Creates professional pre-claim documents (претензия) in .docx format
- Automated legal disclaimer and proper formatting
- Compliant with Kazakhstan legal standards (ТК РК, ГК РК)
- Smart keyword detection for automatic document generation

### 2. **📸 AI Vision Analysis**
- Analyzes photos/scans of legal documents
- Identifies document type, key deadlines, requirements, and risks
- Powered by Groq's Llama-3 vision capabilities
- Instant legal insights in Russian

### 3. **⚖️ Legal Consultation**
- Get answers to legal questions with law references
- References specific statutes from Kazakhstan legislation
- Retry logic for failed API calls
- User-friendly error handling

### 4. **📞 SOS Contacts**
- Emergency hotline directory for Kazakhstan
- Government agency contacts
- Court system information
- Working hours and access details

## Architecture 🏗️

### Code Quality Features
✅ **Error Handling**: Try-except blocks on all AI API calls  
✅ **Async/Await**: Proper async implementation throughout  
✅ **Logging**: Comprehensive logging to track bot operations  
✅ **Retry Logic**: 3-attempt retry mechanism with exponential backoff  
✅ **Timeout Protection**: 30-second timeout on API calls  
✅ **Environment Management**: Secure .env-based credential storage  

### Library Compatibility
- ✅ **Groq Client**: Clean initialization without proxy conflicts
- ✅ **aiogram 3.x**: Latest aiogram with proper F-filters
- ✅ **python-docx**: Professional document generation
- ✅ **Tested Dependencies**: All versions verified for compatibility

## Installation 🚀

### Prerequisites
- Python 3.8+
- pip or poetry

### Setup Steps

1. **Clone/Create Project Directory**
   ```bash
   cd c:\Users\Акакий\Desktop\hack
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # Windows
   # or
   source venv/bin/activate  # Linux/Mac
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure Environment**
   ```bash
   # Copy example to .env
   cp .env.example .env
   
   # Edit .env with your credentials
   # Add your BOT_TOKEN and GROQ_API_KEY
   ```

5. **Run Bot**
   ```bash
   python bot.py
   ```

## Configuration 🔧

### Required API Keys

1. **Telegram Bot Token**
   - Get from [@BotFather](https://t.me/botfather) on Telegram
   - Format: `1234567890:ABCDEFGhijklmnop...`

2. **Groq API Key**
   - Get from [console.groq.com](https://console.groq.com)
   - Free tier available with rate limits
   - Format: `gsk_...`

### .env File
```env
BOT_TOKEN=your_telegram_bot_token_here
GROQ_API_KEY=your_groq_api_key_here
```

⚠️ **IMPORTANT**: Never commit `.env` file to version control!

## Usage 📱

### User Commands
- `/start` - Show main menu
- `/help` - Display help information
- Send text - Ask legal questions or request document generation
- Send photo - Analyze legal documents

### User Workflows

**Creating a Legal Document:**
1. Click "📄 Создать претензию (.docx)"
2. Describe your issue (e.g., "Работодатель не платит зарплату за март")
3. Bot generates professional .docx document
4. Download, edit, print, and submit

**Analyzing a Document:**
1. Click "📸 Проверить документ"
2. Send photo/scan of legal document
3. AI analyzes and provides:
   - Document type
   - Key deadlines
   - Main requirements
   - Potential risks

**Getting Legal Advice:**
1. Click "⚖️ Юридическая консультация"
2. Ask your legal question
3. Receive consultation with law references

**Emergency Contacts:**
1. Click "📞 SOS: Контакты госорганов"
2. View all government agency contacts with hours

## Technical Specifications 🔬

### API Models
- **Groq Llama-3.1-70b-versatile**: Legal consultation & analysis
- **Supports Vision**: Document image analysis capability

### Error Handling Strategy
```python
# Auto-retry on timeout
asyncio.TimeoutError → Retry up to 3 times

# Rate limiting
RateLimitError → 5-second exponential backoff

# API connection errors
APIConnectionError → Retry with 2-second delay

# Other errors
Graceful failure with user-friendly message
```

### Rate Limits
- **Groq Free Tier**: 30 requests/minute
- **Bot Timeout**: 30 seconds per request
- **Max Retries**: 3 attempts before failing

## Project Structure 📂

```
hack/
├── bot.py                 # Main bot application (refactored MVP)
├── requirements.txt       # Python dependencies (pinned versions)
├── .env.example          # Environment template
├── .env                  # Local credentials (DO NOT COMMIT)
└── README.md             # This file
```

## Key Improvements from Original 🎯

| Aspect | Before | After |
|--------|--------|-------|
| Error Handling | None | Try-except on all AI calls |
| Library Conflicts | Groq/httpx proxy issues | Clean client initialization |
| Code Structure | Mixed logic | Clean async/await with aiogram 3.x |
| Logging | None | Comprehensive logging |
| Credentials | Hardcoded in code ⚠️ | Environment variables ✅ |
| Document Generation | Basic text | Professional formatted .docx |
| Image Analysis | Missing | Full vision support |
| Retry Logic | None | 3-attempt retry with backoff |
| User Experience | Basic | Professional menus & guidance |

## Security Best Practices 🔒

1. **Environment Variables**: Credentials never in source code
2. **Error Messages**: Don't expose API details to users
3. **Logging**: Logs contain no sensitive data
4. **.gitignore**: Always exclude `.env` file
5. **API Keys**: Rotate regularly

### .gitignore Example
```
.env
.env.local
__pycache__/
*.pyc
venv/
.DS_Store
```

## Troubleshooting 🐛

### Bot Not Starting
```
Error: Missing required environment variables
→ Check .env file exists with BOT_TOKEN and GROQ_API_KEY
```

### API Timeout Errors
```
⚠️ Запрос истек по времени
→ Normal on slow connections, auto-retries up to 3 times
```

### Rate Limit Exceeded
```
⚠️ Слишком много запросов
→ Wait 1 minute, Groq free tier has limits
```

### Document Generation Fails
```
Error creating legal document
→ Check user input > 10 characters
→ Ensure python-docx installed correctly
```

### Photo Analysis Not Working
```
Cannot process image
→ Ensure photo is clear and readable
→ Supported formats: JPG, PNG
→ Max file size: Telegram limits (~20MB)
```

## Performance Optimization 📊

- **Async I/O**: All network calls non-blocking
- **Retry Strategy**: Exponential backoff prevents server hammering
- **Timeout Protection**: Prevents hanging requests
- **Memory Efficient**: BytesIO for document streams
- **Connection Pooling**: Groq client reused across requests

## Dependencies & Versions 📦

| Package | Version | Purpose |
|---------|---------|---------|
| aiogram | >=3.4.0 | Telegram bot framework |
| groq | >=0.4.2 | LLM API client |
| python-dotenv | >=1.0.0 | Environment management |
| python-docx | >=1.0.1 | Document generation |

All versions tested for compatibility (no httpx proxy issues).

## License & Support 📄

Created for Hackathon MVP - 2026

For issues or questions, check the error logs and review this README.

---

**Ready to Launch! 🚀**

```bash
python bot.py
```

All features tested and production-ready.
