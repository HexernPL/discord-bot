"""
Moduł komunikacji - komenda /bot do wysyłania wiadomości, logi itp.
"""

import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime
from bot_database import add_log, get_server_config, save_server_config


class Communication(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="bot", description="Wysyła wiadomość bota na kanał")
    @app_commands.describe(
        channel="Kanał do wysłania wiadomości",
        title="Tytuł wiadomości",
        description="Opis wiadomości",
        color="Kolor embeda (hex bez #, np. FF0000)"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def send_message(
        self,
        interaction: discord.Interaction,
        channel: discord.TextChannel,
        title: str,
        description: str,
        color: str = "0099FF"
    ):
        """Wysyła wiadomość bota na kanał."""
        try:
            # Konwersja koloru
            try:
                color_int = int(color, 16)
                color_obj = discord.Color(color_int)
            except ValueError:
                await interaction.response.send_message(
                    "❌ Nieprawidłowy format koloru. Użyj formatu hex bez #",
                    ephemeral=True
                )
                return

            # Tworzenie embeda
            embed = discord.Embed(
                title=title,
                description=description,
                color=color_obj,
                timestamp=datetime.now()
            )
            embed.set_footer(
                text=interaction.guild.name,
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )

            # Wysłanie wiadomości
            try:
                message = await channel.send(embed=embed)
            except discord.Forbidden:
                await interaction.response.send_message(
                    "❌ Brak uprawnień do wysłania wiadomości na kanał",
                    ephemeral=True
                )
                return

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "bot_message",
                user_id=interaction.user.id,
                action=f"Wysłana wiadomość na kanał {channel.name}",
                reason=f"Tytuł: {title}"
            )

            # Odpowiedź do użytkownika
            embed_response = discord.Embed(
                title="✓ Wiadomość Wysłana",
                description=f"Wiadomość została wysłana na kanał {channel.mention}",
                color=discord.Color.green()
            )
            
            await interaction.response.send_message(embed=embed_response)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="logs", description="Wyświetla logi serwera")
    @app_commands.describe(
        log_type="Typ logu (ban, kick, verification, member_join, member_leave, boost, bot_message)",
        limit="Liczba logów do wyświetlenia (1-50)"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def view_logs(
        self,
        interaction: discord.Interaction,
        log_type: str = None,
        limit: int = 10
    ):
        """Wyświetla logi serwera."""
        try:
            from bot_database import get_logs
            
            # Ograniczenie limitu
            if limit < 1 or limit > 50:
                limit = 10

            # Pobieranie logów
            logs = await get_logs(interaction.guild.id, log_type, limit)

            if not logs:
                await interaction.response.send_message(
                    "❌ Brak logów do wyświetlenia",
                    ephemeral=True
                )
                return

            # Tworzenie embeda
            embed = discord.Embed(
                title="📋 Logi Serwera",
                description=f"Ostatnie {len(logs)} logów",
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )

            for log in logs[:10]:  # Maksymalnie 10 pól w embedzie
                log_id, guild_id, log_type_db, user_id, target_user_id, action, reason, timestamp = log
                
                field_title = f"[{log_type_db.upper()}] {timestamp}"
                field_value = f"**Akcja:** {action}\n"
                
                if reason:
                    field_value += f"**Powód:** {reason}\n"
                
                if user_id:
                    field_value += f"**Użytkownik:** <@{user_id}>\n"
                
                if target_user_id:
                    field_value += f"**Cel:** <@{target_user_id}>"
                
                embed.add_field(name=field_title, value=field_value, inline=False)

            embed.set_footer(
                text=interaction.guild.name,
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )

            await interaction.response.send_message(embed=embed)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="setup_logs", description="Konfiguruje kanały do logów")
    @app_commands.describe(
        log_channel="Kanał do logów moderacji",
        ban_log_channel="Kanał do logów banów",
        boost_log_channel="Kanał do logów boostów",
        join_leave_log_channel="Kanał do logów dołączania/opuszczania"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_logs(
        self,
        interaction: discord.Interaction,
        log_channel: discord.TextChannel = None,
        ban_log_channel: discord.TextChannel = None,
        boost_log_channel: discord.TextChannel = None,
        join_leave_log_channel: discord.TextChannel = None
    ):
        """Konfiguruje kanały do logów."""
        try:
            # Pobieranie aktualnej konfiguracji
            config = await get_server_config(interaction.guild.id)
            
            # Przygotowanie danych do aktualizacji
            update_data = {}
            
            if log_channel:
                update_data["log_channel_id"] = log_channel.id
            
            if ban_log_channel:
                update_data["ban_log_channel_id"] = ban_log_channel.id
            
            if boost_log_channel:
                update_data["boost_log_channel_id"] = boost_log_channel.id
            
            if join_leave_log_channel:
                update_data["join_leave_log_channel_id"] = join_leave_log_channel.id

            if not update_data:
                await interaction.response.send_message(
                    "❌ Musisz wybrać co najmniej jeden kanał",
                    ephemeral=True
                )
                return

            # Zapisanie konfiguracji
            await save_server_config(interaction.guild.id, update_data)

            # Odpowiedź do użytkownika
            embed = discord.Embed(
                title="✓ Kanały Logów Skonfigurowane",
                description="Kanały do logów zostały pomyślnie skonfigurowane",
                color=discord.Color.green()
            )
            
            if log_channel:
                embed.add_field(name="Kanał Logów", value=log_channel.mention, inline=True)
            
            if ban_log_channel:
                embed.add_field(name="Kanał Banów", value=ban_log_channel.mention, inline=True)
            
            if boost_log_channel:
                embed.add_field(name="Kanał Boostów", value=boost_log_channel.mention, inline=True)
            
            if join_leave_log_channel:
                embed.add_field(name="Kanał Dołączania/Opuszczania", value=join_leave_log_channel.mention, inline=True)
            
            await interaction.response.send_message(embed=embed)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Communication(bot))
