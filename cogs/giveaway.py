"""
Moduł giveaway - system konkursów i giveaway.
"""

import discord
from discord.ext import commands, tasks
from discord import app_commands
from datetime import datetime, timedelta
import random
from bot_database import create_giveaway, add_giveaway_participant, get_logs, add_log, get_server_config


class Giveaway(commands.Cog):
    def __init__(self, bot):
        self.bot = bot
        self.active_giveaways = {}

    @app_commands.command(name="giveaway", description="Tworzy nowy giveaway")
    @app_commands.describe(
        prize="Nagroda",
        duration="Czas trwania w minutach",
        winners="Liczba zwycięzców",
        channel="Kanał do wysłania giveaway"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def create_giveaway(
        self,
        interaction: discord.Interaction,
        prize: str,
        duration: int = 60,
        winners: int = 1,
        channel: discord.TextChannel = None
    ):
        """Tworzy nowy giveaway."""
        try:
            if not channel:
                channel = interaction.channel

            # Obliczenie czasu końca
            end_time = datetime.utcnow() + timedelta(minutes=duration)

            # Tworzenie embeda
            embed = discord.Embed(
                title="🎁 GIVEAWAY",
                description=f"**Nagroda:** {prize}",
                color=discord.Color.gold(),
                timestamp=end_time
            )
            embed.add_field(name="Zwycięzców", value=str(winners), inline=True)
            embed.add_field(name="Czas trwania", value=f"{duration} minut", inline=True)
            embed.add_field(
                name="Jak wziąć udział?",
                value="Kliknij przycisk 🎉 poniżej",
                inline=False
            )
            embed.set_footer(
                text=interaction.guild.name,
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )

            # Wysłanie wiadomości
            try:
                message = await channel.send(embed=embed, view=GiveawayView())
            except discord.Forbidden:
                await interaction.response.send_message(
                    "❌ Brak uprawnień do wysłania wiadomości",
                    ephemeral=True
                )
                return

            # Zapisanie giveaway w bazie danych
            await create_giveaway(
                interaction.guild.id,
                message.id,
                channel.id,
                prize,
                winners,
                end_time
            )

            # Zapisanie w pamięci
            self.active_giveaways[message.id] = {
                "guild_id": interaction.guild.id,
                "channel_id": channel.id,
                "prize": prize,
                "winners": winners,
                "end_time": end_time,
                "participants": set()
            }

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "giveaway_created",
                user_id=interaction.user.id,
                action=f"Utworzony giveaway: {prize}"
            )

            # Odpowiedź do użytkownika
            embed_response = discord.Embed(
                title="✓ Giveaway Utworzony",
                description=f"Giveaway został pomyślnie utworzony na kanale {channel.mention}",
                color=discord.Color.green()
            )

            await interaction.response.send_message(embed=embed_response)

            # Uruchomienie timera
            await self.end_giveaway_timer(message.id, duration * 60)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    async def end_giveaway_timer(self, message_id: int, duration: int):
        """Czeka i kończy giveaway."""
        import asyncio
        await asyncio.sleep(duration)
        await self.end_giveaway(message_id)

    async def end_giveaway(self, message_id: int):
        """Kończy giveaway i wybiera zwycięzców."""
        try:
            if message_id not in self.active_giveaways:
                return

            giveaway = self.active_giveaways[message_id]
            guild_id = giveaway["guild_id"]
            channel_id = giveaway["channel_id"]
            prize = giveaway["prize"]
            winners_count = giveaway["winners"]
            participants = list(giveaway["participants"])

            # Pobieranie kanału
            channel = self.bot.get_channel(channel_id)
            if not channel:
                return

            # Pobieranie wiadomości
            try:
                message = await channel.fetch_message(message_id)
            except discord.NotFound:
                return

            # Wybieranie zwycięzców
            if len(participants) == 0:
                embed = discord.Embed(
                    title="🎁 GIVEAWAY SKOŃCZONY",
                    description=f"Nagroda: {prize}",
                    color=discord.Color.red()
                )
                embed.add_field(
                    name="Rezultat",
                    value="Brak uczestników! Giveaway nie ma zwycięzcy.",
                    inline=False
                )
                embed.set_footer(text="Giveaway skończony")

                try:
                    await message.edit(embed=embed)
                except discord.Forbidden:
                    pass
            else:
                # Wybieranie zwycięzców
                winners = random.sample(
                    participants,
                    min(winners_count, len(participants))
                )

                # Tworzenie embeda
                winners_text = ", ".join([f"<@{winner_id}>" for winner_id in winners])

                embed = discord.Embed(
                    title="🎁 GIVEAWAY SKOŃCZONY",
                    description=f"Nagroda: {prize}",
                    color=discord.Color.green()
                )
                embed.add_field(
                    name="Zwycięzcy",
                    value=winners_text,
                    inline=False
                )
                embed.set_footer(text="Gratulacje!")

                try:
                    await message.edit(embed=embed)
                except discord.Forbidden:
                    pass

                # Wysłanie wiadomości do zwycięzców
                for winner_id in winners:
                    try:
                        user = await self.bot.fetch_user(winner_id)
                        embed_dm = discord.Embed(
                            title="🎉 Wygrałeś Giveaway!",
                            description=f"Gratulacje! Wygrałeś: **{prize}**",
                            color=discord.Color.gold()
                        )
                        embed_dm.add_field(
                            name="Serwer",
                            value=f"Serwer ID: {guild_id}",
                            inline=False
                        )
                        await user.send(embed=embed_dm)
                    except discord.Forbidden:
                        pass

            # Usunięcie z pamięci
            del self.active_giveaways[message_id]

            # Dodanie logu
            await add_log(
                guild_id,
                "giveaway_ended",
                action=f"Zakończony giveaway: {prize}"
            )

        except Exception as e:
            print(f"✗ Błąd przy kończeniu giveaway: {e}")


class GiveawayView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Weź Udział", style=discord.ButtonStyle.success, emoji="🎉")
    async def join_giveaway(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Dołącza do giveaway."""
        try:
            from bot_database import add_giveaway_participant

            # Pobieranie giveaway z bazy danych
            # Tutaj powinniśmy znaleźć giveaway po message_id
            # Dla uproszczenia, będziemy używać view.message.id

            giveaway_cog = interaction.client.get_cog("Giveaway")
            if not giveaway_cog or interaction.message.id not in giveaway_cog.active_giveaways:
                await interaction.response.send_message(
                    "❌ Giveaway nie istnieje",
                    ephemeral=True
                )
                return

            giveaway = giveaway_cog.active_giveaways[interaction.message.id]

            # Sprawdzenie czy użytkownik już uczestniczy
            if interaction.user.id in giveaway["participants"]:
                await interaction.response.send_message(
                    "✓ Już uczestniczysz w tym giveaway!",
                    ephemeral=True
                )
                return

            # Dodanie uczestnika
            giveaway["participants"].add(interaction.user.id)

            await interaction.response.send_message(
                "✓ Dołączyłeś do giveaway! Powodzenia! 🍀",
                ephemeral=True
            )

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Giveaway(bot))
