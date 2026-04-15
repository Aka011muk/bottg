import asyncio
import io
import logging
import os
from typing import Optional
from base64 import b64encode

from groq import Groq, APIError, APIConnectionError, RateLimitError
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.utils.keyboard import InlineKeyboardBuilder
from aiogram.types import FSInputFile
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from dotenv import load_dotenv

# --- LOGGING CONFIGURATION ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# --- ENVIRONMENT SETUP ---
load_dotenv()
BOT_TOKEN = os.getenv('BOT_TOKEN')
GROQ_API_KEY = os.getenv('GROQ_API_KEY')

if not BOT_TOKEN or not GROQ_API_KEY:
    logger.error("Missing required environment variables: BOT_TOKEN or GROQ_API_KEY")
    raise ValueError("Missing required environment variables")

# --- CLIENT INITIALIZATION ---
# Groq client initialized cleanly without proxy complications
client = Groq(api_key=GROQ_API_KEY)
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# --- CONSTANTS ---
MAX_RETRIES = 3
AI_TIMEOUT = 30
LLAMA_MODEL = "llama-3.1-70b-versatile"
SYSTEM_PROMPT = """Ты - опытный юрист из сервиса EasyLAW. 
Давай краткие, чёткие ответы (максимум 5-7 предложений) со ссылками на законы РК.
Указывай номера статей, где релевантно."""


# --- DOCUMENT GENERATION ---
def create_legal_doc(user_name: str, user_id: int, issue_text: str) -> io.BytesIO:
    """
    Create a professional pre-claim document (pretenziya) for legal disputes.
    
    Args:
        user_name: Full name of the user
        user_id: Telegram user ID
        issue_text: Description of the issue
    
    Returns:
        BytesIO object containing the .docx file
    """
    try:
        doc = Document()
        
        # Header
        header = doc.add_heading('ДОСУДЕБНАЯ ПРЕТЕНЗИЯ', 0)
        header.alignment = WD_ALIGN_PARAGRAPH.CENTER
        
        # Date
        date_p = doc.add_paragraph()
        date_p.add_run('Дата составления: ________________').italic = True
        
        # To whom section
        doc.add_paragraph()
        to_whom = doc.add_paragraph()
        to_whom.add_run('КОМУ: ').bold = True
        to_whom.add_run('[Insert Organization Name]')
        
        # From whom section
        from_whom = doc.add_paragraph()
        from_whom.add_run('ОТ: ').bold = True
        from_whom.add_run(f'{user_name}')
        
        # Contact info
        contact = doc.add_paragraph()
        contact.add_run('Telegram User ID: ').italic = True
        contact.add_run(f'{user_id}')
        
        doc.add_paragraph()
        
        # Main content
        subject = doc.add_heading('ПО ОГРАНИЧЕННОМУ ИСКУ', level=1)
        
        doc.add_paragraph(
            'При настоящим заявляю о нарушении моих прав со следующим описанием ситуации:'
        )
        
        issue_para = doc.add_paragraph(issue_text)
        issue_para.paragraph_format.left_indent = 720000
        
        doc.add_paragraph()
        
        # Legal basis
        basis = doc.add_heading('Основание', level=2)
        
        doc.add_paragraph(
            'Охрана настоящих прав: '
            'Трудовой кодекс РК, Гражданский кодекс РК, '
            'Конституция РК, а также '
            'российским и международным правом.'
        )
        
        doc.add_paragraph()
        
        # Demands
        demands = doc.add_heading('ТРЕБОВАНИЯ', level=2)
        
        requirements = [
            'На основании вышеизложенного, '
            'ПРОШУ вас УСТРАНИТЬ данные нарушения '
            'в течение 7 календарных дней с момента '
            'получения этого НАПРАВЛЕНИЯ, '
            'в противном случае '
            'буду вынужден '
            'подать жалобу '
            'в юридическое учреждение.'
        ]
        
        for idx, req in enumerate(requirements, 1):
            doc.add_paragraph(req, style='List Number')
        
        doc.add_paragraph()
        doc.add_paragraph()
        
        # Signature section
        sig_table = doc.add_table(rows=2, cols=2)
        sig_table.autofit = False
        
        sig_table.rows[0].cells[0].text = 'Подпись: ____________________'
        sig_table.rows[0].cells[1].text = 'Дата: ____________________'
        sig_table.rows[1].cells[0].text = 'Signature'
        sig_table.rows[1].cells[1].text = 'Date'
        
        file_stream = io.BytesIO()
        doc.save(file_stream)
        file_stream.seek(0)
        
        logger.info(f"Legal document created successfully for user {user_id}")
        return file_stream
        
    except Exception as e:
        logger.error(f"Error creating legal document: {str(e)}")
        raise


# --- AI VISION & DOCUMENT ANALYSIS ---
async def analyze_document_image(image_data: bytes) -> Optional[str]:
    """
    Analyze a legal document image using Groq's Llama-3 vision capabilities.
    
    Args:
        image_data: Binary image data
    
    Returns:
        AI analysis of the document or None if error occurs
    """
    try:
        image_b64 = b64encode(image_data).decode('utf-8')
        
        response = await asyncio.wait_for(
            asyncio.to_thread(
                client.chat.completions.create,
                model=LLAMA_MODEL,
                messages=[
                    {
                        "role": "user",
                        "content": [
                            {
                                "type": "text",
                                "text": "Ты - юрист. Проанализируй это изображение правового документа. "
                                        "Определи: 1) Тип документа, 2) Ключевые сроки, 3) Основные требования, "
                                        "4) Риски для получателя. Ответь на русском языке."
                            },
                            {
                                "type": "image",
                                "source": {
                                    "type": "base64",
                                    "media_type": "image/jpeg",
                                    "data": image_b64
                                }
                            }
                        ]
                    }
                ],
                max_tokens=1024
            ),
            timeout=AI_TIMEOUT
        )
        
        analysis = response.choices[0].message.content
        logger.info(f"Document analysis completed successfully")
        return analysis
        
    except asyncio.TimeoutError:
        logger.error("Document analysis request timed out")
        return None
    except (APIError, APIConnectionError, RateLimitError) as e:
        logger.error(f"Groq API error during image analysis: {str(e)}")
        return None
    except Exception as e:
        logger.error(f"Unexpected error in image analysis: {str(e)}")
        return None


# --- AI LEGAL ADVICE ---
async def get_ai_advice(text: str) -> str:
    """
    Get legal advice from Groq's Llama-3 model with retry logic.
    
    Args:
        text: User question or issue description
    
    Returns:
        AI-generated legal advice or error message
    """
    for attempt in range(MAX_RETRIES):
        try:
            response = await asyncio.wait_for(
                asyncio.to_thread(
                    client.chat.completions.create,
                    model=LLAMA_MODEL,
                    messages=[
                        {"role": "system", "content": SYSTEM_PROMPT},
                        {"role": "user", "content": text}
                    ],
                    temperature=0.3,
                    max_tokens=512
                ),
                timeout=AI_TIMEOUT
            )
            
            advice = response.choices[0].message.content
            logger.info(f"AI advice generated successfully (attempt {attempt + 1})")
            return advice
            
        except asyncio.TimeoutError:
            logger.warning(f"AI request timed out (attempt {attempt + 1}/{MAX_RETRIES})")
            if attempt == MAX_RETRIES - 1:
                return "⚠️ Запрос истек по времени. Попробуйте позже или переформулируйте вопрос."
            await asyncio.sleep(1)
            
        except RateLimitError:
            logger.warning(f"Rate limit hit (attempt {attempt + 1}/{MAX_RETRIES})")
            if attempt == MAX_RETRIES - 1:
                return "⚠️ Слишком много запросов. Подождите минуту и попробуйте снова."
            await asyncio.sleep(5)
            
        except (APIError, APIConnectionError) as e:
            logger.error(f"API error: {str(e)} (attempt {attempt + 1}/{MAX_RETRIES})")
            if attempt == MAX_RETRIES - 1:
                return f"❌ Ошибка сервиса: {str(e)[:100]}. Попробуйте позже."
            await asyncio.sleep(2)
            
        except Exception as e:
            logger.error(f"Unexpected error in AI advice: {str(e)}")
            return f"❌ Неожиданная ошибка: {str(e)[:100]}"
    
    return "❌ Не удалось получить совет. Попробуйте позже."


# --- KEYBOARDS ---
def get_main_kb() -> types.InlineKeyboardMarkup:
    """Create main menu keyboard."""
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="📄 Создать претензию (.docx)", callback_data="gen_doc"))
    builder.row(types.InlineKeyboardButton(text="📸 Проверить документ", callback_data="check_doc"))
    builder.row(types.InlineKeyboardButton(text="📞 SOS: Контакты госорганов", callback_data="sos_contacts"))
    builder.row(types.InlineKeyboardButton(text="⚖️ Юридическая консультация", callback_data="law_help"))
    return builder.as_markup()


def get_sos_kb() -> types.InlineKeyboardMarkup:
    """Create SOS detailed contacts keyboard."""
    builder = InlineKeyboardBuilder()
    builder.row(types.InlineKeyboardButton(text="← Назад", callback_data="back_menu"))
    return builder.as_markup()


# --- COMMAND HANDLERS ---
@dp.message(Command("start"))
async def start(message: types.Message):
    """Handle /start command."""
    try:
        logger.info(f"User {message.from_user.id} started bot")
        await message.answer(
            "⚖️ <b>EasyLAW: Твой инструмент защиты прав</b>\n\n"
            "Я помогу тебе не только советом, но и делом — составлю готовый документ для подачи жалобы.\n\n"
            "Выбери действие:",
            parse_mode="HTML",
            reply_markup=get_main_kb()
        )
    except Exception as e:
        logger.error(f"Error in start handler: {str(e)}")
        await message.answer("❌ Произошла ошибка. Попробуйте позже.")


@dp.message(Command("help"))
async def help_command(message: types.Message):
    """Handle /help command."""
    try:
        help_text = (
            "<b>Команды бота:</b>\n"
            "/start - Главное меню\n"
            "/help - Показать эту справку\n\n"
            "<b>Функции:</b>\n"
            "📄 <b>Создать претензию</b> - Генерирует документ .docx\n"
            "📸 <b>Проверить документ</b> - Анализирует фото документа\n"
            "📞 <b>SOS контакты</b> - Экстренные контакты госорганов\n"
            "⚖️ <b>Консультация</b> - Получи юридический совет\n\n"
            "Просто напиши свой вопрос или описание проблемы!"
        )
        await message.answer(help_text, parse_mode="HTML")
    except Exception as e:
        logger.error(f"Error in help handler: {str(e)}")


# --- CALLBACK QUERY HANDLERS ---
@dp.callback_query(F.data == "sos_contacts")
async def sos_callback(callback: types.CallbackQuery):
    """Handle SOS contacts callback."""
    try:
        contacts = (
            "<b>🇰🇿 Куда обращаться в Казахстане:</b>\n\n"
            "📞 <b>1411</b> — Единый контакт-центр социально-трудовой сферы\n"
            "Режим работы: 24/7 | Консультации бесплатные\n\n"
            "📞 <b>1414</b> — eGov (консультации по гос. услугам)\n"
            "Режим работы: Пн-Пт 9:00-18:00 | СБ 9:00-13:00\n\n"
            "🌐 <b>eOtinish.kz</b> — Портал подачи жалоб\n"
            "Онлайн подача жалоб в любой госорган РК\n\n"
            "📍 <b>Департамент труда и соцзащиты</b>\n"
            "Есть в каждом областном центре | www.enbek.kz\n\n"
            "⚖️ <b>Судебная система</b>\n"
            "Районные суды | Областные суды | www.adilet.zan.kz\n\n"
            "🚨 <b>Экстренные номера:</b>\n"
            "🚨 102 — Полиция\n"
            "🏥 103 — Скорая помощь\n"
            "🔥 101 — Пожарная служба"
        )
        await callback.message.edit_text(
            contacts,
            parse_mode="HTML",
            reply_markup=get_sos_kb()
        )
        await callback.answer()
        logger.info(f"User {callback.from_user.id} viewed SOS contacts")
    except Exception as e:
        logger.error(f"Error in sos_callback: {str(e)}")
        await callback.answer("❌ Ошибка при загрузке контактов", show_alert=True)


@dp.callback_query(F.data == "law_help")
async def law_help_callback(callback: types.CallbackQuery):
    """Handle legal help request."""
    try:
        await callback.message.answer(
            "📝 <b>Задайте свой вопрос</b>\n\n"
            "Напишите конкретное описание вашей правовой проблемы. "
            "Примеры:\n"
            "• Работодатель не выплатил зарплату\n"
            "• Нарушены мои трудовые права\n"
            "• Как составить договор?\n\n"
            "Я помогу вам с консультацией на основе законодательства РК.",
            parse_mode="HTML"
        )
        await callback.answer()
    except Exception as e:
        logger.error(f"Error in law_help_callback: {str(e)}")
        await callback.answer("❌ Ошибка", show_alert=True)


@dp.callback_query(F.data == "gen_doc")
async def doc_request_callback(callback: types.CallbackQuery):
    """Handle document generation request."""
    try:
        await callback.message.answer(
            "📄 <b>Создание претензии</b>\n\n"
            "Напишите краткое описание вашей проблемы. Примеры:\n"
            "• Работодатель не выплатил зарплату за март (ТК РК)\n"
            "• Требую вернуть залог за квартиру (ГК РК)\n"
            "• Нарушены условия гарантии товара\n\n"
            "На основе вашего описания я создам готовый документ в формате .docx",
            parse_mode="HTML"
        )
        await callback.answer()
    except Exception as e:
        logger.error(f"Error in doc_request_callback: {str(e)}")


@dp.callback_query(F.data == "check_doc")
async def check_doc_callback(callback: types.CallbackQuery):
    """Handle document check request."""
    try:
        await callback.message.answer(
            "📸 <b>Анализ документа</b>\n\n"
            "Отправьте фотографию или скан правового документа, и я проанализирую его:\n"
            "✅ Определю тип документа\n"
            "✅ Выделю ключевые сроки\n"
            "✅ Укажу основные требования\n"
            "✅ Предупрежу об опасностях\n\n"
            "Поддерживаемые форматы: JPG, PNG, PDF (как изображение)",
            parse_mode="HTML"
        )
        await callback.answer()
    except Exception as e:
        logger.error(f"Error in check_doc_callback: {str(e)}")


@dp.callback_query(F.data == "back_menu")
async def back_menu_callback(callback: types.CallbackQuery):
    """Return to main menu."""
    try:
        await callback.message.edit_text(
            "⚖️ <b>EasyLAW: Твой инструмент защиты прав</b>\n\n"
            "Выбери действие:",
            parse_mode="HTML",
            reply_markup=get_main_kb()
        )
        await callback.answer()
    except Exception as e:
        logger.error(f"Error in back_menu_callback: {str(e)}")


# --- MESSAGE HANDLERS ---
@dp.message(F.photo)
async def handle_photo(message: types.Message):
    """Handle photo messages for document analysis."""
    try:
        logger.info(f"User {message.from_user.id} sent photo for analysis")
        
        file_info = await bot.get_file(message.photo[-1].file_id)
        image_data = await bot.download_file(file_info.file_path)
        
        loading_msg = await message.answer(
            "⏳ <i>Анализирую документ...</i>",
            parse_mode="HTML"
        )
        
        analysis = await analyze_document_image(image_data.read())
        
        if analysis:
            await loading_msg.delete()
            await message.answer(
                f"<b>📋 Анализ документа:</b>\n\n{analysis}",
                parse_mode="HTML"
            )
        else:
            await loading_msg.edit_text(
                "⚠️ Не удалось проанализировать документ. "
                "Убедитесь, что изображение четкое и содержит текст."
            )
        
    except Exception as e:
        logger.error(f"Error handling photo: {str(e)}")
        await message.answer(f"❌ Ошибка при обработке фото: {str(e)[:100]}")


@dp.message(F.text)
async def handle_text(message: types.Message):
    """Handle text messages - provide legal advice or generate document."""
    try:
        logger.info(f"User {message.from_user.id} sent text: {message.text[:50]}...")
        
        doc_keywords = ["зарплат", "увольнение", "возврат", "не платят", "не выплачивает", 
                       "нарушение", "компенсация", "претензия", "претензию", "составить", "создать"]
        
        is_doc_request = any(keyword in message.text.lower() for keyword in doc_keywords)
        
        if is_doc_request and len(message.text) > 10:
            processing_msg = await message.answer(
                "⏳ <i>Генерирую документ для вас...</i>",
                parse_mode="HTML"
            )
            
            try:
                doc_file = create_legal_doc(
                    message.from_user.full_name or "Заявитель",
                    message.from_user.id,
                    message.text
                )
                
                input_file = types.BufferedInputFile(
                    doc_file.read(),
                    filename="Pretenziya_EasyLAW.docx"
                )
                
                await processing_msg.delete()
                await message.answer_document(
                    input_file,
                    caption=(
                        "✅ <b>Ваш документ готов!</b>\n\n"
                        "📋 <b>Что делать дальше:</b>\n"
                        "1. Скачайте файл\n"
                        "2. Впишите название компании/организации\n"
                        "3. Распечатайте и подпишите\n"
                        "4. Отправьте адресату (письмом с уведомлением)\n"
                        "5. Сохраните копию для себя\n\n"
                        "⏰ Ответ должен прийти в течение 7 дней!"
                    ),
                    parse_mode="HTML"
                )
                logger.info(f"Document generated successfully for user {message.from_user.id}")
            except Exception as e:
                logger.error(f"Error generating document: {str(e)}")
                await processing_msg.edit_text(f"❌ Ошибка при создании документа: {str(e)[:100]}")
        
        else:
            advice_msg = await message.answer(
                "⏳ <i>Консультирую...</i>",
                parse_mode="HTML"
            )
            
            advice = await get_ai_advice(message.text)
            
            await advice_msg.edit_text(
                advice,
                parse_mode="Markdown"
            )
            logger.info(f"Advice provided to user {message.from_user.id}")
    
    except Exception as e:
        logger.error(f"Error handling text: {str(e)}")
        await message.answer(f"❌ Произошла ошибка: {str(e)[:100]}")


# --- MAIN FUNCTION ---
async def main():
    """Main bot function."""
    try:
        logger.info("Starting EasyLAW Bot...")
        await dp.start_polling(bot, allowed_updates=dp.resolve_used_update_types())
    except Exception as e:
        logger.error(f"Critical error in main: {str(e)}")
    finally:
        await bot.session.close()


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Bot stopped by user")
    except Exception as e:
        logger.error(f"Fatal error: {str(e)}")