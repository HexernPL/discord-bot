"""
Moduł donatorów - system donatorów i rang.
"""

import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime
from bot_database import add_donator, get_donator, get_server_config, add_log, save_server_config


class Donators(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="setup_donators", description="Konfiguruje system donatorów")
    @app_commands.describe(
        donator_role="Rola dla donatorów",
        donator_plus_role="Rola dla donatorów+",
        donator_channel="Kanał do powiadomień o donatorach"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_donators(
        self,
        interaction: discord.Interaction,
        donator_role: discord.Role = None,
        donator_plus_role: discord.Role = None,
        donator_channel: discord.TextChannel = None
    ):
        """Konfiguruje system donatorów."""
        try:
            # Przygotowanie danych do aktualizacji
            update_data = {}
            
            if donator_role:
                update_data["donator_role_id"] = donator_role.id
            
            if donator_plus_role:
                update_data["donator_plus_role_id"] = donator_plus_role.id
            
            if donator_channel:
                update_data["giveaway_channel_id"] = donator_channel.id

            if not update_data:
                await interaction.response.send_message(
                    "❌ Musisz wybrać co najmniej jedną rolę",
                    ephemeral=True
                )
                return

            # Zapisanie konfiguracji
            await save_server_config(interaction.guild.id, update_data)

            # Odpowiedź do użytkownika
            embed = discord.Embed(
                title="✓ System Donatorów Skonfigurowany",
                description="System donatorów został pomyślnie skonfigurowany",
                color=discord.Color.green()
            )
            
            if donator_role:
                embed.add_field(name="Rola Donator", value=donator_role.mention, inline=True)
            
            if donator_plus_role:
                embed.add_field(name="Rola Donator+", value=donator_plus_role.mention, inline=True)
            
            if donator_channel:
                embed.add_field(name="Kanał Powiadomień", value=donator_channel.mention, inline=True)
            
            await interaction.response.send_message(embed=embed)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="add_donator", description="Dodaje donatora")
    @app_commands.describe(
        user="Użytkownik",
        tier="Tier donatora (donator/donator_plus)",
        amount="Kwota darowizny"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def add_donator(
        self,
        interaction: discord.Interaction,
        user: discord.Member,
        tier: str = "donator",
        amount: float = 0
    ):
        """Dodaje donatora."""
        try:
            # Walidacja tier
            if tier not in ["donator", "donator_plus"]:
                await interaction.response.send_message(
                    "❌ Nieprawidłowy tier. Użyj: donator lub donator_plus",
                    ephemeral=True
                )
                return

            # Pobieranie konfiguracji
            config = await get_server_config(interaction.guild.id)
            
            if not config:
                await interaction.response.send_message(
                    "❌ System donatorów nie jest skonfigurowany",
                    ephemeral=True
                )
                return

            # Pobieranie odpowiedniej roli
            if tier == "donator":
                role_id = config[12]  # donator_role_id
            else:
                role_id = config[13]  # donator_plus_role_id

            if not role_id:
                await interaction.response.send_message(
                    f"❌ Rola dla {tier} nie jest skonfigurowana",
                    ephemeral=True
                )
                return

            # Pobieranie roli
            role = interaction.guild.get_role(role_id)
            
            if not role:
                await interaction.response.send_message(
                    "❌ Rola nie istnieje",
                    ephemeral=True
                )
                return

            # Przyznawanie roli
            try:
                await user.add_roles(role)
            except discord.Forbidden:
                await interaction.response.send_message(
                    "❌ Brak uprawnień do przyznawania ról",
                    ephemeral=True
                )
                return

            # Dodanie donatora do bazy danych
            await add_donator(interaction.guild.id, user.id, tier, amount)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "donator_added",
                user_id=interaction.user.id,
                target_user_id=user.id,
                action=f"Dodany donator: {user.name} ({tier})",
                reason=f"Kwota: {amount}"
            )

            # Wysłanie embeda na kanał donatorów
            if config and config[11]:  # giveaway_channel_id (używamy do powiadomień)
                channel = self.bot.get_channel(config[11])
                if channel:
                    embed = discord.Embed(
                        title="💎 Nowy Donator!",
                        description=f"{user.mention} został donatorem!",
                        color=discord.Color.gold(),
                        timestamp=datetime.now()
                    )
                    embed.add_field(name="Tier", value=tier.upper(), inline=True)
                    if amount > 0:
                        embed.add_field(name="Kwota", value=f"{amount} PLN", inline=True)
                    embed.add_field(name="Rola", value=role.mention, inline=True)
                    embed.set_thumbnail(url=user.avatar.url if user.avatar else None)
                    embed.set_footer(
                        text=interaction.guild.name,
                        icon_url=interaction.guild.icon.url if interaction.guild.icon else None
                    )
                    
                    try:
                        await channel.send(embed=embed)
                    except discord.Forbidden:
                        pass

            # Wysłanie DM do donatora
            try:
                embed_dm = discord.Embed(
                    title="💎 Dziękujemy za Wsparcie!",
                    description=f"Dziękujemy za wsparcie serwera {interaction.guild.name}!",
                    color=discord.Color.gold()
                )
                embed_dm.add_field(name="Tier", value=tier.upper(), inline=False)
                if amount > 0:
                    embed_dm.add_field(name="Kwota", value=f"{amount} PLN", inline=False)
                embed_dm.add_field(name="Rola", value=role.mention, inline=False)
                
                await user.send(embed=embed_dm)
            except discord.Forbidden:
                pass

            # Odpowiedź do administratora
            embed_response = discord.Embed(
                title="✓ Donator Dodany",
                description=f"{user.mention} został dodany jako donator",
                color=discord.Color.green()
            )
            embed_response.add_field(name="Tier", value=tier.upper(), inline=True)
            if amount > 0:
                embed_response.add_field(name="Kwota", value=f"{amount} PLN", inline=True)
            embed_response.add_field(name="Rola", value=role.mention, inline=True)
            
            await interaction.response.send_message(embed=embed_response)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="donator_info", description="Wyświetla informacje o donatorze")
    @app_commands.describe(user="Użytkownik")
    async def donator_info(
        self,
        interaction: discord.Interaction,
        user: discord.Member = None
    ):
        """Wyświetla informacje o donatorze."""
        try:
            if not user:
                user = interaction.user

            # Pobieranie informacji o donatorze
            donator = await get_donator(interaction.guild.id, user.id)

            if not donator:
                await interaction.response.send_message(
                    f"❌ {user.mention} nie jest donatorem",
                    ephemeral=True
                )
                return

            # Rozpakowanie danych
            donator_id, guild_id, user_id, tier, purchase_date, amount = donator

            # Tworzenie embeda
            embed = discord.Embed(
                title="💎 Informacje o Donatorze",
                description=f"Informacje o {user.mention}",
                color=discord.Color.gold(),
                timestamp=datetime.now()
            )
            embed.add_field(name="Tier", value=tier.upper(), inline=True)
            embed.add_field(name="Kwota", value=f"{amount} PLN" if amount else "Brak", inline=True)
            embed.add_field(name="Data Wsparcia", value=purchase_date.strftime("%d.%m.%Y") if purchase_date else "Brak", inline=True)
            embed.set_thumbnail(url=user.avatar.url if user.avatar else None)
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


async def setup(bot):
    await bot.add_cog(Donators(bot))
