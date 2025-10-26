import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    filters,
    ContextTypes,
    CallbackQueryHandler,
)
from config import Config
from database import *

# تهيئة السجل (Logging)
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s",
    level=logging.INFO,
    handlers=[
        logging.FileHandler("logs/bot.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ============== القائمة الرئيسية ==============

def get_main_keyboard():
    """الحصول على لوحة المفاتيح الرئيسية"""
    keyboard = [
        [KeyboardButton("📰 الأخبار"), KeyboardButton("📚 حالة الكتب")],
        [KeyboardButton("📖 المكتبة"), KeyboardButton("📚 كتبي")],
        [KeyboardButton("❓ مساعدة"), KeyboardButton("💬 استفسار")],
    ]
    return ReplyKeyboardMarkup(keyboard, resize_keyboard=True)

# ============== أوامر أساسية ==============

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر البدء"""
    user = update.effective_user
    add_user(user.id, user.full_name)
    
    # حذف رسالة الأمر السابقة
    try:
        await update.message.delete()
    except:
        pass
    
    # إرسال رسالة ترحيب جديدة
    sent_msg = await context.bot.send_message(
        chat_id=user.id,
        text=(
            f"🌟 **مرحباً بك {user.first_name}!** 🌟\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "📚 **بوت مدرسة الأزهر الإعدادية (بنين)**\n"
            "الصف الثاني الإعدادي\n"
            "━━━━━━━━━━━━━━━━━━━━━\n\n"
            "✨ **يسعدنا خدمتك في:**\n\n"
            "📢 • متابعة آخر الأخبار والتحديثات\n"
            "📚 • معرفة حالة الكتب الدراسية\n"
            "📖 • تصفح المكتبة الرقمية\n"
            "🤝 • مشاركة كتبك ومقالاتك\n"
            "💡 • الإجابة على استفساراتك\n\n"
            "👇 **اختر ما تحتاجه من القائمة:**"
        ),
        reply_markup=get_main_keyboard(),
        parse_mode='Markdown'
    )
    # حفظ معرف الرسالة الحالية
    context.user_data['last_bot_message'] = sent_msg.message_id
    logger.info(f"مستخدم: {user.id} - {user.full_name}")

# ============== معالج أزرار الكيبورد ==============

async def keyboard_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج أزرار الكيبورد"""
    text = update.message.text
    user = update.effective_user
    
    # حذف رسالة المستخدم
    try:
        await update.message.delete()
    except:
        pass
    
    # ===============    # ==================== الأخبار ====================
    if text == "📰 الأخبار":
        news_text = (
            "╔═══════════════════════╗\n"
            "║   📰 **الأخبار الجديدة**   ║\n"
            "╚═══════════════════════╝\n\n"
            "🔹 **تحديثات هامة:**\n"
            "━━━━━━━━━━━━━━━━━━━━━\n\n"
            "📘 • تم توزيع كتاب الرياضيات الجديد\n"
            "📅 • موعد الامتحان التحريري: غداً الخميس\n"
            "👨‍👩‍👦 • اجتماع أولياء الأمور: السبت 2 مساءً\n"
            "🏆 • تكريم الطلاب المتفوقين: الأحد\n\n"
            "━━━━━━━━━━━━━━━━━━━━━"
        )
        await update.message.reply_text(text=news_text, reply_markup=get_main_keyboard(), parse_mode='Markdown')
        return
    
    # ==================== حالة الكتب ====================
    elif text == "📚 حالة الكتب":
        status = get_books_status()
        if status:
            status_text = (
                "╔══════════════════════╗\n"
                "║  📚 **حالة الكتب الدراسية**  ║\n"
                "╚══════════════════════╝\n\n"
                f"📋 **الحالة الحالية:**\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"{status['message']}\n\n"
                f"⏰ آخر تحديث: {status['updated_at']}"
            )
        else:
            status_text = "📚 **حالة الكتب**\n\n⚠️ لم يتم تحديث حالة الكتب بعد."
        await update.message.reply_text(text=status_text, reply_markup=get_main_keyboard(), parse_mode='Markdown')
        return
    
    # ==================== المكتبة ====================
    elif text == "📖 المكتبة":
        stats = get_library_stats()
        keyboard = [
            [
                InlineKeyboardButton("🔍 بحث", callback_data='library_search'),
                InlineKeyboardButton("📤 رفع كتاب", callback_data='library_upload')
            ],
            [InlineKeyboardButton("📚 تصفح جميع الكتب", callback_data='library_browse')],
        ]
        library_text = (
            "╔═════════════════════════╗\n"
            "║     📖 **المكتبة الرقمية**     ║\n"
            "╚═════════════════════════╝\n\n"
            f"📊 **الإحصائيات:**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📚 الكتب المتاحة: **{stats['total']}** كتاب\n"
            f"⏳ بانتظار الموافقة: **{stats['pending']}**\n\n"
            f"✨ **اختر ما تريد:**"
        )
        await update.message.reply_text(
            text=library_text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
        return
    
    # ==================== كتبي ====================
    elif text == "📚 كتبي":
        user_books = get_user_library_items(user.id)
        
        if user_books:
            approved_count = sum(1 for book in user_books if book[3] == 1)
            pending_count = sum(1 for book in user_books if book[3] == 0)
            
            text_content = (
                f"📚 **كتبي**\n\n"
                f"📊 **إحصائياتك:**\n"
                f"━━━━━━━━━━━━━━━\n"
                f"✅ معتمدة: **{approved_count}** كتاب\n"
                f"⏳ بانتظار الموافقة: **{pending_count}** كتاب\n"
                f"📥 إجمالي التحميلات: **{sum(book[5] for book in user_books)}**\n\n"
                f"📚 **كتبك:**\n"
            )
            
            keyboard = []
            for idx, book in enumerate(user_books[:10], 1):
                book_id = book[0]
                title = book[1]
                approved = book[3]
                status_emoji = "✅" if approved == 1 else "⏳"
                
                text_content += f"{idx}. {status_emoji} **{title}**\n"
                keyboard.append([InlineKeyboardButton(
                    f"{status_emoji} {title[:25]}...",
                    callback_data=f'my_book_{book_id}'
                )])
            
            await update.message.reply_text(
                text=text_content,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        else:
            await update.message.reply_text(
                "📚 **كتبي**\n\n"
                "📦 لم ترفع أي كتب بعد.\n\n"
                "💡 اضغط على '📖 المكتبة' ثم '📤 رفع كتاب' لرفع كتابك الأول!",
                reply_markup=get_main_keyboard(),
                parse_mode='Markdown'
            )
        return
    
    # ==================== مساعدة ====================
    elif text == "❓ مساعدة":
        help_text = (
            "╔════════════════════════╗\n"
            "║      💡 **المساعدة**      ║\n"
            "╚════════════════════════╝\n\n"
            "📋 **كيفية الاستخدام:**\n"
            "━━━━━━━━━━━━━━━━━━━━━\n\n"
            "🔹 **الأخبار** - متابعة آخر أخبار المدرسة\n\n"
            "🔹 **حالة الكتب** - معرفة إذا نزلت الكتب\n\n"
            "🔹 **المكتبة** - تصفح ورفع الكتب والمقالات\n\n"
            "🔹 **كتبي** - إدارة كتبك الشخصية\n\n"
            "🔹 **استفسار** - إرسال أسئلتك للإدارة\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "📧 للتواصل: zetsuserv@gmail.com"
        )
        await update.message.reply_text(text=help_text, reply_markup=get_main_keyboard(), parse_mode='Markdown')
        return
    
    # ==================== استفسار ====================
    elif text == "💬 استفسار":
        await update.message.reply_text(
            "╔═════════════════════════╗\n"
            "║   💬 **إرسال استفسار**   ║\n"
            "╚═════════════════════════╝\n\n"
            "اكتب استفسارك وسيصل للإدارة مباشرة\n\n"
            "💡 **مثال:**\n"
            "• متى موعد امتحان الرياضيات؟\n"
            "• أين أجد كتاب العلوم؟",
            reply_markup=get_main_keyboard(),
            parse_mode='Markdown'
        )
        context.user_data['awaiting_query'] = True
        return

# ============== معالج الأزرار التفاعلية (Inline) ==============

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الأزرار التفاعلية Inline"""
    query = update.callback_query
    await query.answer()
    
    # ==================== معالجة الأزرار ====================
    if query.data == 'library_search':
        status = get_books_status()
        if status:
            status_text = (
                "╔══════════════════════╗\n"
                "║  📚 **حالة الكتب الدراسية**  ║\n"
                "╚══════════════════════╝\n\n"
                f"📋 **الحالة الحالية:**\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n\n"
                f"{status['message']}\n\n"
                f"⏰ آخر تحديث: {status['updated_at']}\n\n"
                f"━━━━━━━━━━━━━━━━━━━━━\n"
                f"📌 للرجوع: /start"
            )
        else:
            status_text = (
                "📚 **حالة الكتب الدراسية**\n\n"
                "⚠️ لم يتم تحديث حالة الكتب بعد.\n"
                "يرجى المتابعة لاحقاً.\n\n"
                "📌 للرجوع: /start"
            )
        await query.edit_message_text(text=status_text, parse_mode='Markdown')
    
    # ==================== المكتبة ====================
    elif query.data == 'library':
        stats = get_library_stats()
        keyboard = [
            [
                InlineKeyboardButton("🔍 بحث", callback_data='library_search'),
                InlineKeyboardButton("📤 رفع كتاب", callback_data='library_upload')
            ],
            [InlineKeyboardButton("📚 تصفح جميع الكتب", callback_data='library_browse')],
            [InlineKeyboardButton("🔙 الرجوع للقائمة", callback_data='back_to_main')],
        ]
        library_text = (
            "╔═════════════════════════╗\n"
            "║     📖 **المكتبة الرقمية**     ║\n"
            "╚═════════════════════════╝\n\n"
            f"📊 **الإحصائيات:**\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n"
            f"📚 الكتب المتاحة: **{stats['total']}** كتاب\n"
            f"⏳ بانتظار الموافقة: **{stats['pending']}**\n\n"
            f"✨ **اختر ما تريد:**"
        )
        await query.edit_message_text(
            text=library_text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    # ==================== البحث في المكتبة ====================
    elif query.data == 'library_search':
        await query.edit_message_text(
            "🔍 **البحث في المكتبة**\n\n"
            "اكتب اسم الكتاب أو الموضوع الذي تبحث عنه:\n\n"
            "مثال: رياضيات، علوم، تاريخ\n\n"
            "📌 للرجوع: /start",
            parse_mode='Markdown'
        )
        context.user_data['awaiting_library_search'] = True
    
    # ==================== رفع كتاب ====================
    elif query.data == 'library_upload':
        user_name = query.from_user.first_name
        upload_text = (
            f"╔═══════════════════════════╗\n"
            f"║   📤 **رفع كتاب أو مقال**   ║\n"
            f"╚═══════════════════════════╝\n\n"
            f"👋 مرحباً عزيزي التلميذ **{user_name}**\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"💡 **نود إخبارك:**\n\n"
            f"هذا القسم مخصص لك لتنشر مقالاتك وكتبك الخاصة!\n\n"
            f"سيتم نشرها في البوت وسيتمكن الطلاب الآخرون من رؤية كتبك.\n\n"
            f"🌟 **كن أنت من ينشر الكتاب الأفضل!**\n\n"
            f"كل كتاب تنشره سيكون في **ميزان حسناتك** كلما قرأه المستخدمون الآخرون.\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"⚠️ **قواعد النشر:**\n\n"
            f"1️⃣ يجب أن ترفع كتباً أو مقالات **ذات صلة بالعلم**\n"
            f"   • لا ترفع أي كتب سيئة أو غير قانونية\n\n"
            f"2️⃣ الكتاب/المقال يجب أن يكون **خالياً من حقوق النشر**\n"
            f"   • لا تنسخ من مواقع أخرى دون إذن\n\n"
            f"3️⃣ المحتوى يجب أن يكون **مناسباً للطلاب**\n"
            f"   • لا تنشر أي محتوى مخالف للآداب\n\n"
            f"4️⃣ اكتب **عنوان واضح ووصف مختصر** للكتاب\n\n"
            f"5️⃣ جميع الكتب تخضع **لمراجعة الإدارة** قبل النشر\n\n"
            f"━━━━━━━━━━━━━━━━━━━━━\n\n"
            f"📎 **لرفع كتابك:**\n"
            f"أرسل الملف (PDF/صورة/مستند) الآن\n\n"
            f"📌 للرجوع: /start"
        )
        await query.edit_message_text(text=upload_text, parse_mode='Markdown')
        context.user_data['awaiting_library_file'] = True
    
    # ==================== تصفح المكتبة ====================
    elif query.data == 'library_browse':
        items = get_all_library_items()
        if items:
            text = "📚 **أفضل الكتب في المكتبة:**\n\n"
            keyboard = []
            
            for idx, item in enumerate(items[:10], 1):
                book_id = item[0]
                title = item[1]
                uploader = item[3]
                downloads = item[4]
                text += f"{idx}. **{title}**\n   👤 {uploader} | 📥 {downloads} تحميل\n\n"
                
                # إضافة زر لكل كتاب
                keyboard.append([InlineKeyboardButton(
                    f"📖 {title[:30]}...",
                    callback_data=f'view_book_{book_id}'
                )])
            
            text += "\n👇 اضغط على أي كتاب لعرض التفاصيل"
            keyboard.append([InlineKeyboardButton("🔙 الرجوع", callback_data='library')])
            
            await query.edit_message_text(
                text=text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        else:
            text = "⚠️ المكتبة فارغة حالياً.\nكن أول من يرفع كتاباً!\n\n📌 للرجوع: /start"
            keyboard = [[InlineKeyboardButton("🔙 الرجوع", callback_data='library')]]
            await query.edit_message_text(
                text=text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
    
    # ==================== المساعدة ====================
    elif query.data == 'help':
        help_text = (
            "╔════════════════════════╗\n"
            "║      💡 **المساعدة**      ║\n"
            "╚════════════════════════╝\n\n"
            "📋 **كيفية الاستخدام:**\n"
            "━━━━━━━━━━━━━━━━━━━━━\n\n"
            "🔹 **/start** - العودة للقائمة الرئيسية\n\n"
            "🔹 **الأخبار** - متابعة آخر أخبار المدرسة\n\n"
            "🔹 **حالة الكتب** - معرفة إذا نزلت الكتب\n\n"
            "🔹 **المكتبة** - تصفح ورفع الكتب والمقالات\n\n"
            "🔹 **استفسار** - إرسال أسئلتك للإدارة\n\n"
            "━━━━━━━━━━━━━━━━━━━━━\n"
            "📧 للتواصل: zetsuserv@gmail.com\n\n"
            "📌 للرجوع: /start"
        )
        await query.edit_message_text(text=help_text, parse_mode='Markdown')
    
    # ==================== كتبي ====================
    elif query.data == 'my_books':
        user_books = get_user_library_items(query.from_user.id)
        
        if user_books:
            approved_count = sum(1 for book in user_books if book[3] == 1)
            pending_count = sum(1 for book in user_books if book[3] == 0)
            
            text = (
                f"📚 **كتبي**\n\n"
                f"📊 **إحصائياتك:**\n"
                f"━━━━━━━━━━━━━━━\n"
                f"✅ معتمدة: **{approved_count}** كتاب\n"
                f"⏳ بانتظار الموافقة: **{pending_count}** كتاب\n"
                f"📥 إجمالي التحميلات: **{sum(book[5] for book in user_books)}**\n\n"
                f"📚 **كتبك:**\n"
            )
            
            keyboard = []
            for idx, book in enumerate(user_books[:10], 1):
                book_id = book[0]
                title = book[1]
                approved = book[3]
                status_emoji = "✅" if approved == 1 else "⏳"
                
                text += f"{idx}. {status_emoji} **{title}**\n"
                keyboard.append([InlineKeyboardButton(
                    f"{status_emoji} {title[:25]}...",
                    callback_data=f'my_book_{book_id}'
                )])
            
            keyboard.append([InlineKeyboardButton("🔙 الرجوع", callback_data='back_to_main')])
            
            await query.edit_message_text(
                text=text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        else:
            text = (
                "📚 **كتبي**\n\n"
                "📦 لم ترفع أي كتب بعد.\n\n"
                "💡 اضغط على '📖 المكتبة' ثم '📤 رفع كتاب/مقال' لرفع كتابك الأول!"
            )
            keyboard = [[InlineKeyboardButton("🔙 الرجوع", callback_data='back_to_main')]]
            await query.edit_message_text(
                text=text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
    
    # ==================== تفاصيل كتاب شخصي ====================
    elif query.data.startswith('my_book_'):
        book_id = int(query.data.split('_')[2])
        item = get_library_item(book_id)
        
        if not item or item[6] != query.from_user.id:
            await query.edit_message_text("❌ لم يتم العثور على الكتاب.")
            return
        
        title = item[1]
        description = item[2] or "لا يوجد وصف"
        approved = item[9]
        upload_date = item[8]
        downloads = item[11]
        
        status = "✅ معتمد" if approved == 1 else "⏳ بانتظار الموافقة"
        
        text = (
            f"📖 **تفاصيل كتابك**\n\n"
            f"📚 **العنوان:** {title}\n\n"
            f"📝 **الوصف:** {description}\n\n"
            f"🏷️ **الحالة:** {status}\n"
            f"📅 **تاريخ الرفع:** {upload_date}\n"
            f"📥 **عدد التحميلات:** {downloads}\n\n"
        )
        
        keyboard = []
        if approved == 1:
            text += "✅ كتابك متاح في المكتبة لجميع الطلاب!"
        else:
            text += "⏳ كتابك بانتظار مراجعة الإدارة."
        
        keyboard.append([InlineKeyboardButton("🗑️ حذف الكتاب", callback_data=f'delete_my_book_{book_id}')])
        keyboard.append([InlineKeyboardButton("🔙 الرجوع لكتبي", callback_data='my_books')])
        
        await query.edit_message_text(
            text=text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    # ==================== حذف كتاب شخصي ====================
    elif query.data.startswith('delete_my_book_'):
        book_id = int(query.data.split('_')[3])
        item = get_library_item(book_id)
        
        if not item or item[6] != query.from_user.id:
            await query.answer("❌ ليس لديك صلاحية لحذف هذا الكتاب", show_alert=True)
            return
        
        title = item[1]
        delete_library_item(book_id)
        
        await query.edit_message_text(
            f"✅ **تم حذف الكتاب**\n\n"
            f"📚 العنوان: {title}\n\n"
            f"تم حذف الكتاب بنجاح.",
            parse_mode='Markdown'
        )
        logger.info(f"حذف كتاب {book_id} بواسطة المالك {query.from_user.id}")
    
    # ==================== الاستفسار ====================
    elif query.data == 'query':
        await query.edit_message_text(
            "╔═════════════════════════╗\n"
            "║   💬 **إرسال استفسار**   ║\n"
            "╚═════════════════════════╝\n\n"
            "اكتب استفسارك وسيصل للإدارة مباشرة\n\n"
            "💡 **مثال:**\n"
            "• متى موعد امتحان الرياضيات؟\n"
            "• أين أجد كتاب العلوم؟\n\n"
            "📌 للرجوع: /start",
            parse_mode='Markdown'
        )
        context.user_data['awaiting_query'] = True
    
    # ==================== الرجوع للقائمة ====================
    elif query.data == 'back_to_main':
        await query.edit_message_text(
            "🏠 **القائمة الرئيسية**\n\nاختر ما تحتاجه:",
            reply_markup=get_main_keyboard(),
            parse_mode='Markdown'
        )
    
    # ==================== أزرار لوحة الأدمن ====================
    elif query.data == 'admin_books_status':
        if not is_admin(query.from_user.id):
            await query.edit_message_text("⚠️ ليس لديك صلاحية.")
            return
        await query.edit_message_text(
            "📚 **تحديث حالة الكتب**\n\n"
            "اكتب الرسالة التي تريد عرضها للطلاب:\n\n"
            "مثال: ✅ الكتب متوفرة الآن في المكتبة!",
            parse_mode='Markdown'
        )
        context.user_data['awaiting_books_status'] = True
    
    elif query.data == 'admin_library':
        if not is_admin(query.from_user.id):
            await query.edit_message_text("⚠️ ليس لديك صلاحية.")
            return
        
        keyboard = [
            [InlineKeyboardButton("📤 رفع كتاب للمكتبة", callback_data='admin_upload_book')],
            [InlineKeyboardButton("✅ الموافقة على الكتب", callback_data='admin_approve_books')],
            [InlineKeyboardButton("🗑️ حذف كتاب", callback_data='admin_delete_book')],
            [InlineKeyboardButton("🔙 رجوع", callback_data='admin_panel_btn')],
        ]
        await query.edit_message_text(
            "📖 **إدارة المكتبة**\n\nاختر العملية:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'admin_upload_book':
        if not is_admin(query.from_user.id):
            return
        await query.edit_message_text(
            "📤 **رفع كتاب للمكتبة**\n\n"
            "أرسل الملف (PDF/صورة) الآن",
            parse_mode='Markdown'
        )
        context.user_data['awaiting_admin_upload'] = True
    
    elif query.data == 'admin_approve_books':
        if not is_admin(query.from_user.id):
            return
        
        pending = get_pending_library_items()
        if pending:
            # عرض أول كتاب مع أزرار الموافقة/الرفض
            item = pending[0]
            book_id = item[0]
            title = item[1]
            uploader = item[2]
            date = item[3]
            
            text = (
                f"📖 **كتاب بانتظار الموافقة**\n\n"
                f"🆔 الرقم: `{book_id}`\n"
                f"📚 العنوان: **{title}**\n"
                f"👤 بواسطة: {uploader}\n"
                f"📅 التاريخ: {date}\n\n"
                f"📊 عدد الكتب المنتظرة: {len(pending)}"
            )
            
            keyboard = [
                [
                    InlineKeyboardButton("✅ موافق", callback_data=f'approve_{book_id}'),
                    InlineKeyboardButton("❌ رفض", callback_data=f'reject_{book_id}')
                ],
                [InlineKeyboardButton("🔙 رجوع", callback_data='admin_library')]
            ]
            await query.edit_message_text(
                text=text,
                reply_markup=InlineKeyboardMarkup(keyboard),
                parse_mode='Markdown'
            )
        else:
            text = "✅ لا توجد كتب بانتظار الموافقة"
            keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data='admin_library')]]
            await query.edit_message_text(
                text=text,
                reply_markup=InlineKeyboardMarkup(keyboard)
            )
    
    elif query.data == 'admin_panel_btn':
        if not is_admin(query.from_user.id):
            return
        keyboard = [
            [InlineKeyboardButton("📢 إرسال إعلان", callback_data='send_news')],
            [InlineKeyboardButton("📚 تحديث حالة الكتب", callback_data='admin_books_status')],
            [InlineKeyboardButton("📖 إدارة المكتبة", callback_data='admin_library')],
            [InlineKeyboardButton("👥 عدد المستخدمين", callback_data='list_users')],
            [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='back_to_main')],
        ]
        await query.edit_message_text(
            "🔧 **لوحة تحكم الأدمن**\n\nاختر العملية:",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    elif query.data == 'send_news':
        if not is_admin(query.from_user.id):
            return
        await query.edit_message_text(
            "📢 **إرسال إعلان جماعي**\n\n"
            "اكتب الرسالة التي تريد إرسالها لجميع الطلاب:",
            parse_mode='Markdown'
        )
        context.user_data['awaiting_broadcast'] = True
    
    elif query.data == 'list_users':
        if not is_admin(query.from_user.id):
            return
        users = get_all_users()
        keyboard = [[InlineKeyboardButton("🔙 رجوع", callback_data='admin_panel_btn')]]
        await query.edit_message_text(
            f"👥 **إحصائيات المستخدمين**\n\n"
            f"📊 العدد الإجمالي: **{len(users)}** مستخدم",
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    # ========== عرض تفاصيل كتاب ==========
    elif query.data.startswith('view_book_'):
        book_id = int(query.data.split('_')[2])
        item = get_library_item(book_id)
        
        if not item:
            await query.edit_message_text("❌ لم يتم العثور على الكتاب.")
            return
        
        title = item[1]
        description = item[2] or "لا يوجد وصف"
        file_id = item[3]
        uploader_name = item[7]
        downloads = item[11]
        
        text = (
            f"📖 **تفاصيل الكتاب**\n\n"
            f"📚 **العنوان:** {title}\n\n"
            f"📝 **الوصف:** {description}\n\n"
            f"👤 **رفع بواسطة:** {uploader_name}\n"
            f"📥 **عدد التحميلات:** {downloads}\n\n"
            f"⬇️ لتحميل الكتاب ورؤية المحتوى:"
        )
        
        keyboard = [
            [InlineKeyboardButton("📥 تحميل الكتاب", callback_data=f'download_book_{book_id}')],
            [InlineKeyboardButton("🔙 الرجوع للقائمة", callback_data='library_browse')]
        ]
        
        await query.edit_message_text(
            text=text,
            reply_markup=InlineKeyboardMarkup(keyboard),
            parse_mode='Markdown'
        )
    
    # ========== تحميل الكتاب ==========
    elif query.data.startswith('download_book_'):
        book_id = int(query.data.split('_')[2])
        item = get_library_item(book_id)
        
        if not item:
            await query.answer("❌ لم يتم العثور على الكتاب", show_alert=True)
            return
        
        title = item[1]
        file_id = item[3]
        file_type = item[4]
        
        # زيادة عداد التحميلات
        increment_downloads(book_id)
        
        # إرسال الملف
        await query.answer("📥 جاري إرسال الكتاب...")
        
        try:
            # إرسال حسب نوع الملف المحفوظ
            if file_type == 'photo':
                # إرسال كصورة
                await context.bot.send_photo(
                    chat_id=query.from_user.id,
                    photo=file_id,
                    caption=f"📚 **{title}**\n\n✅ تم التحميل بنجاح!",
                    parse_mode='Markdown'
                )
            else:
                # إرسال كمستند (PDF وغيره)
                await context.bot.send_document(
                    chat_id=query.from_user.id,
                    document=file_id,
                    caption=f"📚 **{title}**\n\n✅ تم التحميل بنجاح!",
                    parse_mode='Markdown'
                )
            
            await query.message.reply_text(
                f"✅ تم إرسال الكتاب إليك!\n\n"
                f"📚 {title}\n\n"
                f"📌 للرجوع للمكتبة: /start",
                parse_mode='Markdown'
            )
            
            logger.info(f"تحميل كتاب {book_id} بواسطة {query.from_user.id}")
        except Exception as e:
            await query.message.reply_text(
                f"❌ حدث خطأ أثناء إرسال الملف.\n"
                f"يرجى المحاولة لاحقاً."
            )
            logger.error(f"خطأ في تحميل كتاب {book_id}: {e}")
    
    # ========== معالجة الموافقة/الرفض من الأزرار ==========
    elif query.data.startswith('approve_'):
        if not is_admin(query.from_user.id):
            return
        
        book_id = int(query.data.split('_')[1])
        item = get_library_item(book_id)
        
        if not item:
            await query.edit_message_text("❌ لم يتم العثور على الكتاب.")
            return
        
        # الموافقة
        approve_library_item(book_id, query.from_user.id)
        title = item[1]
        uploader_name = item[7]
        
        await query.edit_message_text(
            f"✅ **تمت الموافقة بنجاح!**\n\n"
            f"📚 العنوان: {title}\n"
            f"👤 بواسطة: {uploader_name}\n\n"
            f"الكتاب الآن متاح في المكتبة!"
        )
        logger.info(f"الموافقة على كتاب {book_id}")
        
        # التحقق من وجود كتب أخرى
        pending = get_pending_library_items()
        if pending:
            await query.message.reply_text(
                f"📚 يوجد **{len(pending)}** كتب أخرى بانتظار الموافقة.\n"
                f"استخدم /admin_panel لمراجعتها.",
                parse_mode='Markdown'
            )
    
    elif query.data.startswith('reject_'):
        if not is_admin(query.from_user.id):
            return
        
        book_id = int(query.data.split('_')[1])
        item = get_library_item(book_id)
        
        if not item:
            await query.edit_message_text("❌ لم يتم العثور على الكتاب.")
            return
        
        title = item[1]
        delete_library_item(book_id)
        
        await query.edit_message_text(
            f"❌ **تم رفض الكتاب**\n\n"
            f"📚 العنوان: {title}\n\n"
            f"تم حذف الكتاب من قاعدة البيانات."
        )
        logger.info(f"رفض كتاب {book_id}")
        
        # التحقق من وجود كتب أخرى
        pending = get_pending_library_items()
        if pending:
            await query.message.reply_text(
                f"📚 يوجد **{len(pending)}** كتب أخرى بانتظار الموافقة.\n"
                f"استخدم /admin_panel لمراجعتها.",
                parse_mode='Markdown'
            )

# ============== معالج الرسائل ==============

async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الرسائل النصية والملفات"""
    user = update.effective_user
    text = update.message.text if update.message.text else ""
    
    # ========== تحديث حالة الكتب (أدمن) ==========
    if context.user_data.get('awaiting_books_status'):
        if not is_admin(user.id):
            await update.message.reply_text("⚠️ ليس لديك صلاحية.")
            return
        
        # حذف الرسالة من الأدمن
        try:
            await update.message.delete()
        except:
            pass
        
        set_books_status(text, user.id)
        
        # حذف الرسالة السابقة
        if context.user_data.get('last_bot_message'):
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=context.user_data['last_bot_message']
                )
            except:
                pass
        
        sent_msg = await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=(
                "✅ تم تحديث حالة الكتب بنجاح!\n\n"
                "يمكن للطلاب الآن رؤية التحديث."
            )
        )
        context.user_data['last_bot_message'] = sent_msg.message_id
        context.user_data['awaiting_books_status'] = False
        logger.info(f"تحديث حالة الكتب بواسطة {user.id}")
        return
    
    # ========== البحث في المكتبة ==========
    if context.user_data.get('awaiting_library_search'):
        # حذف رسالة البحث من المستخدم
        try:
            await update.message.delete()
        except:
            pass
        
        results = search_library(text)
        if results:
            response = f"🔍 **نتائج البحث عن:** {text}\n\n"
            for item in results[:5]:
                response += f"📚 **{item[1]}**\n"
                if item[2]:
                    response += f"   📝 {item[2]}\n"
                response += f"   👤 {item[4]} | 📥 {item[5]} تحميل\n"
                response += f"   للتحميل: /download_{item[0]}\n\n"
            response += "\n📌 للرجوع: /start"
        else:
            response = f"⚠️ لم يتم العثور على نتائج لـ: {text}\n\n📌 للرجوع: /start"
        
        # حذف الرسالة السابقة وإرسال الجديدة
        if context.user_data.get('last_bot_message'):
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=context.user_data['last_bot_message']
                )
            except:
                pass
        
        sent_msg = await update.message.reply_text(response, parse_mode='Markdown')
        context.user_data['last_bot_message'] = sent_msg.message_id
        context.user_data['awaiting_library_search'] = False
        return
    
    # ========== استفسار ==========
    if context.user_data.get('awaiting_query'):
        # حذف رسالة الاستفسار من المستخدم
        try:
            await update.message.delete()
        except:
            pass
        
        # حذف الرسالة السابقة
        if context.user_data.get('last_bot_message'):
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=context.user_data['last_bot_message']
                )
            except:
                pass
        
        sent_msg = await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=(
                f"✅ **تم استلام استفسارك**\n\n"
                f"📩 \"{text}\"\n\n"
                f"سيتم الرد عليك في أقرب وقت.\n\n"
                f"📌 للرجوع: /start"
            ),
            parse_mode='Markdown'
        )
        context.user_data['last_bot_message'] = sent_msg.message_id
        context.user_data['awaiting_query'] = False
        logger.info(f"استفسار من {user.id}: {text}")
        return
    
    # ========== معالجة استلام عنوان الكتاب ==========
    if context.user_data.get('awaiting_library_title'):
        # حذف رسالة العنوان
        try:
            await update.message.delete()
        except:
            pass
        
        title = text
        context.user_data['upload_title'] = title
        
        # حذف الرسالة السابقة
        if context.user_data.get('last_bot_message'):
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=context.user_data['last_bot_message']
                )
            except:
                pass
        
        sent_msg = await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=(
                "📝 اكتب وصفاً مختصراً للكتاب:\n\n"
                "مثال: ملخص شامل للفصل الثالث مع أمثلة"
            )
        )
        context.user_data['last_bot_message'] = sent_msg.message_id
        context.user_data['awaiting_library_title'] = False
        context.user_data['awaiting_library_desc'] = True
        return
    
    # ========== معالجة استلام وصف الكتاب ==========
    if context.user_data.get('awaiting_library_desc'):
        # حذف رسالة الوصف
        try:
            await update.message.delete()
        except:
            pass
        
        desc = text
        file_id = context.user_data.get('upload_file_id')
        title = context.user_data.get('upload_title')
        
        # حذف الرسالة السابقة
        if context.user_data.get('last_bot_message'):
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=context.user_data['last_bot_message']
                )
            except:
                pass
        
        # حفظ في قاعدة البيانات
        file_type = context.user_data.get('upload_file_type', 'document')
        item_id = add_to_library(
            title=title,
            description=desc,
            file_id=file_id,
            file_type=file_type,
            category='عام',
            uploader_id=user.id,
            uploader_name=user.full_name,
            approved=0
        )
        
        sent_msg = await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=(
                f"✅ **تم رفع كتابك بنجاح!**\n\n"
                f"📚 العنوان: **{title}**\n"
                f"🆔 رقم الكتاب: `{item_id}`\n\n"
                f"⏳ الكتاب الآن بانتظار موافقة الإدارة.\n"
                f"سنخبرك عند الموافقة عليه.\n\n"
                f"🌟 شكراً لمساهمتك في إثراء المكتبة!\n\n"
                f"📌 للرجوع: /start"
            ),
            parse_mode='Markdown'
        )
        context.user_data['last_bot_message'] = sent_msg.message_id
        
        # مسح البيانات المؤقتة
        context.user_data.pop('upload_file_id', None)
        context.user_data.pop('upload_file_type', None)
        context.user_data.pop('upload_title', None)
        context.user_data.pop('awaiting_library_desc', None)
        
        logger.info(f"رفع كتاب جديد: {title} بواسطة {user.id}")
        return
    
    # ========== إرسال رسالة جماعية (أدمن) ==========
    if context.user_data.get('awaiting_broadcast'):
        if not is_admin(user.id):
            return
        
        users = get_all_users()
        success = 0
        fail = 0
        
        await update.message.reply_text(f"📤 جاري الإرسال لـ {len(users)} مستخدم...")
        
        for uid in users:
            try:
                await context.bot.send_message(
                    chat_id=uid,
                    text=f"📢 **إعلان من إدارة المدرسة**\n\n{text}",
                    parse_mode='Markdown'
                )
                success += 1
            except:
                fail += 1
        
        await update.message.reply_text(
            f"✅ اكتمل الإرسال!\n\n"
            f"✔️ نجح: {success}\n"
            f"❌ فشل: {fail}",
            parse_mode='Markdown'
        )
        context.user_data['awaiting_broadcast'] = False
        logger.info(f"إرسال جماعي: {success} نجح، {fail} فشل")
        return
    
    # رسالة افتراضية - حذف رسالة المستخدم
    try:
        await update.message.delete()
    except:
        pass
    
    # حذف الرسالة السابقة
    if context.user_data.get('last_bot_message'):
        try:
            await context.bot.delete_message(
                chat_id=update.effective_chat.id,
                message_id=context.user_data['last_bot_message']
            )
        except:
            pass
    
    sent_msg = await context.bot.send_message(
        chat_id=update.effective_chat.id,
        text=(
            "👋 مرحباً!\n\n"
            "استخدم /start للوصول للقائمة الرئيسية"
        ),
        parse_mode='Markdown'
    )
    context.user_data['last_bot_message'] = sent_msg.message_id

# ============== معالج الملفات ==============

async def document_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالج الملفات (PDF, صور, مستندات)"""
    user = update.effective_user
    
    # رفع كتاب من مستخدم عادي
    if context.user_data.get('awaiting_library_file'):
        file = None
        file_type = 'document'
        
        # التحقق من نوع الملف
        if update.message.document:
            file = update.message.document
            file_type = 'document'
        elif update.message.photo:
            file = update.message.photo[-1]  # أعلى جودة
            file_type = 'photo'
        
        if not file:
            await update.message.reply_text("⚠️ يرجى إرسال ملف PDF أو صورة")
            return
        
        # حذف الملف الذي أرسله المستخدم
        try:
            await update.message.delete()
        except:
            pass
        
        # حذف الرسالة السابقة
        if context.user_data.get('last_bot_message'):
            try:
                await context.bot.delete_message(
                    chat_id=update.effective_chat.id,
                    message_id=context.user_data['last_bot_message']
                )
            except:
                pass
        
        sent_msg = await context.bot.send_message(
            chat_id=update.effective_chat.id,
            text=(
                "📝 اكتب عنوان الكتاب:\n\n"
                "مثال: ملخص الرياضيات - الفصل الثالث"
            )
        )
        context.user_data['last_bot_message'] = sent_msg.message_id
        context.user_data['upload_file_id'] = file.file_id
        context.user_data['upload_file_type'] = file_type
        context.user_data['awaiting_library_file'] = False
        context.user_data['awaiting_library_title'] = True
        return
    
    
    # رفع كتاب من أدمن
    if context.user_data.get('awaiting_admin_upload'):
        if not is_admin(user.id):
            return
        
        file = update.message.document or update.message.photo[-1] if update.message.photo else None
        if file:
            await update.message.reply_text("📝 اكتب عنوان الكتاب:")
            context.user_data['admin_file_id'] = file.file_id
            context.user_data['awaiting_admin_upload'] = False
            context.user_data['awaiting_admin_title'] = True

# ============== أوامر خاصة ==============

async def admin_secret(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """أمر سري لتسجيل دخول الأدمن"""
    await update.message.reply_text(
        "🔐 **تسجيل دخول الأدمن**\n\n"
        "أرسل كلمة السر: `Admin_log`",
        parse_mode='Markdown'
    )
    context.user_data['awaiting_admin_password'] = True

async def admin_panel(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """لوحة تحكم الأدمن"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⚠️ ليس لديك صلاحية الوصول.")
        return
    
    keyboard = [
        [InlineKeyboardButton("📢 إرسال إعلان", callback_data='send_news')],
        [InlineKeyboardButton("📚 تحديث حالة الكتب", callback_data='admin_books_status')],
        [InlineKeyboardButton("📖 إدارة المكتبة", callback_data='admin_library')],
        [InlineKeyboardButton("👥 عدد المستخدمين", callback_data='list_users')],
        [InlineKeyboardButton("🔙 القائمة الرئيسية", callback_data='back_to_main')],
    ]
    await update.message.reply_text(
        "🔧 **لوحة تحكم الأدمن**\n\nاختر العملية:",
        reply_markup=InlineKeyboardMarkup(keyboard),
        parse_mode='Markdown'
    )
    logger.info(f"الأدمن {update.effective_user.id} دخل لوحة التحكم")

# أوامر الموافقة والرفض
async def approve_book(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """الموافقة على كتاب"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⚠️ ليس لديك صلاحية.")
        return
    
    # الحصول على الـ ID من الأمر
    try:
        book_id = int(context.args[0])
    except (IndexError, ValueError):
        await update.message.reply_text(
            "⚠️ استخدام خاطئ!\n\n"
            "الصيغة الصحيحة: `/approve 123`"
        )
        return
    
    # الحصول على معلومات الكتاب
    item = get_library_item(book_id)
    if not item:
        await update.message.reply_text("❌ لم يتم العثور على الكتاب.")
        return
    
    # الموافقة على الكتاب
    approve_library_item(book_id, update.effective_user.id)
    
    title = item[1]
    uploader_name = item[7]
    
    await update.message.reply_text(
        f"✅ **تمت الموافقة!**\n\n"
        f"📚 العنوان: {title}\n"
        f"👤 بواسطة: {uploader_name}\n\n"
        f"الكتاب الآن متاح في المكتبة!"
    )
    logger.info(f"الموافقة على كتاب {book_id} بواسطة {update.effective_user.id}")

async def reject_book(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """رفض كتاب"""
    if not is_admin(update.effective_user.id):
        await update.message.reply_text("⚠️ ليس لديك صلاحية.")
        return
    
    # الحصول علم الـ ID من الأمر
    try:
        book_id = int(context.args[0])
    except (IndexError, ValueError):
        await update.message.reply_text(
            "⚠️ استخدام خاطئ!\n\n"
            "الصيغة الصحيحة: `/reject 123`"
        )
        return
    
    # الحصول على معلومات الكتاب
    item = get_library_item(book_id)
    if not item:
        await update.message.reply_text("❌ لم يتم العثور على الكتاب.")
        return
    
    title = item[1]
    
    # حذف الكتاب
    delete_library_item(book_id)
    
    await update.message.reply_text(
        f"❌ **تم رفض الكتاب**\n\n"
        f"📚 العنوان: {title}\n\n"
        f"تم حذف الكتاب من قاعدة البيانات."
    )
    logger.info(f"رفض كتاب {book_id} بواسطة {update.effective_user.id}")

# معالج تسجيل دخول الأدمن
async def process_admin_login(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """معالجة تسجيل دخول الأدمن"""
    text = update.message.text.strip()
    
    # مرحلة 1: كلمة السر
    if context.user_data.get('awaiting_admin_password'):
        if text == "Admin_log":
            # حذف رسالة كلمة السر
            try:
                await update.message.delete()
            except:
                pass
            
            await update.message.reply_text("✅ تم التأكيد.\n\nالآن أرسل اسمك:")
            context.user_data['awaiting_admin_password'] = False
            context.user_data['awaiting_admin_name'] = True
        else:
            await update.message.reply_text("❌ كلمة السر خاطئة.")
        return
    
    # مرحلة 2: الاسم
    if context.user_data.get('awaiting_admin_name'):
        # حذف رسالة الاسم
        try:
            await update.message.delete()
        except:
            pass
        
        context.user_data['admin_name_input'] = text
        await update.message.reply_text("الآن أرسل إيميلك:")
        context.user_data['awaiting_admin_name'] = False
        context.user_data['awaiting_admin_email'] = True
        return
    
    # مرحلة 3: الإيميل
    if context.user_data.get('awaiting_admin_email'):
        # حذف رسالة الإيميل
        try:
            await update.message.delete()
        except:
            pass
        
        name = context.user_data.get('admin_name_input')
        email = text
        
        if name == Config.ADMIN_NAME and email == Config.ADMIN_EMAIL:
            add_admin(update.effective_user.id)
            await update.message.reply_text(
                "🎉 تم تسجيل دخولك كأدمن!\n\n"
                "استخدم /admin_panel لفتح لوحة التحكم"
            )
            logger.info(f"تسجيل دخول أدمن: {update.effective_user.id}")
        else:
            await update.message.reply_text("❌ البيانات غير متطابقة.")
        
        context.user_data.pop('awaiting_admin_email', None)
        context.user_data.pop('admin_name_input', None)
        return

# ============== Main ==============

def main():
    """تشغيل البوت"""
    init_db()
    
    if not Config.BOT_TOKEN or Config.BOT_TOKEN == "YOUR_BOT_TOKEN_HERE":
        logger.error("❌ خطأ: Token غير موجود")
        print("\n⚠️ يرجى إضافة Bot Token في ملف .env\n")
        return
    
    application = Application.builder().token(Config.BOT_TOKEN).build()
    
    # الأوامر
    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("admin_secret", admin_secret))
    application.add_handler(CommandHandler("admin_panel", admin_panel))
    application.add_handler(CommandHandler("approve", approve_book))
    application.add_handler(CommandHandler("reject", reject_book))
    
    # الأزرار
    application.add_handler(CallbackQueryHandler(button_handler))
    
    # الرسائل - أولوية للكيبورد ثم معالجات أخرى
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, 
        lambda u, c: (
            process_admin_login(u, c) if (
                c.user_data.get('awaiting_admin_password') or 
                c.user_data.get('awaiting_admin_name') or 
                c.user_data.get('awaiting_admin_email')
            ) else (
                keyboard_handler(u, c) if u.message.text in [
                    "📰 الأخبار", "📚 حالة الكتب", "📖 المكتبة", 
                    "📚 كتبي", "❓ مساعدة", "💬 استفسار"
                ] else message_handler(u, c)
            )
        )
    ))
    
    # الملفات
    application.add_handler(MessageHandler(filters.Document.ALL | filters.PHOTO, document_handler))
    
    logger.info("=" * 60)
    logger.info("🚀 البوت يعمل!")
    logger.info(f"👤 أدمن: {Config.ADMIN_NAME}")
    logger.info("=" * 60)
    
    print("\n✅ البوت يعمل الآن!")
    print("استخدم /start في تليجرام")
    print("للأدمن: /admin_secret\n")
    
    application.run_polling()

if __name__ == "__main__":
    main()
