from discord.ext import commands

class Purge(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
    
    @commands.command(name='purge', help='Deletes varying number of messages')
    @commands.has_permissions(manage_messages=True)
    async def purge(self, ctx, amount: int = 5):
        await ctx.message.delete(delay=1)
        
        if amount <= 0:
            reply = await ctx.reply("Please specify a number greater than 0.", delete_after=5)
            return

        if amount > 100:
            reply = await ctx.reply("You can only delete up to 100 messages at once!")
            await reply.delete(delay=5)
            return
        

        deleted = await ctx.channel.purge(limit=amount + 1)
        await ctx.send(f'Successfully deleted {len(deleted) - 1} messages.', delete_after=5)
    
    @purge.error
    async def purge_error(self, ctx, error):
        if isinstance(error, commands.MissingPermissions):
            await ctx.message.delete(delay=1)
            await ctx.reply("You don't have permissions to use this command!", delete_after=5)
        if isinstance(error, commands.BadArgument):
            await ctx.message.delete(delay=1)
            await ctx.reply("Please provide a valid number. Usage: `!purge [amount]`", delete_after=5)

async def setup(bot):
    await bot.add_cog(Purge(bot))