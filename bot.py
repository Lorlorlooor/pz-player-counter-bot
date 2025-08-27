import discord
import asyncio
import aiorcon
from datetime import datetime
import pytz
import os
from dotenv import load_dotenv

# ==== LOAD CONFIG FROM .env ====
load_dotenv()

TOKEN = os.getenv("DISCORD_TOKEN")         # Discord bot token
CHANNEL_ID = int(os.getenv("CHANNEL_ID"))  # Discord channel ID
SERVER_IP = os.getenv("SERVER_IP")         # PZ server IP
RCON_PORT = int(os.getenv("RCON_PORT"))    # RCON port
RCON_PASSWORD = os.getenv("RCON_PASSWORD") # RCON password
MAX_PLAYERS = int(os.getenv("MAX_PLAYERS", 32))
TIMEZONE = os.getenv("TIMEZONE", "Asia/Manila")

# ==== DISCORD BOT SETUP ====
intents = discord.Intents.default()
client = discord.Client(intents=intents)

async def fetch_player_count():
    """Fetch player list from PZ server via RCON"""
    try:
        async with aiorcon.Client(SERVER_IP, RCON_PORT, RCON_PASSWORD) as rcon:
            response = await rcon.send_command("players")
            if "Players connected" in response:
                try:
                    count = int(response.split("(")[1].split(")")[0])
                except:
                    count = 0
                return count, response
            return 0, response
    except Exception as e:
        return -1, f"Error: {e}"

async def update_status():
    """Update Discord channel name with player count"""
    await client.wait_until_ready()
    channel = client.get_channel(CHANNEL_ID)
    tz = pytz.timezone(TIMEZONE)

    while not client.is_closed():
        count, response = await fetch_player_count()
        now = datetime.now(tz).strftime("%Y-%m-%d %H:%M:%S")

        if count >= 0:
            new_name = f"Players: {count}/{MAX_PLAYERS}"
            try:
                await channel.edit(name=new_name)
                print(f"[{now}] Updated channel name → {new_name}")
            except Exception as e:
                print(f"[{now}] Failed to update channel: {e}")
        else:
            print(f"[{now}] {response}")

        await asyncio.sleep(120)  # Update every 120s

@client.event
async def on_ready():
    print(f"✅ Logged in as {client.user}")

# Run background task
client.loop.create_task(update_status())

if TOKEN:
    client.run(TOKEN)
else:
    raise ValueError("⚠️ DISCORD_TOKEN not found. Did you set it in .env?")
