from telethon import events, Button
import re
import os
import asyncio
import string
import random
from shared_client import client as gf
from config import OWNER_ID
from utils.func import get_user_data_key, save_user_data, users_collection

VIDEO_EXTENSIONS = {
    'mp4', 'mkv', 'avi', 'mov', 'wmv', 'flv', 'webm',
    'mpeg', 'mpg', '3gp'
}
SET_PIC = 'settings.jpg'

active_conversations = {}

def get_user_status_text(user_id, user_data):
    upload_mode = "Telegram"
    public_channel = "Direct Copy"
    large_files = "Splitting"
    upload_format = "Default"
    send_to_pm = "On" if user_data and user_data.get('send_to_pm') else "Off"
    set_upload = "Set" if user_data and user_data.get('chat_id') else "Not Set"
    thumbnail = "Set" if user_data and user_data.get('thumbnail') else "Not Set"
    caption = "Set" if user_data and user_data.get('caption') else "Not Set"
    rename = "Set" if user_data and user_data.get('rename_tag') else "Not Set"

    def check(val):
        return "✅" if val in ("Set", "On", "Splitting", "Direct Copy", "Telegram", "Default") else "❌"

    text = (
        "**Settings**\n\n"
        f"Upload Mode: **{upload_mode}** {check(upload_mode)}\n"
        f"Public Channel: **{public_channel}** {check(public_channel)}\n"
        f"Large Files (>2GB): **{large_files}** {check(large_files)}\n"
        f"Upload Format: **{upload_format}** {check(upload_format)}\n"
        f"Send to PM: **{send_to_pm}** {check(send_to_pm)}\n"
        f"Set Upload: **{set_upload}** {check(set_upload)}\n"
        f"Thumbnail: **{thumbnail}** {check(thumbnail)}\n"
        f"Caption: **{caption}** {check(caption)}\n"
        f"Rename: **{rename}** {check(rename)}"
    )
    return text


async def send_settings_message(chat_id, user_id):
    user_data = await users_collection.find_one({"user_id": user_id})
    status_text = get_user_status_text(user_id, user_data)

    buttons = [
        [Button.inline(f"Upload Mode | {'Telegram'}", b'uploadmode')],
        [Button.inline("Public Channel Mode", b'publicchannel')],
        [Button.inline("Large Files (>2GB)", b'largefiles')],
        [
            Button.inline("Upload Format", b'uploadformat'),
            Button.inline("Send to PM", b'sendtopm')
        ],
        [
            Button.inline("Set Upload", b'setchat'),
            Button.inline("Set Thumbnail", b'setthumb')
        ],
        [
            Button.inline("Caption", b'setcaption'),
            Button.inline("Rename", b'setrename')
        ],
        [Button.inline("Commands", b'commands_list')],
        [
            Button.inline("Reset All", b'reset'),
            Button.inline("Close", b'close_settings')
        ]
    ]
    await gf.send_message(chat_id, status_text, buttons=buttons)


@gf.on(events.NewMessage(incoming=True, pattern='/settings'))
async def settings_command(event):
    user_id = event.sender_id
    await send_settings_message(event.chat_id, user_id)


@gf.on(events.CallbackQuery)
async def callback_query_handler(event):
    user_id = event.sender_id

    if event.data == b'close_settings':
        await event.delete()
        return

    if event.data == b'commands_list':
        from plugins.start import commands_handler
        await event.respond("**User Commands:**\n\n"
            "/start - Start the bot\n"
            "/help - How to use guide\n"
            "/commands - View all commands\n"
            "/id - View user ID, chat ID\n"
            "/login - Login account\n"
            "/logout - Logout account\n"
            "/cancel - Cancel ongoing process\n"
            "/settings - Bot settings\n"
            "/referral - Referral program\n"
            "/myplan - Check plan status\n"
            "/premium - Buy premium",
            buttons=[[Button.inline("Close", b'close_msg')]]
        )
        return

    if event.data == b'uploadmode':
        await event.respond("Upload Mode is currently set to **Telegram**.\n\n"
            "This mode determines how files are uploaded.\n"
            "Currently using Telegram's built-in upload system.")
        return

    if event.data == b'publicchannel':
        await event.respond("**Public Channel Mode:** Direct Copy\n\n"
            "For public channels, files are directly copied without re-uploading.")
        return

    if event.data == b'largefiles':
        await event.respond("**Large Files (>2GB):** Splitting\n\n"
            "Files larger than 2GB will be automatically split and uploaded.")
        return

    if event.data == b'uploadformat':
        await event.respond("**Upload Format:** Default\n\n"
            "Files are uploaded in their original format.")
        return

    if event.data == b'sendtopm':
        user_data = await users_collection.find_one({"user_id": user_id})
        current = user_data.get('send_to_pm', False) if user_data else False
        new_val = not current
        await save_user_data(user_id, 'send_to_pm', new_val)
        status = "On" if new_val else "Off"
        await event.respond(f"Send to PM set to: **{status}**")
        await send_settings_message(event.chat_id, user_id)
        return

    callback_actions = {
        b'setchat': {
            'type': 'setchat',
            'message': """Send me the ID of that chat (with -100 prefix): 
__Note: if you are using custom bot then your bot should be admin in that chat.__
__If you want to upload in topic group and in specific topic then pass chat id as **-100CHANNELID/TOPIC_ID** for example: **-1004783898/12**__"""
        },
        b'setrename': {
            'type': 'setrename',
            'message': 'Send me the rename tag:'
        },
        b'setcaption': {
            'type': 'setcaption',
            'message': 'Send me the caption:'
        },
        b'setreplacement': {
            'type': 'setreplacement',
            'message': "Send me the replacement words in the format: 'WORD(s)' 'REPLACEWORD'"
        },
        b'addsession': {
            'type': 'addsession',
            'message': 'Send Pyrogram V2 session string:'
        },
        b'delete': {
            'type': 'deleteword',
            'message': 'Send words separated by space to delete them from caption/filename...'
        },
        b'setthumb': {
            'type': 'setthumb',
            'message': 'Please send the photo you want to set as the thumbnail.'
        }
    }

    if event.data in callback_actions:
        action = callback_actions[event.data]
        await start_conversation(event, user_id, action['type'], action['message'])
    elif event.data == b'logout':
        result = await users_collection.update_one(
            {'user_id': user_id},
            {'$unset': {'session_string': ''}}
        )
        if result.modified_count > 0:
            await event.respond('Logged out and deleted session successfully.')
        else:
            await event.respond('You are not logged in.')
    elif event.data == b'reset':
        try:
            await users_collection.update_one(
                {'user_id': user_id},
                {'$unset': {
                    'delete_words': '',
                    'replacement_words': '',
                    'rename_tag': '',
                    'caption': '',
                    'chat_id': '',
                    'send_to_pm': ''
                }}
            )
            thumbnail_path = f'{user_id}.jpg'
            if os.path.exists(thumbnail_path):
                os.remove(thumbnail_path)
            await event.respond('All settings reset successfully.')
            await send_settings_message(event.chat_id, user_id)
        except Exception as e:
            await event.respond(f'Error resetting settings: {e}')
    elif event.data == b'remthumb':
        try:
            os.remove(f'{user_id}.jpg')
            await event.respond('Thumbnail removed successfully!')
        except FileNotFoundError:
            await event.respond('No thumbnail found to remove.')

async def start_conversation(event, user_id, conv_type, prompt_message):
    if user_id in active_conversations:
        await event.respond('Previous conversation cancelled. Starting new one.')
    
    msg = await event.respond(f'{prompt_message}\n\n(Send /cancel to cancel this operation)')
    active_conversations[user_id] = {'type': conv_type, 'message_id': msg.id}

@gf.on(events.NewMessage(pattern='/cancel'))
async def cancel_conversation(event):
    user_id = event.sender_id
    if user_id in active_conversations:
        await event.respond('Cancelled.')
        del active_conversations[user_id]

@gf.on(events.NewMessage())
async def handle_conversation_input(event):
    user_id = event.sender_id
    if user_id not in active_conversations or event.message.text.startswith('/'):
        return
        
    conv_type = active_conversations[user_id]['type']
    
    handlers = {
        'setchat': handle_setchat,
        'setrename': handle_setrename,
        'setcaption': handle_setcaption,
        'setreplacement': handle_setreplacement,
        'addsession': handle_addsession,
        'deleteword': handle_deleteword,
        'setthumb': handle_setthumb
    }
    
    if conv_type in handlers:
        await handlers[conv_type](event, user_id)
    
    if user_id in active_conversations:
        del active_conversations[user_id]

async def handle_setchat(event, user_id):
    try:
        chat_id = event.text.strip()
        await save_user_data(user_id, 'chat_id', chat_id)
        await event.respond('Chat ID set successfully!')
    except Exception as e:
        await event.respond(f'Error setting chat ID: {e}')

async def handle_setrename(event, user_id):
    rename_tag = event.text.strip()
    await save_user_data(user_id, 'rename_tag', rename_tag)
    await event.respond(f'Rename tag set to: {rename_tag}')

async def handle_setcaption(event, user_id):
    caption = event.text
    await save_user_data(user_id, 'caption', caption)
    await event.respond('Caption set successfully!')

async def handle_setreplacement(event, user_id):
    match = re.match("'(.+)' '(.+)'", event.text)
    if not match:
        await event.respond("Invalid format. Usage: 'WORD(s)' 'REPLACEWORD'")
    else:
        word, replace_word = match.groups()
        delete_words = await get_user_data_key(user_id, 'delete_words', [])
        if word in delete_words:
            await event.respond(f"The word '{word}' is in the delete list and cannot be replaced.")
        else:
            replacements = await get_user_data_key(user_id, 'replacement_words', {})
            replacements[word] = replace_word
            await save_user_data(user_id, 'replacement_words', replacements)
            await event.respond(f"Replacement saved: '{word}' will be replaced with '{replace_word}'")

async def handle_addsession(event, user_id):
    session_string = event.text.strip()
    await save_user_data(user_id, 'session_string', session_string)
    await event.respond('Session string added successfully!')

async def handle_deleteword(event, user_id):
    words_to_delete = event.message.text.split()
    delete_words = await get_user_data_key(user_id, 'delete_words', [])
    delete_words = list(set(delete_words + words_to_delete))
    await save_user_data(user_id, 'delete_words', delete_words)
    await event.respond(f"Words added to delete list: {', '.join(words_to_delete)}")

async def handle_setthumb(event, user_id):
    if event.photo:
        temp_path = await event.download_media()
        try:
            thumb_path = f'{user_id}.jpg'
            if os.path.exists(thumb_path):
                os.remove(thumb_path)
            os.rename(temp_path, thumb_path)
            await event.respond('Thumbnail saved successfully!')
        except Exception as e:
            await event.respond(f'Error saving thumbnail: {e}')
    else:
        await event.respond('Please send a photo. Operation cancelled.')

def generate_random_name(length=7):
    characters = string.ascii_letters + string.digits
    return ''.join(random.choice(characters) for _ in range(length))


async def rename_file(file, sender, edit):
    try:
        delete_words = await get_user_data_key(sender, 'delete_words', [])
        custom_rename_tag = await get_user_data_key(sender, 'rename_tag', '')
        replacements = await get_user_data_key(sender, 'replacement_words', {})
        
        last_dot_index = str(file).rfind('.')
        if last_dot_index != -1 and last_dot_index != 0:
            ggn_ext = str(file)[last_dot_index + 1:]
            if ggn_ext.isalpha() and len(ggn_ext) <= 9:
                if ggn_ext.lower() in VIDEO_EXTENSIONS:
                    original_file_name = str(file)[:last_dot_index]
                    file_extension = 'mp4'
                else:
                    original_file_name = str(file)[:last_dot_index]
                    file_extension = ggn_ext
            else:
                original_file_name = str(file)[:last_dot_index]
                file_extension = 'mp4'
        else:
            original_file_name = str(file)
            file_extension = 'mp4'
        
        for word in delete_words:
            original_file_name = original_file_name.replace(word, '')
        
        for word, replace_word in replacements.items():
            original_file_name = original_file_name.replace(word, replace_word)
        
        new_file_name = f'{original_file_name} {custom_rename_tag}.{file_extension}'
        
        os.rename(file, new_file_name)
        return new_file_name
    except Exception as e:
        print(f"Rename error: {e}")
        return file
