"""
Główny plik bota Discorda.
Zawiera podstawową strukturę i inicjalizację bota.
"""

import discord
from discord.ext import commands, tasks
import os
from dotenv import load_dotenv
import asyncio
from bot_database import init_database
from datetime import datetime

# Ładowanie zmiennych środowiskowych
load_dotenv()
TOKEN = os.getenv("DISCORD_TOKEN")

# Konfiguracja intencji bota
intents = discord.Intents.default()
intents.message_content = True
intents.members = True
intents.guilds = True
intents.guild_messages = True
intents.direct_messages = True
intents.moderation = True

# Inicjalizacja bota
bot = commands.Bot(command_prefix="/", intents=intents)

# Globalne zmienne
bot.synced = False


@bot.event
async def on_ready():
    """Wywoływane gdy bot się połączy."""
    print(f"✓ Bot zalogowany jako {bot.user}")
    print(f"✓ Bot jest gotów!")
    print(f"✓ Liczba serwerów: {len(bot.guilds)}")
    
    # Inicjalizacja bazy danych
    await init_database()
    
    # Synchronizacja slash commandów
    if not bot.synced:
        await bot.tree.sync()
        bot.synced = True
        print("✓ Slash commands zsynchronizowane")
    
    # Uruchomienie zadań w tle
    update_member_counts.start()


@bot.event
async def on_guild_join(guild: discord.Guild):
    """Wywoływane gdy bot dołączy do serwera."""
    print(f"✓ Bot dołączył do serwera: {guild.name} (ID: {guild.id})")
    
    # Automatyczne utworzenie konfiguracji serwera
    from bot_database import save_server_config
    await save_server_config(guild.id, {"guild_name": guild.name})


@bot.event
async def on_guild_remove(guild: discord.Guild):
    """Wywoływane gdy bot opuści serwer."""
    print(f"✗ Bot opuścił serwer: {guild.name} (ID: {guild.id})")


@bot.event
async def on_member_join(member: discord.Member):
    """Wywoływane gdy nowy użytkownik dołączy do serwera."""
    print(f"✓ Nowy użytkownik: {member.name} dołączył do {member.guild.name}")
    
    from bot_database import add_log, get_server_config
    
    # Dodanie logu
    await add_log(
        member.guild.id,
        "member_join",
        user_id=member.id,
        action=f"{member.name} dołączył do serwera"
    )
    
    # Wysłanie welcome message na kanał logów
    config = await get_server_config(member.guild.id)
    if config and config[3]:  # join_leave_log_channel_id
        channel = bot.get_channel(config[3])
        if channel:
            embed = discord.Embed(
                title="👋 Nowy Użytkownik",
                description=f"{member.mention} dołączył do serwera",
                color=discord.Color.green(),
                timestamp=datetime.now()
            )
            embed.set_thumbnail(url=member.avatar.url if member.avatar else None)
            embed.add_field(name="Nazwa", value=member.name, inline=True)
            embed.add_field(name="ID", value=member.id, inline=True)
            embed.add_field(name="Konto utworzone", value=member.created_at.strftime("%d.%m.%Y"), inline=True)
            embed.set_footer(text=member.guild.name, icon_url=member.guild.icon.url if member.guild.icon else None)
            
            try:
                await channel.send(embed=embed)
            except discord.Forbidden:
                print(f"✗ Brak uprawnień do wysłania wiadomości na kanał {channel.name}")


@bot.event
async def on_member_remove(member: discord.Member):
    """Wywoływane gdy użytkownik opuści serwer."""
    print(f"✗ Użytkownik: {member.name} opuścił {member.guild.name}")
    
    from bot_database import add_log, get_server_config
    
    # Dodanie logu
    await add_log(
        member.guild.id,
        "member_leave",
        user_id=member.id,
        action=f"{member.name} opuścił serwer"
    )
    
    # Wysłanie goodbye message na kanał logów
    config = await get_server_config(member.guild.id)
    if config and config[3]:  # join_leave_log_channel_id
        channel = bot.get_channel(config[3])
        if channel:
            embed = discord.Embed(
                title="👋 Użytkownik Opuścił Serwer",
                description=f"{member.name} opuścił serwer",
                color=discord.Color.red(),
                timestamp=datetime.now()
            )
            embed.set_thumbnail(url=member.avatar.url if member.avatar else None)
            embed.add_field(name="Nazwa", value=member.name, inline=True)
            embed.add_field(name="ID", value=member.id, inline=True)
            embed.set_footer(text=member.guild.name, icon_url=member.guild.icon.url if member.guild.icon else None)
            
            try:
                await channel.send(embed=embed)
            except discord.Forbidden:
                print(f"✗ Brak uprawnień do wysłania wiadomości na kanał {channel.name}")


@bot.event
async def on_member_update(before: discord.Member, after: discord.Member):
    """Wywoływane gdy profil użytkownika się zmieni."""
    from bot_database import add_log, get_server_config
    
    # Sprawdzenie czy użytkownik dostał nową rolę (boost)
    if before.roles != after.roles:
        new_roles = set(after.roles) - set(before.roles)
        removed_roles = set(before.roles) - set(after.roles)
        
        if new_roles:
            for role in new_roles:
                if "boost" in role.name.lower() or role.id == after.guild.id:
                    # Boost log
                    config = await get_server_config(after.guild.id)
                    if config and config[8]:  # boost_log_channel_id
                        channel = bot.get_channel(config[8])
                        if channel:
                            embed = discord.Embed(
                                title="🚀 Boost Serwera!",
                                description=f"{after.mention} boosnął serwer!",
                                color=discord.Color.purple(),
                                timestamp=datetime.now()
                            )
                            embed.set_thumbnail(url=after.avatar.url if after.avatar else None)
                            embed.add_field(name="Użytkownik", value=after.name, inline=True)
                            embed.add_field(name="Liczba boostów", value=str(after.guild.premium_subscription_count), inline=True)
                            embed.set_footer(text=after.guild.name, icon_url=after.guild.icon.url if after.guild.icon else None)
                            
                            try:
                                await channel.send(embed=embed)
                            except discord.Forbidden:
                                print(f"✗ Brak uprawnień do wysłania wiadomości")
                            
                            await add_log(
                                after.guild.id,
                                "boost",
                                user_id=after.id,
                                action=f"{after.name} boosnął serwer"
                            )


@tasks.loop(minutes=5)
async def update_member_counts():
    """Aktualizuje licznik osób na kanałach."""
    from bot_database import get_server_config
    
    for guild in bot.guilds:
        config = await get_server_config(guild.id)
        if config and config[4]:  # member_count_channel_id
            channel = bot.get_channel(config[4])
            if channel and isinstance(channel, discord.VoiceChannel):
                member_count = len([m for m in guild.members if not m.bot])
                new_name = f"👥 Wszyscy: {member_count}"
                
                if channel.name != new_name:
                    try:
                        await channel.edit(name=new_name)
                    except discord.Forbidden:
                        print(f"✗ Brak uprawnień do edycji kanału {channel.name}")


@update_member_counts.before_loop
async def before_update_member_counts():
    """Czeka na gotowość bota przed uruchomieniem zadania."""
    await bot.wait_until_ready()


async def load_cogs():
    """Ładuje wszystkie cogi (moduły)."""
    cogs_dir = "cogs"
    
    if not os.path.exists(cogs_dir):
        os.makedirs(cogs_dir)
        print(f"✓ Folder {cogs_dir} utworzony")
    
    for filename in os.listdir(cogs_dir):
        if filename.endswith(".py"):
            try:
                await bot.load_extension(f"cogs.{filename[:-3]}")
                print(f"✓ Załadowany cog: {filename[:-3]}")
            except Exception as e:
                print(f"✗ Błąd przy ładowaniu coga {filename}: {e}")


async def main():
    """Główna funkcja."""
    async with bot:
        # Ładowanie cogów
        await load_cogs()
        
        # Uruchomienie bota
        await bot.start(TOKEN)


if __name__ == "__main__":
    if not TOKEN:
        print("✗ DISCORD_TOKEN nie znaleziony w pliku .env")
        print("Proszę ustawić DISCORD_TOKEN w pliku .env")
        exit(1)
    
    asyncio.run(main())
