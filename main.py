import os
import asyncio
import subprocess
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
TOKEN = os.getenv("BOT_TOKEN")

bot = Bot(token=TOKEN)
dp = Dispatcher()

async def process_video_to_circle(input_path, output_path):
    """
    Uses ffmpeg to crop the video to a square and ensure it's compatible with Telegram video notes.
    """
    command = [
        'ffmpeg', '-y',
        '-i', input_path,
        '-vf', "crop='min(iw,ih):min(iw,ih)',scale=640:640",
        '-c:v', 'libx264',
        '-crf', '23',
        '-preset', 'fast',
        '-c:a', 'aac',
        '-b:a', '128k',
        output_path
    ]
    
    process = await asyncio.create_subprocess_exec(
        *command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    
    if process.returncode != 0:
        print(f"FFmpeg error: {stderr.decode()}")
        return False
    return True

async def process_photo_to_circle(input_path, output_path):
    """
    Uses ffmpeg to convert a photo into a 5-second square video.
    """
    command = [
        'ffmpeg', '-y',
        '-loop', '1',
        '-i', input_path,
        '-c:v', 'libx264',
        '-t', '5', # Duration: 5 seconds
        '-pix_fmt', 'yuv420p',
        '-vf', "crop='min(iw,ih):min(iw,ih)',scale=640:640",
        '-an', # No audio
        output_path
    ]
    
    process = await asyncio.create_subprocess_exec(
        *command,
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE
    )
    stdout, stderr = await process.communicate()
    
    if process.returncode != 0:
        print(f"FFmpeg error: {stderr.decode()}")
        return False
    return True

@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer("Привіт! Надішли мені відео або фото, і я перетворю його на 'кружечок' (відео-нотатку)!")

@dp.message(F.video)
async def handle_video(message: types.Message):
    await message.answer("Обробляю відео, зачекайте...")
    
    file_id = message.video.file_id
    input_path = f"input_{file_id}.mp4"
    output_path = f"output_{file_id}.mp4"
    
    try:
        file = await bot.get_file(file_id)
        await bot.download_file(file.file_path, input_path)
        
        success = await process_video_to_circle(input_path, output_path)
        
        if success:
            video_note = types.FSInputFile(output_path)
            await message.answer_video_note(video_note)
        else:
            await message.answer("Виникла помилка при обробці відео.")
            
    except Exception as e:
        print(f"Error: {e}")
        await message.answer(f"Сталася помилка: {e}")
    finally:
        if os.path.exists(input_path):
            os.remove(input_path)
        if os.path.exists(output_path):
            os.remove(output_path)

@dp.message(F.photo)
async def handle_photo(message: types.Message):
    await message.answer("Перетворюю фото на кружечок, зачекайте...")
    
    # Get the highest quality photo
    file_id = message.photo[-1].file_id
    input_path = f"input_{file_id}.jpg"
    output_path = f"output_{file_id}.mp4"
    
    try:
        file = await bot.get_file(file_id)
        await bot.download_file(file.file_path, input_path)
        
        success = await process_photo_to_circle(input_path, output_path)
        
        if success:
            video_note = types.FSInputFile(output_path)
            await message.answer_video_note(video_note)
        else:
            await message.answer("Виникла помилка при обробці фото.")
            
    except Exception as e:
        print(f"Error: {e}")
        await message.answer(f"Сталася помилка: {e}")
    finally:
        if os.path.exists(input_path):
            os.remove(input_path)
        if os.path.exists(output_path):
            os.remove(output_path)

async def main():
    print("Бот запущений...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("Бот зупинений")
