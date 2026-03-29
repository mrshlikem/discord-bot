from discord.ext import commands
import discord
import json
import os

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.messages = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

CHANNEL_ID = 1363550663879033068  # replace with your voice channel ID

def load_data():
    try:
        with open("data.json", "r") as f:
            return json.load(f)
    except:
        return {}

def save_data(data):
    with open("data.json", "w") as f:
        json.dump(data, f)

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")

@bot.event
async def on_voice_state_update(member, before, after):
    if after.channel and after.channel.id == CHANNEL_ID:
        data = load_data()
        user_id = str(member.id)

        data[user_id] = data.get(user_id, 0) + 1
        save_data(data)

@bot.command()
async def deadleaderboard(ctx):
    data = load_data()
    sorted_users = sorted(data.items(), key=lambda x: x[1], reverse=True)

    msg = "**💀 Dead Joke Leaderboard 💀**\n"
    for i, (user_id, count) in enumerate(sorted_users[:10], start=1):
        user = await bot.fetch_user(int(user_id))
        msg += f"{i}. {user.name} - {count}\n"

    await ctx.send(msg)

# SAFE: token is loaded from environment variable
bot.run(os.getenv("TOKEN"))