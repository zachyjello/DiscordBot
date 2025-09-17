import discord
from discord.ext import commands
import os
from dotenv import load_dotenv
from ytmusicapi import YTMusic, OAuthCredentials
import yt_dlp
import asyncio

load_dotenv()
ffmpeg_path = r"C:\Users\Zach\AppData\Local\Microsoft\WinGet\Links\ffmpeg.exe"
TOKEN = os.getenv('DISCORD_TOKEN')
YT_MUSIC_CLIENT_ID = os.getenv('YT_MUSIC_CLIENT_ID')
YT_MUSIC_SECRET_ID = os.getenv('YT_MUSIC_SECRET_ID')

yt = YTMusic('oauth.json', oauth_credentials=OAuthCredentials(client_id=YT_MUSIC_CLIENT_ID, client_secret=YT_MUSIC_SECRET_ID))

intents = discord.Intents.default()
intents.message_content = True  # Enable message content intent

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.command()
async def hello(ctx):
    await ctx.send("Hello there!")

@bot.command()
async def echo(ctx, *, message):
    await ctx.send(message)
    
@bot.command()
async def add(ctx, a: int, b: int):
    result = a + b
    await ctx.send(f"The sum of {a} and {b} is {result}")
    
    # Play song
@bot.command()
async def play(ctx, *, query):
    await ctx.send(f"🔍 Searching: {query}")

    try:
        results = await asyncio.to_thread(ytmusic.search, query, filter="songs")
    catch: Exception as e: await ctx.send(f"❌ Error during search: {str(e)}"); return
    if not results:
        await ctx.send("❌ No results found.")
        return

    song = results[0]
    video_id = song["videoId"]
    title = song["title"]
    url = f"https://www.youtube.com/watch?v={video_id}"
    await ctx.send(f"Now playing: **{title}**\n🔗 {url}")

    ytdl_opts = {
        'format': 'bestaudio/best',
        'quiet': True,
        'no_warnings': True,
        'default_search': 'auto',
        'noplaylist': True,
        'extractaudio': True,
        'audioformat': 'opus',
        'outtmpl': '%(extractor)s-%(id)s-%(title)s.%(ext)s',
        'restrictfilenames': True,
        'logtostderr': False,
        'ignoreerrors': False,
        'age_limit': None,
        'skip_download': True,
        # These options help with stream stability
        'cachedir': False,
        'youtube_include_dash_manifest': False,
    }

    def get_audio_url():
        with yt_dlp.YoutubeDL(ytdl_opts) as ydl:
            info = ydl.extract_info(url, download=False)
            return info["url"]

    audio_url = await asyncio.to_thread(get_audio_url)
    await ctx.send(f"Now playing: {audio_url}")
    # ✅ Now connect to VC — no idle gap before playback
    vc = ctx.voice_client
    if not vc or not vc.is_connected():
        if ctx.author.voice:
            vc = await ctx.author.voice.channel.connect()
        else:
            await ctx.send("❌ Get in a voice channel first.")
            return

    ffmpeg_options = {
            'before_options': '-reconnect 1 -reconnect_streamed 1 -reconnect_delay_max 5',
            'options': '-vn -filter:a "volume=0.5"',
        }
    vc.play(discord.FFmpegPCMAudio(audio_url, executable=ffmpeg_path, **ffmpeg_options))


@bot.command()
async def stop(ctx):
    vc = ctx.voice_client
    if vc and vc.is_playing():
        vc.stop()
        await ctx.send("⏹ Stopped the music.")
    else:
        await ctx.send("❌ No music is currently playing.")
        
@bot.command()
async def leave(ctx):
    vc = ctx.voice_client
    if vc and vc.is_connected():
        await vc.disconnect()
    else:
        await ctx.send("Bruh, aint in a voice channel.")
        
@bot.command()
async def pause(ctx):
    """Pause the currently playing audio"""
    vc = ctx.voice_client
    if vc and vc.is_playing():
        vc.pause()
        await ctx.send("⏸️ Paused playback.")
    else:
        await ctx.send("❌ Nothing is currently playing.")

@bot.command()
async def resume(ctx):
    """Resume paused audio"""
    vc = ctx.voice_client
    if vc and vc.is_paused():
        vc.resume()
        await ctx.send("▶️ Resumed playback.")
    else:
        await ctx.send("❌ Nothing is currently paused.")
        
@bot.event
async def on_command_error(ctx, error):
    if isinstance(error, commands.CommandNotFound):
        await ctx.send("❌ Command not found. Use !help to see available commands.")
    elif isinstance(error, commands.MissingRequiredArgument):
        await ctx.send("❌ Missing required argument. Please check the command usage.")
    elif isinstance(error, commands.BadArgument):
        await ctx.send("❌ Bad argument provided. Please check the command usage.")
    else:
        await ctx.send(f"❌ An error occurred: {str(error)}")

bot.run(TOKEN)