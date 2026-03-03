import discord
from discord.ext import commands

class Kick(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command(name="kick", help='Kicks a user from the discord')
    @commands.has_permissions(kick_members=True)
    @commands.bot_has_permissions(kick_members=True)
    async def kick(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided"): 
        await ctx.message.delete(delay=1)
        
        if member == ctx.author:
            await ctx.reply("You can't kick yourself.", delete_after=5)
            return
        
        if member.top_role >= ctx.author.top_role:
            await ctx.reply("You cannot kick someone with a higher or equal rank!", delete_after=5)
            return
        
        await member.kick(reason=reason)
        self.bot.dispatch("mod_kick", ctx.guild, member, ctx.author, reason)
        await ctx.reply(f"{member} has been kicked!", delete_after=5)

    @kick.error
    async def kick_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.message.delete(delay=1)
            await ctx.reply("You don't have permissions to use this command.", delete_after=5)
        elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
            await ctx.message.delete(delay=1)
            await ctx.reply("Please enter a valid member.", delete_after=5)
        else:
            raise error

async def setup(bot):
    await bot.add_cog(Kick(bot))