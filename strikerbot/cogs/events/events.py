from discord.ext import commands

class Events(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    # @commands.Cog.listener()
    # async def on_member_join(self, member):
    #     channel = member.guild.system_channel
    #     if channel:
    #         await channel.send(f'Welcome to the server, {member.mention}!')

    # @commands.Cog.listener()
    # async def on_member_remove(self, member):
    #     channel = member.guild.system_channel
    #     if channel:
    #         await channel.send(f'**{member.name}** has left the server!')


    @commands.Cog.listener()
    async def on_message(self, message):
        if message.author == self.bot.user:
            return
        
        if message.content.lower() == 'hello':
            await message.channel.send(f'Hello {message.author.mention}!')
    

async def setup(bot):
    await bot.add_cog(Events(bot))