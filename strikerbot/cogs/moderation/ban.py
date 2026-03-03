import discord
from discord.ext import commands

class Ban(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command(name='ban', help='Bans a user from the discord')
    @commands.has_permissions(ban_members=True)
    @commands.bot_has_permissions(ban_members=True)
    async def ban(self, ctx: commands.Context, member: discord.Member, *, reason: str = "No reason provided"):
        await ctx.message.delete(delay=1)
        
        if member == ctx.author:
            await ctx.reply("You can't ban yourself.", delete_after=5)
            return
        
        if member.top_role >= ctx.author.top_role:
            await ctx.reply("You cannot ban someone with a higher or equal rank!", delete_after=5)
            return

        await member.ban(reason=reason)
        self.bot.dispatch("mod_ban", ctx.guild, member, ctx.author, reason)
        await ctx.reply(f"{member} has been banned!", delete_after=5)

    @commands.command(name='unban', help='Unban a user')
    @commands.has_permissions(ban_members=True)
    async def unban(self, ctx, *, member_id: int):
        user = await self.bot.fetch_user(member_id)
        await ctx.message.delete(delay=1)
        try:
            await ctx.guild.fetch_ban(user)
        except discord.NotFound:
            await ctx.reply(f"{user} is not banned.", delete_after=5)
            return

        await ctx.guild.unban(user)
        self.bot.dispatch("mod_unban", ctx.guild, user, ctx.author)
        await ctx.reply(f"{user} has been unbanned.", delete_after=5)
    
    @ban.error
    @unban.error
    async def ban_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.message.delete(delay=1)
            await ctx.reply("You don't have permissions to use this command.", delete_after=5)
        elif isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
            await ctx.message.delete(delay=1)
            await ctx.reply('Please enter a valid user.', delete_after=5)
        else:
            raise error

async def setup(bot):
    await bot.add_cog(Ban(bot))