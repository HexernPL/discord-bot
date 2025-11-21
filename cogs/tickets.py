"""
Moduł ticketów - system zgłoszeń i ticketów.
"""

import discord
from discord.ext import commands
from discord import app_commands
from datetime import datetime
from bot_database import create_ticket, close_ticket, get_ticket, get_server_config, add_log


class Tickets(commands.Cog):
    def __init__(self, bot):
        self.bot = bot

    @app_commands.command(name="setup_tickets", description="Konfiguruje system ticketów")
    @app_commands.describe(
        category="Kategoria dla ticketów",
        support_role="Rola wsparcia technicznego"
    )
    @app_commands.checks.has_permissions(administrator=True)
    async def setup_tickets(
        self,
        interaction: discord.Interaction,
        category: discord.CategoryChannel,
        support_role: discord.Role
    ):
        """Konfiguruje system ticketów."""
        try:
            from bot_database import save_server_config
            
            # Zapisanie konfiguracji
            await save_server_config(
                interaction.guild.id,
                {
                    "ticket_category_id": category.id,
                    "ticket_support_role_id": support_role.id
                }
            )

            # Wysłanie embeda na kanał
            embed = discord.Embed(
                title="🎫 System Ticketów",
                description="Kliknij przycisk poniżej, aby otworzyć ticket",
                color=discord.Color.blue(),
                timestamp=datetime.now()
            )
            embed.add_field(
                name="Co to jest ticket?",
                value="Ticket to prywatny kanał do komunikacji z zespołem wsparcia",
                inline=False
            )
            embed.set_footer(
                text=interaction.guild.name,
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )

            view = TicketView()
            
            # Wysłanie wiadomości na kanał
            channel = interaction.channel
            try:
                await channel.send(embed=embed, view=view)
            except discord.Forbidden:
                await interaction.response.send_message(
                    "❌ Brak uprawnień do wysłania wiadomości",
                    ephemeral=True
                )
                return

            # Odpowiedź do administratora
            embed_response = discord.Embed(
                title="✓ System Ticketów Skonfigurowany",
                description="System ticketów został pomyślnie skonfigurowany",
                color=discord.Color.green()
            )
            embed_response.add_field(name="Kategoria", value=category.mention, inline=True)
            embed_response.add_field(name="Rola Wsparcia", value=support_role.mention, inline=True)
            
            await interaction.response.send_message(embed=embed_response)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )

    @app_commands.command(name="close_ticket", description="Zamyka ticket")
    @app_commands.checks.has_permissions(manage_channels=True)
    async def close_ticket_cmd(self, interaction: discord.Interaction):
        """Zamyka ticket."""
        try:
            # Sprawdzenie czy kanał jest ticketem
            ticket = await get_ticket(interaction.channel.id)
            
            if not ticket:
                await interaction.response.send_message(
                    "❌ To nie jest ticket",
                    ephemeral=True
                )
                return

            # Zamknięcie ticketu
            await close_ticket(interaction.channel.id)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "ticket_closed",
                user_id=interaction.user.id,
                action=f"Zamknięty ticket: {interaction.channel.name}"
            )

            # Wysłanie embeda
            embed = discord.Embed(
                title="🎫 Ticket Zamknięty",
                description="Ticket zostanie usunięty za 5 sekund...",
                color=discord.Color.red(),
                timestamp=datetime.now()
            )
            
            await interaction.response.send_message(embed=embed)

            # Usunięcie kanału po 5 sekundach
            import asyncio
            await asyncio.sleep(5)
            
            try:
                await interaction.channel.delete()
            except discord.Forbidden:
                print("✗ Brak uprawnień do usunięcia kanału")

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


class TicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Otwórz Ticket", style=discord.ButtonStyle.blurple, emoji="🎫")
    async def open_ticket(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Otwiera ticket."""
        try:
            # Pobieranie konfiguracji
            config = await get_server_config(interaction.guild.id)
            
            if not config or not config[9]:  # ticket_category_id
                await interaction.response.send_message(
                    "❌ Kategoria ticketów nie jest skonfigurowana",
                    ephemeral=True
                )
                return

            # Pobieranie kategorii
            category = interaction.guild.get_channel(config[9])
            
            if not category:
                await interaction.response.send_message(
                    "❌ Kategoria ticketów nie istnieje",
                    ephemeral=True
                )
                return

            # Tworzenie kanału ticketu
            channel_name = f"ticket-{interaction.user.name}"
            
            # Uprawnienia dla kanału
            overwrites = {
                interaction.guild.default_role: discord.PermissionOverwrite(view_channel=False),
                interaction.user: discord.PermissionOverwrite(view_channel=True, send_messages=True),
            }

            # Dodanie roli wsparcia do uprawnień
            if config and config[10]:  # ticket_support_role_id
                support_role = interaction.guild.get_role(config[10])
                if support_role:
                    overwrites[support_role] = discord.PermissionOverwrite(
                        view_channel=True,
                        send_messages=True,
                        manage_messages=True
                    )

            try:
                ticket_channel = await category.create_text_channel(
                    channel_name,
                    overwrites=overwrites
                )
            except discord.Forbidden:
                await interaction.response.send_message(
                    "❌ Brak uprawnień do tworzenia kanału",
                    ephemeral=True
                )
                return

            # Zapisanie ticketu w bazie danych
            await create_ticket(interaction.guild.id, ticket_channel.id, interaction.user.id)

            # Wysłanie embeda na kanał ticketu
            embed = discord.Embed(
                title="🎫 Nowy Ticket",
                description=f"Witaj {interaction.user.mention}! Zespół wsparcia wkrótce się z Tobą skontaktuje.",
                color=discord.Color.green(),
                timestamp=datetime.now()
            )
            embed.add_field(
                name="Instrukcje",
                value="Opisz swój problem poniżej. Aby zamknąć ticket, użyj komendy `/close_ticket`",
                inline=False
            )
            embed.set_footer(
                text=interaction.guild.name,
                icon_url=interaction.guild.icon.url if interaction.guild.icon else None
            )

            close_view = CloseTicketView()
            await ticket_channel.send(embed=embed, view=close_view)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "ticket_created",
                user_id=interaction.user.id,
                action=f"Otwarty ticket: {ticket_channel.name}"
            )

            # Odpowiedź do użytkownika
            embed_response = discord.Embed(
                title="✓ Ticket Otwarty",
                description=f"Twój ticket został otwarty: {ticket_channel.mention}",
                color=discord.Color.green()
            )
            
            await interaction.response.send_message(embed=embed_response, ephemeral=True)

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


class CloseTicketView(discord.ui.View):
    def __init__(self):
        super().__init__(timeout=None)

    @discord.ui.button(label="Zamknij Ticket", style=discord.ButtonStyle.red, emoji="❌")
    async def close_button(self, interaction: discord.Interaction, button: discord.ui.Button):
        """Zamyka ticket."""
        try:
            # Sprawdzenie uprawnień
            if not interaction.user.guild_permissions.manage_channels:
                await interaction.response.send_message(
                    "❌ Brak uprawnień do zamykania ticketów",
                    ephemeral=True
                )
                return

            # Zamknięcie ticketu
            await close_ticket(interaction.channel.id)

            # Dodanie logu
            await add_log(
                interaction.guild.id,
                "ticket_closed",
                user_id=interaction.user.id,
                action=f"Zamknięty ticket: {interaction.channel.name}"
            )

            # Wysłanie embeda
            embed = discord.Embed(
                title="🎫 Ticket Zamknięty",
                description="Ticket zostanie usunięty za 5 sekund...",
                color=discord.Color.red(),
                timestamp=datetime.now()
            )
            
            await interaction.response.send_message(embed=embed)

            # Usunięcie kanału po 5 sekundach
            import asyncio
            await asyncio.sleep(5)
            
            try:
                await interaction.channel.delete()
            except discord.Forbidden:
                print("✗ Brak uprawnień do usunięcia kanału")

        except Exception as e:
            await interaction.response.send_message(
                f"❌ Błąd: {str(e)}",
                ephemeral=True
            )


async def setup(bot):
    await bot.add_cog(Tickets(bot))
