"""
Moduł weryfikacji - system weryfikacji użytkowników i przydzielania roli.
"""

import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime
from bot_database import verify_user, is_verified, get_server_config, add_log


class Verification(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="verify", description="Weryfikuje użytkownika i przyznaje rolę")
    async def verify(self, interaction: discord.Interaction):
        """Weryfikuje użytkownika."""
        try:
            # Sprawdzenie czy użytkownik jest już zweryfikowany
            if await is_verified(interaction.guild.id, interaction.user.id):
                await interaction.response.send_message(
                    "✓ Jesteś już zweryfikowany!",
                    ephemeral=True
                )
                return

            # Pobieranie konfiguracji serwera
            config = await get_server_config(interaction.guild.id)
            
            if not config or not config[5]:  # verification_role_id
                await interaction.response.send_message(
                    "❌ Rola weryfikacji nie jest skonfigurowana na tym serwerze",
                    ephemeral=True
                )
                return

            # Pobieranie roli
            verification_role = interaction.guild.get_role(config[5])
            
            if not verification_role:
                await interaction.response.send_message(
                    "❌ Rola weryfikacji nie istnieje",
                    ephemeral=True
                )
                return

            # Przyznawanie roli
            try:
                await interaction.user.add_roles(verification_role)
            except discord.Forbidden:
                await interaction.response.send_message(
                    "❌ Bot nie ma uprawnień do przyznawania ról",
                    ephemeral=True
                )
                return

            # Zapisanie weryfikacji w bazie danych
            await verify_user(interaction.guild.id, interaction.user.id)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "verification",
                user_id=interaction.user.id,
                action=f"Zweryfikowany użytkownik: {interaction.user.name}"
            )

            # Wysłanie embeda
            embed = discord.Embed(
                title="✓ Weryfikacja Pomyślna",
                description=f"Witaj na serwerze {interaction.guild.name}! 👋",
                color=discord.Color.green(),
                timestamp=datetime.now()
            )
            embed.add_field(name="Rola", value=verification_role.mention, inline=False)
            embed.add_field(name="Masz teraz dostęp do wszystkich kanałów", value="Powodzenia!", inline=False)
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

    @app_commands.command(name="setup_verification", description="Konfiguruje system weryfikacji")
    @app_commands.describe(
        role="Rola do przyznania po weryfikacji",
        channel="Kanał weryfikacji"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_verification(
        self,
        interaction: discord.Interaction,
        role: discord.Role,
        channel: discord.TextChannel
    ):
        """Konfiguruje system weryfikacji."""
        try:
            from bot_database import save_server_config
            
            # Pobieranie aktualnej konfiguracji
            config = await get_server_config(interaction.guild.id)
            
            if config:
                # Aktualizacja
                await save_server_config(
                    interaction.guild.id,
                    {
                        "verification_role_id": role.id,
                        "verification_channel_id": channel.id
                    }
                )
            else:
                # Nowa konfiguracja
                await save_server_config(
                    interaction.guild.id,
                    {
                        "verification_role_id": role.id,
                        "verification_channel_id": channel.id
                    }
                )

            # Wysłanie embeda na kanał weryfikacji
            embed = discord.Embed(
                title="🔐 Weryfikacja Serwera",
                description="Kliknij przycisk poniżej, aby się zweryfikować i uzyskać dostęp do serwera",
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )
            embed.add_field(
                name="Co to oznacza?",
                value="Po weryfikacji uzyskasz dostęp do wszystkich kanałów na serwerze",
                inline=False
            )
            embed.set_footer(
                text=interaction.guild.name,
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )
            
            view = VerificationView()
            
            try:
                await channel.send(embed=embed, view=view)
            except discord.Forbidden:
                await interaction.response.send_message(
                    "❌ Brak uprawnień do wysłania wiadomości na kanał",
                    ephemeral=True
                )
                return

            # Odpowiedź do administratora
            embed_response = discord.Embed(
                title="✓ Weryfikacja Skonfigurowana",
                description="System weryfikacji został pomyślnie skonfigurowany",
                color=discord.Color.green()
            )
            embed_response.add_field(name="Rola", value=role.mention, inline=True)
            embed_response.add_field(name="Kanał", value=channel.mention, inline=True)
            
            await interaction.response.send_message(embed=embed_response)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


class VerificationView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Weryfikuj się", style=discord.ButtonStyle.green, emoji="✓")
    async def verify_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Przycisk weryfikacji."""
        # Uruchomienie komendy verify
        await interaction.response.defer(ephemeral=True)
        
        try:
            from bot_database import verify_user, is_verified, get_server_config
            
            # Sprawdzenie czy użytkownik jest już zweryfikowany
            if await is_verified(interaction.guild.id, interaction.user.id):
                await interaction.followup.send(
                    "✓ Jesteś już zweryfikowany!",
                    ephemeral=True
                )
                return

            # Pobieranie konfiguracji serwera
            config = await get_server_config(interaction.guild.id)
            
            if not config or not config[5]:  # verification_role_id
                await interaction.followup.send(
                    "❌ Rola weryfikacji nie jest skonfigurowana",
                    ephemeral=True
                )
                return

            # Pobieranie roli
            verification_role = interaction.guild.get_role(config[5])
            
            if not verification_role:
                await interaction.followup.send(
                    "❌ Rola weryfikacji nie istnieje",
                    ephemeral=True
                )
                return

            # Przyznawanie roli
            try:
                await interaction.user.add_roles(verification_role)
            except discord.Forbidden:
                await interaction.followup.send(
                    "❌ Bot nie ma uprawnień do przyznawania ról",
                    ephemeral=True
                )
                return

            # Zapisanie weryfikacji w bazie danych
            await verify_user(interaction.guild.id, interaction.user.id)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "verification",
                user_id=interaction.user.id,
                action=f"Zweryfikowany użytkownik: {interaction.user.name}"
            )

            # Wysłanie embeda
            embed = discord.Embed(
                title="✓ Weryfikacja Pomyślna",
                description=f"Witaj na serwerze {interaction.guild.name}! 👋",
                color=discord.Color.green(),
                timestamp=datetime.now()
            )
            embed.add_field(name="Rola", value=verification_role.mention, inline=False)
            embed.add_field(name="Masz teraz dostęp do wszystkich kanałów", value="Powodzenia!", inline=False)
            embed.set_footer(
                text=interaction.guild.name,
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )
            
            await interaction.followup.send(embed=embed, ephemeral=True)

        except Exception as e:
            await interaction.followup.send(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Verification(bot))
