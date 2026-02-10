import asyncio
import discord
from discord.ext import commands
from dotenv import load_dotenv
import os
from pathlib import Path

intents = discord.Intents.default()
intents.members = True
intents.message_content = True

bot = commands.Bot(
    command_prefix="!",
    intents=intents,
    partials=[
        discord.PartialMessage,
        discord.PartialEmoji
    ]
)

async def load_cogs():
    base_path = Path(__file__).parent
    cogs_path = base_path / 'cogs'

    if not cogs_path.exists():
        print(f'Warning: Cogs Directory not found at {cogs_path}')
        return
    
    await load_cogs_from_directory(cogs_path, 'strikerbot.cogs')
    

async def load_cogs_from_directory(directory: Path, module_prefix: str):
    for item in directory.iterdir():
        if item.is_file() and item.suffix == '.py' and item.name != '__init__.py':
            module_name = f'{module_prefix}.{item.stem}'
            try:
                await bot.load_extension(module_name)
                print(f'Loaded {module_name}')
            except Exception as e:
                print(f'Failed to load {module_name}: {e}')
        
        elif item.is_dir() and not item.name.startswith('_'):
            sub_module_prefix = f'{module_prefix}.{item.name}'
            await load_cogs_from_directory(item, sub_module_prefix)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected!')
    await bot.change_presence(activity=discord.Game(name="v0.1.6 Now with commands!"), status="dnd")


async def main():
    load_dotenv()
    TOKEN = os.getenv('DISCORD_BOT_TOKEN')
    
    async with bot:
        await load_cogs()
        await bot.start(TOKEN)

def bot_run():
    asyncio.run(main())