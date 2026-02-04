import discord
from discord.ext import commands
import os
from dotenv import load_dotenv

intents = discord.Intents.default()
intents.message_content = True
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

@bot.event
async def on_ready():
    print(f'{bot.user} has connected!')
    print(f'Striker Bot is in {len(bot.guilds)} server(s)')

    await bot.change_presence(
        activity=discord.Game(name="v0.0.1")
    )

@bot.event
async def on_member_join(member):
    channel = member.guild.system_channel
    if channel:
        await channel.send(f'Welcome to the server, {member.mention}!')


@bot.event
async def on_message(message):
    if message.author == bot.user:
        return  
    
    if message.content.lower() == 'hello':
        await message.channel.send(f'Hello {message.author.mention}!')

    await bot.process_commands(message)

@bot.command(name='ping', help='Check bot latency')
async def ping(ctx):
    latency = round(bot.latency * 1000)
    await ctx.send(f'Latency {latency}ms')

@bot.command(name='userinfo', help='Get information about a user')
async def userinfo(ctx, member: discord.Member = None):
    member = member or ctx.author

    embed = discord.Embed(
        title=f"User Info - {member.display_name}",
        color=discord.Color.blue()
    )

    embed.set_thumbnail(url=member.display_avatar.url)
    embed.add_field(name="Username", value=str(member), inline=True)
    embed.add_field(name="ID", value=member.id, inline=True)
    embed.add_field(name="Joined Server", value=member.joined_at.strftime("%Y-%m-%d"), inline=True)
    embed.add_field(name="Account Created", value=member.created_at.strftime("%Y-%m-%d"), inline=True)

    await ctx.send(embed=embed)


def bot_run():
    load_dotenv()
    TOKEN = os.getenv('DISCORD_BOT_TOKEN')
    
    bot.run(TOKEN)