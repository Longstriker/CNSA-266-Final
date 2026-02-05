import discord
from discord.ext import commands

class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @commands.command(name="kick", help='Kicks a user from the discord')
    @commands.has_permissions(kick_members=True)
    @commands.bot_has_permissions(kick_members=True)
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided"): 
        if member == ctx.author:
            await ctx.message.delete(delay=1)
            msg = await ctx.reply("You can't kick yourself.")
            await msg.delete(delay=5)
            return
        
        embed = discord.Embed(
            title=f'Kicked - {member.name}',
            color=discord.Color.red()
        )

        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="ID", value=member.id, inline=True)
        embed.add_field(name="Reason", value=reason, inline=True)

        await member.kick(reason=reason)
        await ctx.send(embed=embed)

    @kick.error
    async def kick_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.message.delete(delay=1)
            msg = await ctx.reply("You don't have permissions to use this command.")
            await msg.delete(delay=5)
        elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
            await ctx.message.delete(delay=1)
            msg = await ctx.reply("Please enter a valid member.")
            await msg.delete(delay=5)
        else:
            raise error
    
    @commands.command(name="ban", help='Bans a user from the discord')
    @commands.has_permissions(ban_members=True)
    @commands.bot_has_permissions(ban_members=True)
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided"):
        if member == ctx.author:
            await ctx.message.delete(delay=1)
            msg = await ctx.reply("You can't ban yourself.")
            await msg.delete(delay=5)
            return

        embed = discord.Embed(
            title=f'Banned - {member.name}',
            color=discord.Color.dark_red()
        )

        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="ID", value=member.id, inline=True)
        embed.add_field(name="Reason", value=reason, inline=True)

        await member.ban(reason=reason)
        await ctx.send(embed=embed)
    
    @ban.error
    async def ban_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.message.delete(delay=1)
            msg = await ctx.reply("You don't have permissions to use this command.")
            await msg.delete(delay=5)
        elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
            await ctx.message.delete(delay=1)
            msg = await ctx.reply("Please enter a valid member.")
            await msg.delete(delay=5)
        else:
            raise error

async def setup(bot):
    await bot.add_cog(Moderation(bot))