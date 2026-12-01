from shared_client import app
from pyrogram import filters
from pyrogram.errors import UserNotParticipant
from pyrogram.types import BotCommand, InlineKeyboardButton, InlineKeyboardMarkup, CallbackQuery
from config import LOG_GROUP, OWNER_ID, FORCE_SUB, JOIN_LINK, ADMIN_CONTACT, FREEMIUM_LIMIT, PREMIUM_LIMIT

async def subscribe(app, message):
    if FORCE_SUB:
        try:
          user = await app.get_chat_member(FORCE_SUB, message.from_user.id)
          if str(user.status) == "ChatMemberStatus.BANNED":
              await message.reply_text("You are Banned. Contact admin.")
              return 1
        except UserNotParticipant:
            link = await app.export_chat_invite_link(FORCE_SUB)
            caption = f"Join our channel to use the bot"
            await message.reply_photo(photo="https://graph.org/file/d44f024a08ded19452152.jpg",caption=caption, reply_markup=InlineKeyboardMarkup([[InlineKeyboardButton("Join Now...", url=f"{link}")]]))
            return 1
        except Exception as ggn:
            await message.reply_text(f"Something Went Wrong. Contact admins... with following message {ggn}")
            return 1 


@app.on_message(filters.command("set"))
async def set(_, message):
    if message.from_user.id not in OWNER_ID:
        await message.reply("You are not authorized to use this command.")
        return
     
    await app.set_bot_commands([
        BotCommand("start", "Start the bot"),
        BotCommand("help", "How to use guide"),
        BotCommand("commands", "View all commands"),
        BotCommand("id", "View user ID, chat ID"),
        BotCommand("batch", "Extract in bulk"),
        BotCommand("single", "Process single link"),
        BotCommand("login", "Login your account"),
        BotCommand("logout", "Logout your account"),
        BotCommand("setbot", "Add your custom bot"),
        BotCommand("rembot", "Remove your custom bot"),
        BotCommand("adl", "Download audio from 30+ sites"),
        BotCommand("dl", "Download videos from 30+ sites"),
        BotCommand("extract", "Extract zip/rar files"),
        BotCommand("settings", "Bot settings"),
        BotCommand("plan", "Check premium plans"),
        BotCommand("myplan", "Check your plan status"),
        BotCommand("premium", "Buy premium"),
        BotCommand("referral", "Referral program"),
        BotCommand("transfer", "Gift premium to others"),
        BotCommand("status", "Check payment status"),
        BotCommand("add", "Add user to premium"),
        BotCommand("rem", "Remove from premium"),
        BotCommand("cancel", "Cancel ongoing process"),
        BotCommand("stop", "Cancel batch process")
    ])
 
    await message.reply("Commands configured successfully!")


@app.on_message(filters.command("start"))
async def start_handler(client, message):
    join = await subscribe(client, message)
    if join == 1:
        return

    user_name = message.from_user.first_name
    welcome_text = (
        f"Welcome {user_name}! \n\n"
        "I am the Advanced Save Restricted Content Bot.\n\n"
        "What I Can Do:\n"
        "> Save Restricted Post (Text, Media, Files)\n"
        "> Support Private & Public Channels\n"
        "> Batch/Bulk Mode Supported\n\n"
        "Note: You must /login to your account to use the downloading features."
    )

    buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("How To Use", callback_data="how_to_use"),
            InlineKeyboardButton("About Bot", callback_data="about_bot")
        ],
        [
            InlineKeyboardButton("Settings", callback_data="settings_main")
        ],
        [
            InlineKeyboardButton("Official Channel", url=JOIN_LINK),
            InlineKeyboardButton("Developer", url=ADMIN_CONTACT)
        ]
    ])

    await message.reply_text(welcome_text, reply_markup=buttons)


@app.on_callback_query(filters.regex("^how_to_use$"))
async def how_to_use_callback(client, callback_query: CallbackQuery):
    help_text = (
        "**How To Use Me**\n\n"
        "**User Commands**\n\n"
        "/start - Start the bot\n"
        "/help - How to use guide\n"
        "/id - View user ID, chat ID\n"
        "/commands - View all commands\n"
        "/login - Login your Telegram account\n"
        "/logout - Logout current session\n"
        "/cancel - Cancel ongoing process\n"
        "/settings - Bot settings (Caption, Rename, Upload, Thumbnail)\n"
        "/plan - Check premium plans\n"
        "/status - Check your plan\n\n"
        "**How To Save Content**\n\n"
        "Single Post: Send any Telegram post link\n"
        "Batch/Bulk: Send link with range like\n"
        "https://t.me/channel/1-100\n"
        "Upload Chat: Set via /settings -> Set Upload\n"
        "Custom Caption: /settings -> Set Caption\n"
        "Rename Rules: /settings -> Set Rename (delete/replace words)\n\n"
        "**Bot Content Extraction (Premium)**\n\n"
        "Extract restricted content from other bots!\n"
        "Just send the bot's deep link like:\n"
        "https://t.me/SomeBot?start=PARAM\n\n"
        "Bot will extract all messages & media the target bot sends.\n"
        f"Limit: {PREMIUM_LIMIT} msgs/link | 2 min cooldown"
    )

    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("Back", callback_data="back_to_start")]
    ])

    await callback_query.message.edit_text(help_text, reply_markup=buttons)
    await callback_query.answer()


@app.on_callback_query(filters.regex("^about_bot$"))
async def about_bot_callback(client, callback_query: CallbackQuery):
    about_text = (
        "**About This Bot**\n\n"
        "This is an advanced Telegram bot designed to save restricted content "
        "from channels and groups.\n\n"
        "**Features:**\n"
        "> Save restricted posts (Text, Media, Files)\n"
        "> Support for Private & Public Channels\n"
        "> Batch/Bulk extraction mode\n"
        "> Custom captions and rename rules\n"
        "> Custom thumbnails\n"
        "> YouTube/Instagram video downloads\n"
        "> Support for files up to 4GB\n\n"
        "**Commands:**\n"
        "/start - Start the bot\n"
        "/help - How to use guide\n"
        "/batch - Bulk extraction\n"
        "/login - Login your account\n"
        "/settings - Bot settings\n"
        "/plan - Check premium plans"
    )

    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("Back", callback_data="back_to_start")]
    ])

    await callback_query.message.edit_text(about_text, reply_markup=buttons)
    await callback_query.answer()


@app.on_callback_query(filters.regex("^settings_main$"))
async def settings_callback(client, callback_query: CallbackQuery):
    from plugins.settings import send_settings_message
    await send_settings_message(callback_query.message.chat.id, callback_query.from_user.id)
    await callback_query.answer()


@app.on_callback_query(filters.regex("^back_to_start$"))
async def back_to_start_callback(client, callback_query: CallbackQuery):
    user_name = callback_query.from_user.first_name
    welcome_text = (
        f"Welcome {user_name}! \n\n"
        "I am the Advanced Save Restricted Content Bot.\n\n"
        "What I Can Do:\n"
        "> Save Restricted Post (Text, Media, Files)\n"
        "> Support Private & Public Channels\n"
        "> Batch/Bulk Mode Supported\n\n"
        "Note: You must /login to your account to use the downloading features."
    )

    buttons = InlineKeyboardMarkup([
        [
            InlineKeyboardButton("How To Use", callback_data="how_to_use"),
            InlineKeyboardButton("About Bot", callback_data="about_bot")
        ],
        [
            InlineKeyboardButton("Settings", callback_data="settings_main")
        ],
        [
            InlineKeyboardButton("Official Channel", url=JOIN_LINK),
            InlineKeyboardButton("Developer", url=ADMIN_CONTACT)
        ]
    ])

    await callback_query.message.edit_text(welcome_text, reply_markup=buttons)
    await callback_query.answer()


@app.on_message(filters.command("help"))
async def help_handler(client, message):
    join = await subscribe(client, message)
    if join == 1:
        return

    help_text = (
        "**How To Use Me**\n\n"
        "**User Commands**\n\n"
        "/start - Start the bot\n"
        "/help - How to use guide\n"
        "/id - View user ID, chat ID\n"
        "/commands - View all commands\n"
        "/login - Login your Telegram account\n"
        "/logout - Logout current session\n"
        "/cancel - Cancel ongoing process\n"
        "/settings - Bot settings (Caption, Rename, Upload, Thumbnail)\n"
        "/plan - Check premium plans\n"
        "/status - Check your plan\n\n"
        "**How To Save Content**\n\n"
        "Single Post: Send any Telegram post link\n"
        "Batch/Bulk: Send link with range like\n"
        "https://t.me/channel/1-100\n"
        "Upload Chat: Set via /settings -> Set Upload\n"
        "Custom Caption: /settings -> Set Caption\n"
        "Rename Rules: /settings -> Set Rename (delete/replace words)\n\n"
        "**Bot Content Extraction (Premium)**\n\n"
        "Extract restricted content from other bots!\n"
        "Just send the bot's deep link like:\n"
        "https://t.me/SomeBot?start=PARAM\n\n"
        "Bot will extract all messages & media the target bot sends.\n"
        f"Limit: {PREMIUM_LIMIT} msgs/link | 2 min cooldown"
    )

    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("Back", callback_data="back_to_start")]
    ])

    await message.reply_text(help_text, reply_markup=buttons)


@app.on_message(filters.command("commands"))
async def commands_handler(client, message):
    join = await subscribe(client, message)
    if join == 1:
        return

    commands_text = (
        "**User Commands:**\n\n"
        "/start - Start the bot\n"
        "/help - How to use guide\n"
        "/commands - View all commands\n"
        "/id - View user ID, chat ID\n"
        "/login - Login account\n"
        "/logout - Logout account\n"
        "/cancel - Cancel ongoing process\n"
        "/settings - Bot settings (Caption, Rename, Upload, Thumbnail)\n"
        "/extract - Extract zip/rar files\n"
        "/referral - Referral program\n"
        "/myplan - Check plan status\n"
        "/premium - Buy premium"
    )

    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("Close", callback_data="close_msg")]
    ])

    await message.reply_text(commands_text, reply_markup=buttons)


@app.on_callback_query(filters.regex("^close_msg$"))
async def close_msg_callback(client, callback_query: CallbackQuery):
    await callback_query.message.delete()
    await callback_query.answer()


@app.on_message(filters.command("id"))
async def id_handler(client, message):
    user_id = message.from_user.id
    chat_id = message.chat.id
    text = f"**Your User ID:** `{user_id}`\n**Chat ID:** `{chat_id}`"
    await message.reply_text(text)


@app.on_message(filters.command("plan") & filters.private)
async def plan_handler(client, message):
    plan_text = (
        "**Premium Plans**\n\n"
        f"**Free Tier:** {FREEMIUM_LIMIT} messages per batch\n"
        f"**Premium Tier:** {PREMIUM_LIMIT} messages per batch\n\n"
        "**Premium Benefits:**\n"
        "> Higher batch limits\n"
        "> Faster processing\n"
        "> Priority queue\n"
        "> 4GB file upload support\n\n"
        "Contact admin to get premium access."
    )

    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("Contact Admin", url=ADMIN_CONTACT)]
    ])

    await message.reply_text(plan_text, reply_markup=buttons)


@app.on_message(filters.command("myplan"))
async def myplan_handler(client, message):
    from utils.func import is_premium_user, get_premium_details
    user_id = message.from_user.id
    is_premium = await is_premium_user(user_id)

    if is_premium:
        details = await get_premium_details(user_id)
        from datetime import timedelta
        expiry_utc = details["subscription_end"]
        expiry_ist = expiry_utc + timedelta(hours=5, minutes=30)
        formatted_expiry = expiry_ist.strftime('%d-%b-%Y %I:%M:%S %p')
        text = (
            "**Your Plan: Premium**\n\n"
            f"**Valid Until:** {formatted_expiry} (IST)\n"
            f"**Batch Limit:** {PREMIUM_LIMIT} messages\n"
            "**Status:** Active"
        )
    else:
        text = (
            "**Your Plan: Free**\n\n"
            f"**Batch Limit:** {FREEMIUM_LIMIT} messages\n"
            "**Status:** Free Tier\n\n"
            "Contact admin to upgrade to premium."
        )

    buttons = InlineKeyboardMarkup([
        [InlineKeyboardButton("Upgrade Premium", url=ADMIN_CONTACT)]
    ])

    await message.reply_text(text, reply_markup=buttons)


@app.on_message(filters.command("terms") & filters.private)
async def terms(client, message):
    terms_text = (
        "**Terms and Conditions**\n\n"
        "We are not responsible for user deeds, and we do not promote copyrighted content. If any user engages in such activities, it is solely their responsibility.\n"
        "Upon purchase, we do not guarantee the uptime, downtime, or the validity of the plan. Authorization and banning of users are at our discretion.\n"
        "Payment **does not guarantee** authorization for the /batch command. All decisions are made at our discretion."
    )
     
    buttons = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("See Plans", callback_data="see_plan")],
        ]
    )
    await message.reply_text(terms_text, reply_markup=buttons)
 

@app.on_callback_query(filters.regex("see_plan"))
async def see_plan(client, callback_query):
    plan_text = (
        "**Premium Plans**\n\n"
        f"**Free Tier:** {FREEMIUM_LIMIT} messages per batch\n"
        f"**Premium Tier:** {PREMIUM_LIMIT} messages per batch\n\n"
        "**Premium Benefits:**\n"
        "> Higher batch limits\n"
        "> Faster processing\n"
        "> Priority queue\n"
        "> 4GB file upload support\n\n"
        "Contact admin to get premium access."
    )
     
    buttons = InlineKeyboardMarkup(
        [
            [InlineKeyboardButton("Contact Admin", url=ADMIN_CONTACT)],
        ]
    )
    await callback_query.message.edit_text(plan_text, reply_markup=buttons)
