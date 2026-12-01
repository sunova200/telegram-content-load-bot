import os
import shutil
import zipfile
import asyncio
import time
from pyrogram import Client, filters
from pyrogram.types import Message
from shared_client import app
from config import API_ID, API_HASH

TEMP_DIR = "extract_temp"
MAX_SPLIT_SIZE = 2 * 1024 * 1024 * 1024  # 2GB

ARCHIVE_EXTENSIONS = {'.zip', '.rar', '.7z', '.tar', '.tar.gz', '.tgz', '.tar.bz2', '.tbz2'}


def is_archive(filename):
    lower = filename.lower()
    for ext in ARCHIVE_EXTENSIONS:
        if lower.endswith(ext):
            return True
    return False


def get_archive_type(filename):
    lower = filename.lower()
    if lower.endswith('.zip'):
        return 'zip'
    elif lower.endswith('.rar'):
        return 'rar'
    elif lower.endswith('.7z'):
        return '7z'
    elif lower.endswith('.tar') or lower.endswith('.tar.gz') or lower.endswith('.tgz') or lower.endswith('.tar.bz2') or lower.endswith('.tbz2'):
        return 'tar'
    return None


def extract_archive(archive_path, extract_dir):
    filename = os.path.basename(archive_path)
    archive_type = get_archive_type(filename)
    os.makedirs(extract_dir, exist_ok=True)

    if archive_type == 'zip':
        with zipfile.ZipFile(archive_path, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
            return zip_ref.namelist()
    elif archive_type == 'rar':
        try:
            import rarfile
            with rarfile.RarFile(archive_path, 'r') as rf:
                rf.extractall(extract_dir)
                return rf.namelist()
        except Exception:
            return []
    elif archive_type == 'tar':
        import tarfile
        with tarfile.open(archive_path, 'r:*') as tf:
            tf.extractall(extract_dir)
            return tf.getnames()
    return []


def split_file(file_path, chunk_size=MAX_SPLIT_SIZE):
    file_size = os.path.getsize(file_path)
    if file_size <= chunk_size:
        return [file_path]

    parts = []
    base_name = os.path.basename(file_path)
    name, ext = os.path.splitext(base_name)
    part_num = 0

    with open(file_path, 'rb') as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            part_num += 1
            part_name = f"{name}.part{part_num:03d}{ext}"
            part_path = os.path.join(os.path.dirname(file_path) or '.', part_name)
            with open(part_path, 'wb') as part_f:
                part_f.write(chunk)
            parts.append(part_path)

    return parts


def get_file_size_str(size_bytes):
    if size_bytes < 1024:
        return f"{size_bytes} B"
    elif size_bytes < 1024 * 1024:
        return f"{size_bytes / 1024:.2f} KB"
    elif size_bytes < 1024 * 1024 * 1024:
        return f"{size_bytes / (1024 * 1024):.2f} MB"
    else:
        return f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"


async def progress_callback(current, total, message, start_time):
    now = time.time()
    diff = now - start_time
    if round(diff % 5) == 0 or current == total:
        percentage = (current * 100) / total
        speed = current / diff if diff else 0
        done_mb = current / (1024 * 1024)
        total_mb = total / (1024 * 1024)
        speed_mbps = (speed * 8) / (1024 * 1024)
        progress_bar = "♦" * int(percentage // 10) + "◇" * (10 - int(percentage // 10))
        text = (
            f"**Uploading...**\n\n{progress_bar}\n\n"
            f"**Progress:** {percentage:.1f}%\n"
            f"**Done:** {done_mb:.2f} MB / {total_mb:.2f} MB\n"
            f"**Speed:** {speed_mbps:.2f} Mbps"
        )
        try:
            await message.edit_text(text)
        except:
            pass


async def extract_and_upload(client, user_id, file_path, status_msg):
    """Extract archive and upload all files to user PM"""
    file_name = os.path.basename(file_path)
    file_size = os.path.getsize(file_path)

    os.makedirs(TEMP_DIR, exist_ok=True)
    extract_dir = os.path.join(TEMP_DIR, f"{user_id}_extracted")

    try:
        await status_msg.edit_text(
            f"**Extracting:** `{file_name}`\n**Size:** {get_file_size_str(file_size)}"
        )

        if os.path.exists(extract_dir):
            shutil.rmtree(extract_dir)

        file_list = extract_archive(file_path, extract_dir)

        if not file_list:
            await status_msg.edit_text("**Error:** Could not extract. File may be corrupted or password-protected.")
            return

        extracted_files = []
        for root, dirs, files in os.walk(extract_dir):
            for file in files:
                fp = os.path.join(root, file)
                extracted_files.append((fp, file, os.path.getsize(fp)))

        if not extracted_files:
            await status_msg.edit_text("**Error:** Archive is empty.")
            return

        total_files = len(extracted_files)
        total_size = sum(f[2] for f in extracted_files)

        await status_msg.edit_text(
            f"**Extracted!** {total_files} files ({get_file_size_str(total_size)})\nUploading..."
        )

        uploaded = 0
        for fp, fname, fsize in extracted_files:
            try:
                if fsize > MAX_SPLIT_SIZE:
                    parts = split_file(fp)
                    for i, part_path in enumerate(parts):
                        await client.send_document(
                            user_id, part_path,
                            caption=f"**{fname}** (Part {i+1}/{len(parts)})"
                        )
                        uploaded += 1
                        if os.path.exists(part_path):
                            os.remove(part_path)
                else:
                    await client.send_document(user_id, fp, caption=f"**{fname}**")
                    uploaded += 1
            except Exception as e:
                await client.send_message(user_id, f"**Error uploading {fname}:** {str(e)[:100]}")

        await status_msg.edit_text(
            f"**Done!** Uploaded {uploaded}/{total_files} files ({get_file_size_str(total_size)})"
        )

    except Exception as e:
        await status_msg.edit_text(f"**Error:** {str(e)[:200]}")
    finally:
        try:
            if os.path.exists(extract_dir):
                shutil.rmtree(extract_dir)
        except:
            pass
