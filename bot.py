from discord.ext import commands, tasks
import discord
import json
import os

intents = discord.Intents.default()
intents.message_content = True
intents.voice_states = True
intents.messages = True
intents.guilds = True

bot = commands.Bot(command_prefix="!", intents=intents)

CHANNEL_ID = 1363550663879033068  # voice channel
LEADERBOARD_CHANNEL_ID = 1363146885363405062  # text channel

MESSAGE_ID = None
DATA_FILE = "data.json"

# 📄 ensure data file exists
if not os.path.exists(DATA_FILE):
    with open(DATA_FILE, "w") as f:
        json.dump({}, f)

def load_data():
    with open(DATA_FILE, "r") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w") as f:
        json.dump(data, f)

# 🏆 leaderboard builder
async def get_leaderboard():
    data = load_data()
    sorted_users = sorted(data.items(), key=lambda x: x[1], reverse=True)

    msg = "**💀 Dead Joke Leaderboard 💀**\n\n"
    medals = ["🥇", "🥈", "🥉"]

    for i, (user_id, count) in enumerate(sorted_users[:10], start=1):
        try:
            user = await bot.fetch_user(int(user_id))
            medal = medals[i-1] if i <= 3 else f"{i}."
            msg += f"{medal} {user.name} - {count}\n"
        except:
            msg += f"{i}. Unknown User - {count}\n"

    return msg

# 🔁 auto refresh
@tasks.loop(seconds=10)
async def update_leaderboard():
    global MESSAGE_ID

    channel = bot.get_channel(LEADERBOARD_CHANNEL_ID)
    if channel is None:
        return

    leaderboard_text = await get_leaderboard()

    if MESSAGE_ID is None:
        message = await channel.send(leaderboard_text)
        MESSAGE_ID = message.id
    else:
        try:
            message = await channel.fetch_message(MESSAGE_ID)
            await message.edit(content=leaderboard_text)
        except:
            message = await channel.send(leaderboard_text)
            MESSAGE_ID = message.id

@bot.event
async def on_ready():
    print(f"Logged in as {bot.user}")
    update_leaderboard.start()

# 🎤 track joins
@bot.event
async def on_voice_state_update(member, before, after):
    if after.channel and after.channel.id == CHANNEL_ID:
        data = load_data()
        user_id = str(member.id)

        data[user_id] = data.get(user_id, 0) + 1
        save_data(data)

# manual command
@bot.command()
async def deadleaderboard(ctx):
    msg = await get_leaderboard()
    await ctx.send(msg)

bot.run(os.getenv("TOKEN"))
