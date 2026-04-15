# Quick Start Guide - EasyLAW Bot 🚀

## Setup (5 minutes)

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Get API Keys

**Telegram Bot Token:**
- Open Telegram
- Search for [@BotFather](https://t.me/botfather)
- Type `/newbot`
- Follow instructions
- Copy your token (format: `1234567890:ABCDEFGhijklmnop...`)

**Groq API Key:**
- Visit https://console.groq.com
- Sign up or login
- Create API key
- Copy your key (format: `gsk_...`)

### 3. Configure Environment
```bash
# Windows
copy .env.example .env

# Linux/Mac
cp .env.example .env

# Edit .env with your favorite editor
# Add your BOT_TOKEN and GROQ_API_KEY
```

**Example .env file:**
```env
BOT_TOKEN=1234567890:ABCDEFGhijklmnop-ZaBcDeFgHiJkLmNoPqRs
GROQ_API_KEY=gsk_your_actual_key_here
```

### 4. Run Bot
```bash
python bot.py
```

You should see:
```
2026-04-14 12:00:00,000 - __main__ - INFO - Starting EasyLAW Bot...
```

Bot is now running! 🎉

---

## First Test

1. Open Telegram
2. Find your bot (search for the name you gave @BotFather)
3. Click `/start`
4. You should see the main menu with 4 options:
   - 📄 Создать претензию (.docx)
   - 📸 Проверить документ
   - 📞 SOS: Контакты госорганов
   - ⚖️ Юридическая консультация

---

## Quick Tests

### Test 1: Document Generation
1. Click "📄 Создать претензию"
2. Type: "Работодатель не выплатил зарплату за март"
3. Wait for bot to generate
4. Receive .docx file
5. ✅ Document generation works!

### Test 2: Legal Advice
1. Click "⚖️ Юридическая консультация"
2. Ask: "Какие мои права если работодатель не платит?"
3. Get legal advice with law references
4. ✅ AI consultation works!

### Test 3: Emergency Contacts
1. Click "📞 SOS: Контакты госорганов"
2. See government agency contacts
3. Click "← Назад" to return to menu
4. ✅ SOS feature works!

### Test 4: Document Analysis (Optional)
1. Click "📸 Проверить документ"
2. Send a photo of any legal document
3. Bot analyzes and provides insights
4. ✅ Vision feature works!

---

## Stop Bot

Press `Ctrl+C` in terminal

```
2026-04-14 12:05:00,000 - __main__ - INFO - Bot stopped by user
```

---

## Troubleshooting

### Bot won't start: "Missing required environment variables"
- ✅ Check `.env` file exists in project folder
- ✅ Verify BOT_TOKEN is set
- ✅ Verify GROQ_API_KEY is set
- ✅ No quotes around values needed

### Message: "❌ Неожиданная ошибка"
- Check bot.py logs (terminal output)
- Verify API keys are correct
- Try simple text message first

### Rate limit message: "⚠️ Слишком много запросов"
- Normal on Groq free tier (30 requests/minute)
- Wait 1 minute
- Try again
- Consider upgrading on groq.com

### Photo analysis: "Not a valid file type"
- Use JPG or PNG format
- Ensure image is clear
- Under 20MB file size

---

## File Structure

```
hack/
├── bot.py                      # Main bot code (553 lines)
├── requirements.txt            # Python packages
├── .env                        # Your credentials (DO NOT COMMIT!)
├── .env.example               # Credential template
├── .gitignore                 # Git exclusions
├── README.md                  # Full documentation
├── QUICK_START.md            # This file
└── REFACTORING_SUMMARY.md    # Technical details
```

---

## Next Steps

### For Production
1. Set up virtual environment
2. Use environment variables on server
3. Monitor logs regularly
4. Set up error notifications
5. Consider database for user history

### For Development
1. Review `README.md` for architecture
2. Check `REFACTORING_SUMMARY.md` for technical details
3. Modify prompts in `SYSTEM_PROMPT` variable
4. Add new features as needed

### For Hackathon Demo
Just run: `python bot.py` and demonstrate to judges!

---

## Demo Script (2 minutes)

1. **Start bot**: `python bot.py`
2. **Send /start**: Show main menu
3. **Demo document generation**:
   - Click 📄
   - Type: "Работодатель не выплатил зарплату за март"
   - Show generated .docx file
4. **Demo AI consultation**:
   - Click ⚖️
   - Ask: "Какие законы защищают мои права?"
   - Show AI answer with law references
5. **Demo SOS contacts**:
   - Click 📞
   - Show government agencies
6. **Close**: Ctrl+C

**Total time: 2 minutes** ⏱️

---

## Support

- See `README.md` for detailed information
- Check `REFACTORING_SUMMARY.md` for architecture
- Review bot.py comments for code explanations
- Check error logs for troubleshooting

---

## Success! 🎉

Your EasyLAW bot is ready to help users with legal rights protection!

Questions? Review the documentation files in this project.
