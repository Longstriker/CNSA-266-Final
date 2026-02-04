import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
from pathlib import Path

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

async def load_cogs():
    base_path = Path(__file__).parent
    cogs_path = base_path / 'cogs'

    if not cogs_path.exists():
        print(f'Warning: Cogs Directory not found at {cogs_path}')
        return
    

    for filename in os.listdir(cogs_path):
        if filename.endswith('.py') and filename != '__init__.py':
            await bot.load_extension(f'strikerbot.cogs.{filename[:-3]}')
            print(f'Loaded {filename}')

@bot.event
async def on_ready():
    print(f'{bot.user} has connected!')
    print(f'Striker bot is current in {len(bot.guilds)} server')
    await bot.change_presence(activity=discord.Game(name="v0.0.1"), status="dnd")


async def main():
    load_dotenv()
    TOKEN = os.getenv('DISCORD_BOT_TOKEN')
    
    async with bot:
        await load_cogs()
        await bot.start(TOKEN)

def bot_run():
    asyncio.run(main())