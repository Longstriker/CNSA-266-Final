import discord
from discord import NotFound
from discord.ext import commands
from datetime import datetime
import json
import uuid
from pathlib import Path

class RaidScheduler(commands.Cog):
    ESO_ROLES = {
        'Tank': 1469123859293929555,
        'Healer': 1469123858551275682,
        'DPS': 1469123860208160961,
        'Flex': 1469123861189623901,
        'Cancel': 1469124791322808523,
    }

    # TRIAL_TYPES = [
    #    'vAA', 'vHRC', 'vSO', 'vMoL', 'vHoF','vAS','vCR','vSS','vKA','vRG','vDSR',
    #    'vSE','vLC','vOC'
    # ]

    # PVP_TYPES = [
    #    'Cyrodiil'
    # ]

    # DUNGEON_TYPES = [
    #    'nonDLC', 'vICP', 'vWGT', 'vCoS', 'vRoM', 'vBF', 'vFH', 'vFL', 'vSCP', 
    #    'vMoS', 'vMHK', 'vDoM', 'vFV', 'vLoM', 'vMF', 'vIR', 'vUG', 'vCT', 'vSG', 
    #    'vBDV', 'vTC', 'vDC', 'vRPB', 'vCA', 'vSR', 'vERE', 'vGD', 'vSH', 'vBS', 
    #    'vBV', 'vOP', 'vER', 'vLP', 'vBGF', 'vNC'
    # ]

    def __init__(self, bot):
        self.bot = bot
        self.data_dir = Path(__file__).parent.parent / 'data'
        self.data_dir.mkdir(exist_ok=True)
        self.raids_file = self.data_dir / 'raids.json'
        self.raids = self.load_raids()
        self._reactions_restored = False

    @commands.Cog.listener()
    async def on_ready(self):
        if self._reactions_restored:
            return

        self._reactions_restored = True
        
        print("Syncing existing raids and reactions...")
        restored_count = 0

        for raid_id, raid_data in self.raids.items():
            try:
                channel_id = raid_data.get('channel_id')
                message_id = raid_data.get('message_id')

                if not channel_id or not message_id:
                    continue

                channel = self.bot.get_channel(int(channel_id))
                if not channel:
                    continue

                message = await channel.fetch_message(int(message_id))

                synced_signups = {}
                canceled_users = set()
                
                emoji_to_role = {
                    self.ESO_ROLES['Tank']: 'Tank',
                    self.ESO_ROLES['Healer']: 'Healer',
                    self.ESO_ROLES['DPS']: 'DPS',
                    self.ESO_ROLES['Flex']: 'Flex',
                }


                for reaction in message.reactions:
                    emoji_id = reaction.emoji.id if hasattr(reaction.emoji, 'id') else None

                    if emoji_id == self.ESO_ROLES['Cancel']:
                        async for user in reaction.users():
                            if not user.bot:
                                canceled_users.add(str(user.id))
                    
                    elif emoji_id in emoji_to_role:
                        role = emoji_to_role[emoji_id]
                        async for user in reaction.users():
                            if not user.bot:
                                user_id = str(user.id)
                                if user_id not in canceled_users:
                                    if user_id in synced_signups:
                                        print(f"warning: User {user_id} has multiple roles in raid {raid_id}; overwrting with {role}")
                                    synced_signups[user_id] = role

                if synced_signups != raid_data.get('signups', {}):
                    raid_data['signups'] = synced_signups
                    self.save_raids()
                    await self.update_raid_message(raid_id, raid_data)
                    print(f"Synced {len(synced_signups)} signups(s) for raid {raid_id}")
                

                await message.clear_reactions()

                tank_emoji = self.bot.get_emoji(self.ESO_ROLES['Tank'])
                healer_emoji = self.bot.get_emoji(self.ESO_ROLES['Healer'])
                dps_emoji = self.bot.get_emoji(self.ESO_ROLES['DPS'])
                flex_emoji = self.bot.get_emoji(self.ESO_ROLES['Flex'])
                cancel_emoji = self.bot.get_emoji(self.ESO_ROLES['Cancel'])
                    
                if tank_emoji:
                    await message.add_reaction(tank_emoji)
                if healer_emoji:
                    await message.add_reaction(healer_emoji)
                if dps_emoji:
                    await message.add_reaction(dps_emoji)
                if flex_emoji:
                    await message.add_reaction(flex_emoji)
                if cancel_emoji:
                    await message.add_reaction(cancel_emoji)
                    
                restored_count += 1

            except Exception as e:
                print(f"Could not restore reactions for {raid_id}: {e}")
                continue
        
        if restored_count > 0:
            print(f"Restored reactions to {restored_count} raid(s)")
        else:
            print("No raids needed reaction restoration!")

        print("Raid sync complete!")
    
    def load_raids(self):
        if self.raids_file.exists():
            with open(self.raids_file, 'r') as f:
                return json.load(f)
        return {}

    def save_raids(self):
        with open(self.raids_file, 'w') as f:
            json.dump(self.raids, f, indent=2)
    
    def create_raid_embed(self, raid_id: str, raid_data: dict) -> discord.Embed:
        raid_type = raid_data['type']
        activity = raid_data['activity']
        date_time = datetime.fromisoformat(raid_data['datetime'])

        tank_emoji = self.bot.get_emoji(self.ESO_ROLES['Tank'])
        healer_emoji = self.bot.get_emoji(self.ESO_ROLES['Healer'])
        dps_emoji = self.bot.get_emoji(self.ESO_ROLES['DPS'])
        flex_emoji = self.bot.get_emoji(self.ESO_ROLES['Flex'])

        color = discord.Color.red() if raid_type == 'PvP' else discord.Color.blue()

        embed = discord.Embed(
            title=f"{raid_data['type']}: {activity}",
            color=color,
            timestamp=date_time
        )

        embed.add_field(
            name="Date & Time",
            value=f"<t:{int(date_time.timestamp())}:F> (<t:{int(date_time.timestamp())}:R>)",
            inline=False
        )

        embed.add_field(
            name="Raid Leader",
            value=f"<@{raid_data['leader_id']}>",
            inline=True
        )

        embed.add_field(
            name="Spots",
            value=f"{len(raid_data['signups'])}/{raid_data['max_players']}",
            inline=True
        )

        comp = raid_data['composition']
        embed.add_field(
            name="Group Composition",
            value=f"{tank_emoji} Tanks: {comp['tanks']}\n {healer_emoji} Healers: {comp['healers']}\n {dps_emoji} DPS: {comp['dps']}",
            inline=True
        )

        signups = raid_data['signups']
        if signups:
            tanks = [f"<@{uid}>" for uid, role in signups.items() if role == 'Tank']
            healers = [f"<@{uid}>" for uid, role in signups.items() if role == 'Healer']
            dps = [f"<@{uid}>" for uid, role in signups.items() if role == 'DPS']
            flex = [f"<@{uid}>" for uid, role in signups.items() if role == 'Flex']

            roster_text = ""
            if tanks:
                roster_text += f"{tank_emoji} **Tanks** ({len(tanks)}/{comp['tanks']})\n" + "\n".join(tanks) + "\n\n"
            if healers:
                roster_text += f"{healer_emoji} **Healers** ({len(healers)}/{comp['healers']})\n" + "\n".join(healers) + "\n\n"
            if dps:
                roster_text += f"{dps_emoji} **DPS** ({len(dps)}/{comp['dps']})\n" + "\n".join(dps) + "\n\n"
            if flex:
                roster_text += f"{flex_emoji} **Flex** ({len(flex)})\n" + "\n".join(flex) + "\n\n"
            
            if roster_text:
                embed.add_field(
                    name="Signed Up",
                    value=roster_text.strip(),
                    inline=False
                )
        
        else:
            embed.add_field(
                name="Signed Up",
                value="*No Signups yet*",
                inline=False
            )
        
        reserves = raid_data.get('reserves', [])
        if reserves:
            reserve_text = "\n".join(f"<@{uid}>" for uid in reserves)
            embed.add_field(
                name="Bench",
                value=reserve_text,
                inline=False
            )
        
        embed.set_footer(text=f"Raid ID: {raid_id} | React below to signup!")

        return embed

    @commands.command(name='createraid', help='Create a new raid event')
    async def create_raid(self, ctx, raid_type: str, activity: str, date: str, time: str,
                          tanks: int = 2, healers: int = 2, dps: int = 8):
        await ctx.message.delete(delay=1)
        
        raid_type_lower = raid_type.lower()
        if raid_type_lower not in ['trial', 'pvp', 'dungeon']:
            await ctx.reply('Raid type must be either trial, dungeon, or pvp (case-insensitive)', delete_after=5)
            return
        
        # if raid_type_lower == 'trial'
        #     raid_type = 'Trial'
        
        # if raid_type_lower == 'pvp'
        #     raid_type = 'PvP'

        # if raid_type_lower == 'dungeon'
        #     type_type = 'Dungeon'

        raid_type = 'Trial' if raid_type_lower == 'trial' else 'PvP'

        try:
            date_time = datetime.strptime(f'{date} {time}', "%m/%d/%Y %H:%M")

            if date_time < datetime.now():
                await ctx.reply("Cannot create a raid in the past!", delete_after=5)
                return
        
        except ValueError:
            await ctx.reply("Invalid date/time format. Use MM/DD/YYYY for date and HH:mm for time.", delete_after=5)
            return
        
        raid_id = str(uuid.uuid4())[:8]

        max_players = tanks + healers + dps

        raid_data = {
            'type': raid_type,
            'activity': activity,
            'datetime': date_time.isoformat(),
            'leader_id': str(ctx.author.id),
            'composition': {
                'tanks': tanks,
                'healers': healers,
                'dps': dps
            },
            'max_players': max_players,
            'signups': {},
            'reserves': [],
            'channel_id': str(ctx.channel.id),
            'message_id': None
        }
            
        embed = self.create_raid_embed(raid_id, raid_data)
        message = await ctx.send(embed=embed)

        await message.add_reaction(self.bot.get_emoji(self.ESO_ROLES['Tank']))
        await message.add_reaction(self.bot.get_emoji(self.ESO_ROLES['Healer']))
        await message.add_reaction(self.bot.get_emoji(self.ESO_ROLES['DPS']))
        await message.add_reaction(self.bot.get_emoji(self.ESO_ROLES['Flex']))
        await message.add_reaction(self.bot.get_emoji(self.ESO_ROLES['Cancel']))

        raid_data['message_id'] = str(message.id)

        self.raids[raid_id] = raid_data
        self.save_raids()
    
    @create_raid.error
    async def create_raid_error(self, ctx, error):
        if isinstance(error, commands.BadArgument) or isinstance(error, commands.MissingRequiredArgument):
            await ctx.message.delete(delay=1)
            await ctx.reply("Invalid arguments. Usage `!createraid [Trial | PvP] [cyrodiil | vTrial] [DATE (MM/DD/YYYY)] [TIME [HH:SS]] [# TANKS] [# HEALERS] [# DPS]`", delete_after=15) 
        else
            raise error

    async def update_raid_message(self, raid_id: str, raid_data: dict):
        try:
            channel = self.bot.get_channel(int(raid_data['channel_id']))
            if channel:
                message = await channel.fetch_message(int(raid_data['message_id']))
                embed = self.create_raid_embed(raid_id, raid_data)
                await message.edit(embed=embed)
        except:
            pass

    @commands.Cog.listener()
    async def on_raw_reaction_add(self, payload):
        if payload.user_id == self.bot.user.id:
            return
        
        raid_id = None
        for rid, data in self.raids.items():
            if data.get("message_id") == str(payload.message_id):
                raid_id = rid
                break
        
        if not raid_id:
            return
        
        raid_data = self.raids[raid_id]
        emoji_id = payload.emoji.id
        user_id = str(payload.user_id)

        emoji_to_role = {
            self.ESO_ROLES['Tank']: 'Tank',
            self.ESO_ROLES['Healer']: 'Healer',
            self.ESO_ROLES['DPS']: 'DPS',
            self.ESO_ROLES['Flex']: 'Flex',
            self.ESO_ROLES['Cancel']: None
        }

        role = emoji_to_role.get(emoji_id)
        channel = self.bot.get_channel(payload.channel_id)
        message = await channel.fetch_message(payload.message_id)
        guild = self.bot.get_guild(payload.guild_id)
        member = guild.get_member(payload.user_id) or await guild.fetch_member(payload.user_id)

        if role is None and emoji_id == self.ESO_ROLES['Cancel']:
            raid_data['signups'].pop(user_id, None)
            if user_id in raid_data.get('reserves', []):
                raid_data['reserves'].remove(user_id)
            
            for role_name in ['Tank', 'Healer', 'DPS', 'Flex']:
                emoji = self.bot.get_emoji(self.ESO_ROLES[role_name])
                if emoji:
                    try:
                        await message.remove_reaction(emoji, member)
                    except NotFound:
                        pass
        
        elif role:
            for other_role_nmae in ['Tank', 'Healer', 'DPS', 'Flex']:
                if other_role_nmae != role:
                    other_emoji = self.bot.get_emoji(self.ESO_ROLES[other_role_nmae])
                    if other_emoji:
                        try:
                            await message.remove_reaction(other_emoji, member)
                        except NotFound:
                            pass
            
            raid_data['signups'][user_id] = role
            if user_id in raid_data.get('reserves', []):
                raid_data['reserves'].remove(user_id)
        
        if emoji_id in self.ESO_ROLES.values():
            try:
                await message.remove_reaction(payload.emoji, member)
            except NotFound:
                pass

        self.save_raids()
        await self.update_raid_message(raid_id, raid_data)
    
    @commands.command(name='listraids', help='List all upcoming raids')
    async def list_raids(self, ctx):
        await ctx.message.delete(delay=1)

        if not self.raids:
            await ctx.reply("No raids scheduled", delete_after=5)
            return
        
        embed = discord.Embed(
            title="Upcoming Raids",
            color=discord.Color.gold()
        )

        sorted_raids = sorted(
            self.raids.items(),
            key=lambda x: datetime.fromisoformat(x[1]['datetime'])
        )

        for raid_id, data in sorted_raids:
            date_time = datetime.fromisoformat(data['datetime'])

            if date_time < datetime.now():
                continue

            value = (
                f"**Type:** {data['type']}\n"
                f"**When:** <t:{int(date_time.timestamp())}:F> (<t:{int(date_time.timestamp())}:R>)\n"
                f"**Signups:** {len(data['signups'])}/{data['max_players']}\n"
                f"**Leader:** <@{data['leader_id']}>"
            )
            
            embed.add_field(
                name=f"{raid_id}: {data['activity']}",
                value=value,
                inline=False
            )
        
        await ctx.reply(embed=embed, delete_after=10)
    
    @commands.command(name='deleteraid', help='Delete a raid (leader only)')
    async def delete_raid(self, ctx, raid_id: str):
        await ctx.message.delete(delay=1)
        
        if raid_id not in self.raids:
            await ctx.reply(f'Raid {raid_id} not found')
            return
        
        raid_data = self.raids[raid_id]
        
        if str(ctx.author.id) != raid_data['leader_id'] and not ctx.author.guild_permissions.administrator:
            await ctx.reply("Only the raid leader or administrators can delete this raid!", delete_after=5)
            return
        
        try:
            channel = self.bot.get_channel(int(raid_data['channel_id']))
            if channel:
                message = await channel.fetch_message(int(raid_data['message_id']))
                await message.delete()
        except:
            pass

        del self.raids[raid_id]
        self.save_raids()

        await ctx.reply(f"Raid `{raid_id}` has been deleted", delete_after=120)
    
    @commands.command(name='debugemoji')
    async def debug_emoji(self, ctx):
        for role_name, emoji_id in self.ESO_ROLES.items():
            emoji = self.bot.get_emoji(emoji_id)
            if emoji:
                await ctx.send(f"{role_name}: {emoji}")
            else:
                await ctx.send(f"{role_name}: NOT FOUND")

async def setup(bot):
    await bot.add_cog(RaidScheduler(bot))
