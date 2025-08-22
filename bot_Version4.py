import discord
from discord.ext import commands
import os
import re

intents = discord.Intents.default()
intents.members = True

bot = commands.Bot(command_prefix='!', intents=intents)

SIGNUP_FILE = "signups.txt"

def load_signups():
    signups = {}
    if not os.path.exists(SIGNUP_FILE):
        return signups
    with open(SIGNUP_FILE, "r") as f:
        for line in f:
            parts = line.strip().split(",", 1)
            if len(parts) == 2:
                user_id, time = parts
                signups[user_id] = time
    return signups

def save_signups(signups):
    with open(SIGNUP_FILE, "w") as f:
        for user_id, time in signups.items():
            f.write(f"{user_id},{time}\n")

signups = load_signups()

def valid_time(timestr):
    # Accept only HH:30 format
    return bool(re.match(r"^(?:[01]\d|2[0-3]):30$", timestr))

@bot.event
async def on_ready():
    print(f'Logged in as {bot.user}!')

@bot.command()
async def signup(ctx, time: str):
    user_id = str(ctx.author.id)
    if not valid_time(time):
        await ctx.send("Please enter a valid time in the format HH:30 (e.g., 18:30).")
        return
    if user_id in signups:
        await ctx.send(f'{ctx.author.mention}, you have already signed up at {signups[user_id]}!')
    else:
        signups[user_id] = time
        save_signups(signups)
        await ctx.send(f'{ctx.author.mention}, you are signed up for {time}!')

@bot.command()
@commands.has_permissions(administrator=True)
async def list(ctx):
    if not signups:
        await ctx.send('No one has signed up yet.')
    else:
        member_lines = []
        for user_id, time in signups.items():
            member = ctx.guild.get_member(int(user_id))
            name = member.mention if member else f"User ID: {user_id}"
            member_lines.append(f"{name} - {time}")
        await ctx.send('Signed up:\n' + '\n'.join(member_lines))

# Get token from environment variable (for Render)
TOKEN = os.getenv("DISCORD_TOKEN")
if not TOKEN:
    raise Exception("DISCORD_TOKEN environment variable not set!")

bot.run(TOKEN)