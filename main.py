import discord
from discord.ext import commands

intents = discord.Intents.default()
intents.message_content = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}')
    
@bot.event    
async def on_message(message):
    print(f'message from {message.author}: {message.content}')
    
@bot.command
async def test(ctx):
    await ctx.send('Hello!')
    
bot.run('MTM3ODEyMjg3MDk2OTk5NTI3NQ.GovhzB.e7RBBhmSsxZodxDTlb95MwlpKA1dGF2hGT8PAA')