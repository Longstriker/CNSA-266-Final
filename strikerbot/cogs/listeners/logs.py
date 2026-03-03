import asyncio
import discord
from discord.ext import commands
from datetime import datetime, timezone

LOG_CHANNEL_ID = 1478503884455542985

class Logging(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self._pending_mod: set[int] = set()

    async def _send_log(self, embed: discord.Embed):
        channel = self.bot.get_channel(LOG_CHANNEL_ID)
        if channel is None:
            try:
                channel = await self.bot.fetch_channel(LOG_CHANNEL_ID)
            except discord.NotFound:
                return
        try:
            await channel.send(embed=embed)
        except discord.Forbidden:
            pass
    
    @staticmethod
    def _embed(title: str, color: discord.Color) -> discord.Embed:
        return discord.Embed(
            title=title,
            color=color,
            timestamp=datetime.now(timezone.utc),
        )

    @commands.Cog.listener()
    async def on_member_join(self, member: discord.Member):
        channel = member.guild.system_channel
        if channel:
            await channel.send(f'Welcome to the server, {member.mention}!')

        embed = self._embed("Member Joined", discord.Color.green())
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="User", value=f"{member.mention} (`{member}`)", inline=False)
        embed.add_field(
            name="Account Created",
            value=discord.utils.format_dt(member.created_at, style="R"),
            inline=True,
        )
        embed.add_field(name="Member Count", value=str(member.guild.member_count), inline=True)
        embed.set_footer(text=f"ID: {member.id}")
        await self._send_log(embed)
    
    @commands.Cog.listener()
    async def on_member_remove(self, member: discord.Member):
        channel = member.guild.system_channel
        if channel:
            await channel.send(f'**{member.name}** has left the server!')
        
        await asyncio.sleep(0.5)
        
        if member.id in self._pending_mod:
            self._pending_mod.discard(member.id)
            return

        embed = self._embed("Member left", discord.Color.orange())
        embed.set_thumbnail(url=member.display_avatar.url)
        embed.add_field(name="User", value=f"{member} (`{member.id}`)", inline=False)
        embed.add_field(
            name="Joined",
            value=discord.utils.format_dt(member.joined_at, style="R") if member.joined_at else "Unknown",
            inline=True,
        )
        roles = [r.mention for r in member.roles if r.name != "@everyone"]
        if roles:
            embed.add_field(name="Roles", value=" ".join(roles), inline=False)
        await self._send_log(embed)

    @commands.Cog.listener()
    async def on_message_delete(self, message: discord.Message):
        if message.author.bot or not message.guild:
            return
        if message.content.startswith(tuple(await self.bot.get_prefix(message))):
            return
        embed = self._embed("Message Deleted", discord.Color.red())
        embed.add_field(name="Author", value=f"{message.author.mention} (`{message.author}`)", inline=True)
        embed.add_field(name="Channel", value=message.channel.mention, inline=True)
        if message.content:
            embed.add_field(name="Content", value=message.content[:1024], inline=False)
        if message.attachments:
            embed.add_field(
                name="Attachments",
                value="\n".join(a.filename for a in message.attachments),
                inline=False,
            )
        embed.set_footer(text=f"Message ID: {message.id}")
        await self._send_log(embed)

    @commands.Cog.listener()
    async def on_message_edit(self, before: discord.Message, after: discord.Message):
        if before.author.bot or not before.guild:
            return
        if before.content == after.content:
            return
        
        embed = self._embed("Message Edited", discord.Color.blue())
        embed.add_field(name="Author", value=f"{before.author.mention} (`{before.author}`)", inline=True)
        embed.add_field(name="Channel", value=before.channel.mention, inline=True)
        embed.add_field(name="Before", value=before.content[:1024] or "*empty*", inline=False)
        embed.add_field(name="After", value=after.content[:1024] or "*empty*", inline=False)
        embed.add_field(name="Jump", value=f"[Go to message]({after.jump_url})", inline=False)
        embed.set_footer(text=f"Message ID: {before.id}")
        await self._send_log(embed)

    @commands.Cog.listener()
    async def on_member_update(self, before: discord.Member, after: discord.Member):
        added = [r for r in after.roles if r not in before.roles]
        removed = [r for r in before.roles if r not in after.roles]
        if not added and not removed:
            return
        embed = self._embed("Roles Updated", discord.Color.purple())
        embed.set_thumbnail(url=after.display_avatar.url)
        embed.add_field(name="Member", value=f"{after.mention} (`{after}`)", inline=False)
        if added:
            embed.add_field(name="Added", value=" ".join(r.mention for r in added), inline=True)
        if removed:
            embed.add_field(name="Removed", value=" ".join(r.mention for r in removed), inline=True)
        embed.set_footer(text=f"User ID: {after.id}")
        await self._send_log(embed)
    
    @commands.Cog.listener()
    async def on_mod_kick(self, guild: discord.Guild, user: discord.Member, moderator: discord.Member, reason: str):
        self._pending_mod.add(user.id)
        embed = self._embed("Member Kicked", discord.Color.dark_orange())
        embed.set_thumbnail(url=user.display_avatar.url)
        embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
        embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
        embed.add_field(name="Reason", value=reason or "No reason provided", inline=True)
        embed.set_footer(text=f"User ID: {user.id}")
        await self._send_log(embed)

    @commands.Cog.listener()
    async def on_mod_ban( self, guild: discord.Guild, user: discord.Member, moderator: discord.Member, reason: str):
        self._pending_mod.add(user.id)
        embed = self._embed("Member Banned", discord.Color.dark_red())
        embed.set_thumbnail(url=user.display_avatar.url)
        embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
        embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
        embed.add_field(name="Reason", value=reason or "No reason provided", inline=True)
        embed.set_footer(text=f"User ID: {user.id}")
        await self._send_log(embed)

    @commands.Cog.listener()
    async def on_mod_unban(self, guild: discord.Guild, user: discord.User, moderator: discord.Member):
        embed = self._embed("Member Unbanned", discord.Color.teal())
        embed.set_thumbnail(url=user.display_avatar.url)
        embed.add_field(name="User", value=f"{user} (`{user.id}`)", inline=False)
        embed.add_field(name="Moderator", value=f"{moderator.mention} (`{moderator}`)", inline=True)
        embed.set_footer(text=f"User ID: {user.id}")
        await self._send_log(embed)

async def setup(bot):
    await bot.add_cog(Logging(bot))
    