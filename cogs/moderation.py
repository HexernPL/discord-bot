"""
Moduł moderacji - komendy /ban, /kick, /warn, /mute itp.
"""

import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime, timedelta
from bot_database import add_log, get_server_config


class Moderation(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="ban", description="Banuje użytkownika z serwera")
    @app_commands.describe(
        user="Użytkownik do zbanowania",
        reason="Powód banu",
        delete_messages="Czy usunąć wiadomości (0-7 dni)"
    )
    @app_commands.checks.has_permissions(ban_members=True)
    async def ban(
        self,
        interaction: discord.Interaction,
        user: discord.User,
        reason: str = "Brak podanego powodu",
        delete_messages: int = 0
    ):
        """Banuje użytkownika."""
        try:
            # Sprawdzenie czy bot ma uprawnienia
            if not interaction.guild.me.guild_permissions.ban_members:
                await interaction.response.send_message(
                    "❌ Bot nie ma uprawnień do banowania użytkowników",
                    ephemeral=True
                )
                return

            # Banowanie użytkownika
            await interaction.guild.ban(
                user,
                reason=reason,
                delete_message_seconds=delete_messages * 86400
            )

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "ban",
                user_id=interaction.user.id,
                target_user_id=user.id,
                action=f"Zbanowany użytkownik: {user.name}",
                reason=reason
            )

            # Wysłanie embeda na kanał logów
            config = await get_server_config(interaction.guild.id)
            if config and config[5]:  # ban_log_channel_id
                log_channel = self.bot.get_channel(config[5])
                if log_channel:
                    embed = discord.Embed(
                        title="🚫 Użytkownik Zbanowany",
                        description=f"Użytkownik {user.mention} został zbanowany",
                        color=discord.Color.red(),
                        timestamp=datetime.now()
                    )
                    embed.add_field(name="Użytkownik", value=f"{user.name} ({user.id})", inline=False)
                    embed.add_field(name="Powód", value=reason, inline=False)
                    embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
                    embed.set_footer(
                        text=interaction.guild.name,
                        icon_url=interaction.guild.icon.url if interaction.guild.icon else None
                    )
                    
                    try:
                        await log_channel.send(embed=embed)
                    except discord.Forbidden:
                        pass

            # Odpowiedź do użytkownika
            embed = discord.Embed(
                title="✓ Użytkownik Zbanowany",
                description=f"{user.mention} został zbanowany z serwera",
                color=discord.Color.green()
            )
            embed.add_field(name="Powód", value=reason, inline=False)
            
            await interaction.response.send_message(embed=embed)

        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ Brak uprawnień do banowania tego użytkownika",
                ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="kick", description="Wyrzuca użytkownika z serwera")
    @app_commands.describe(
        user="Użytkownik do wyrzucenia",
        reason="Powód wyrzucenia"
    )
    @app_commands.checks.has_permissions(kick_members=True)
    async def kick(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        reason: str = "Brak podanego powodu"
    ):
        """Wyrzuca użytkownika."""
        try:
            # Sprawdzenie czy bot ma uprawnienia
            if not interaction.guild.me.guild_permissions.kick_members:
                await interaction.response.send_message(
                    "❌ Bot nie ma uprawnień do wyrzucania użytkowników",
                    ephemeral=True
                )
                return

            # Wyrzucenie użytkownika
            await user.kick(reason=reason)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "kick",
                user_id=interaction.user.id,
                target_user_id=user.id,
                action=f"Wyrzucony użytkownik: {user.name}",
                reason=reason
            )

            # Wysłanie embeda na kanał logów
            config = await get_server_config(interaction.guild.id)
            if config and config[5]:  # ban_log_channel_id
                log_channel = self.bot.get_channel(config[5])
                if log_channel:
                    embed = discord.Embed(
                        title="👢 Użytkownik Wyrzucony",
                        description=f"Użytkownik {user.mention} został wyrzucony",
                        color=discord.Color.orange(),
                        timestamp=datetime.now()
                    )
                    embed.add_field(name="Użytkownik", value=f"{user.name} ({user.id})", inline=False)
                    embed.add_field(name="Powód", value=reason, inline=False)
                    embed.add_field(name="Moderator", value=interaction.user.mention, inline=False)
                    embed.set_footer(
                        text=interaction.guild.name,
                        icon_url=interaction.guild.icon.url if interaction.guild.icon else None
                    )
                    
                    try:
                        await log_channel.send(embed=embed)
                    except discord.Forbidden:
                        pass

            # Odpowiedź do użytkownika
            embed = discord.Embed(
                title="✓ Użytkownik Wyrzucony",
                description=f"{user.mention} został wyrzucony z serwera",
                color=discord.Color.green()
            )
            embed.add_field(name="Powód", value=reason, inline=False)
            
            await interaction.response.send_message(embed=embed)

        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ Brak uprawnień do wyrzucenia tego użytkownika",
                ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="warn", description="Ostrzega użytkownika")
    @app_commands.describe(
        user="Użytkownik do ostrzeżenia",
        reason="Powód ostrzeżenia"
    )
    @app_commands.checks.has_permissions(moderate_members=True)
    async def warn(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        reason: str = "Brak podanego powodu"
    ):
        """Ostrzega użytkownika."""
        try:
            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "warn",
                user_id=interaction.user.id,
                target_user_id=user.id,
                action=f"Ostrzeżenie dla: {user.name}",
                reason=reason
            )

            # Wysłanie DM do użytkownika
            try:
                embed = discord.Embed(
                    title="⚠️ Ostrzeżenie",
                    description=f"Otrzymałeś ostrzeżenie na serwerze {interaction.guild.name}",
                    color=discord.Color.yellow()
                )
                embed.add_field(name="Powód", value=reason, inline=False)
                embed.add_field(name="Moderator", value=interaction.user.name, inline=False)
                
                await user.send(embed=embed)
            except discord.Forbidden:
                pass

            # Odpowiedź do moderatora
            embed = discord.Embed(
                title="✓ Ostrzeżenie Wysłane",
                description=f"{user.mention} otrzymał ostrzeżenie",
                color=discord.Color.green()
            )
            embed.add_field(name="Powód", value=reason, inline=False)
            
            await interaction.response.send_message(embed=embed)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="mute", description="Wycisza użytkownika")
    @app_commands.describe(
        user="Użytkownik do wyciszenia",
        duration="Czas wyciszenia w minutach",
        reason="Powód wyciszenia"
    )
    @app_commands.checks.has_permissions(moderate_members=True)
    async def mute(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        duration: int = 10,
        reason: str = "Brak podanego powodu"
    ):
        """Wycisza użytkownika."""
        try:
            # Wyciszenie użytkownika
            timeout_until = datetime.utcnow() + timedelta(minutes=duration)
            await user.timeout(timeout_until, reason=reason)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "mute",
                user_id=interaction.user.id,
                target_user_id=user.id,
                action=f"Wyciszony użytkownik: {user.name} na {duration} minut",
                reason=reason
            )

            # Odpowiedź do użytkownika
            embed = discord.Embed(
                title="🔇 Użytkownik Wyciszony",
                description=f"{user.mention} został wyciszony na {duration} minut",
                color=discord.Color.blue()
            )
            embed.add_field(name="Powód", value=reason, inline=False)
            
            await interaction.response.send_message(embed=embed)

        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ Brak uprawnień do wyciszenia tego użytkownika",
                ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="unmute", description="Odcisza użytkownika")
    @app_commands.describe(user="Użytkownik do odciszenia")
    @app_commands.checks.has_permissions(moderate_members=True)
    async def unmute(
        self,
        interaction: discord.Interaction,
        user: discord.Member
    ):
        """Odcisza użytkownika."""
        try:
            # Odciszenie użytkownika
            await user.timeout(None)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "unmute",
                user_id=interaction.user.id,
                target_user_id=user.id,
                action=f"Odciszony użytkownik: {user.name}"
            )

            # Odpowiedź do użytkownika
            embed = discord.Embed(
                title="🔊 Użytkownik Odciszony",
                description=f"{user.mention} został odciszony",
                color=discord.Color.green()
            )
            
            await interaction.response.send_message(embed=embed)

        except discord.Forbidden:
            await interaction.response.send_message(
                "❌ Brak uprawnień do odciszenia tego użytkownika",
                ephemeral=True
            )
        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Moderation(bot))
