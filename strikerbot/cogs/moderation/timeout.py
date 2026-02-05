import discord
import datetime
from discord.ext import commands

class Timeout(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command(name="timeout", help='Mutes the specified user from chatting and joining channels')
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(moderate_members=True)
    async def timeout(self, ctx: commands.Context, member: discord.Member, seconds: int = 300, *, reason: str = "No reason provided"): 
        await ctx.message.delete(delay=1)

        if seconds >= 2419198:
            await ctx.reply("You can't time someone out for longer than 28 days.", delete_after=5)
            return
        
        if member == ctx.author:
            await ctx.reply("You can't timeout yourself.", delete_after=5)
            return
        
        if member.top_role >= ctx.author.top_role:
            await ctx.reply("You cannot timeout someone with a higher or equal rank!", delete_after=5)
            return

        await member.timeout(datetime.timedelta(seconds=seconds), reason=reason)

        embed = discord.Embed(
            title='Member Timed Out',
            description=f'{member.mention} has been timed out',
            color=discord.Color.orange()
        )

        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="Length", value=datetime.timedelta(seconds=seconds), inline=True)
        embed.add_field(name="ID", value=member.id)
        embed.add_field(name="Moderator", value=ctx.author.mention)

        if reason != 'No reason provided':
            embed.add_field(name="Reason", value=reason)

        await ctx.send(embed=embed)

    @commands.command(name="untimeout", help='Removes the timeout from the specified user')
    @commands.has_permissions(moderate_members=True)
    @commands.bot_has_permissions(moderate_members=True)
    async def untimeout(self, ctx: commands.Context, member: discord.Member, *, reason: str = "User has been untimed out"):
        await ctx.message.delete(delay=1)

        if member == ctx.author:
            await ctx.reply("You can't untimeout yourself.", delete_after=5)
            return
        
        await member.timeout(None, reason=reason)

        embed = discord.Embed(
            title='Member Untimed Out',
            description=f'{member.mention} has been untimed out',
            color=discord.Color.green()
        )

        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="ID", value=member.id)
        embed.add_field(name="Moderator", value=ctx.author.mention)

        await ctx.send(embed=embed)

    @timeout.error
    @untimeout.error
    async def timeout_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.message.delete(delay=1)
            await ctx.reply("You don't have permissions to use this command.", delete_after=5)
        elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
            await ctx.message.delete(delay=1)
            await ctx.reply("Please provide valid arguments. Usage `!timeout [@USER] [TIME IN SECONDS (DEFAULT: 300)] [REASON (DEFAULT: No Reason Provided)]", delete_after=5)
        else:
            raise error

async def setup(bot):
    await bot.add_cog(Timeout(bot))