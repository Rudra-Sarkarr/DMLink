import os
import sys
import asyncio
import discord
from discord import app_commands
from discord.ext import commands, tasks

# Try loading python-dotenv, or fall back gracefully
try:
    from dotenv import load_dotenv
    load_dotenv()
except ImportError:
    env_path = os.path.join(os.path.dirname(__file__), '.env')
    if os.path.exists(env_path):
        with open(env_path, 'r', encoding='utf-8') as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith('#') and '=' in line:
                    k, v = line.split('=', 1)
                    os.environ.setdefault(k.strip(), v.strip())

def safe_int(val, default=0):
    """Safely converts a string to int, returning default if not a valid digit."""
    if not val:
        return default
    val_str = str(val).strip()
    return int(val_str) if val_str.isdigit() else default

# --- Strict Configuration & Server Lockdown ---
BOT_NAME = "DMLink"
AUTHOR_NAME = "Rudra Sarkar"
AUTHOR_GITHUB = "https://github.com/Rudra-Sarkarr/DMLink"
WATERMARK = "⚡ Powered by DMLink • by Rudra Sarkar"
DM_WATERMARK = "\n\n*— Sent via DMLink Bot*"

WHITELIST_FILE = os.path.join(os.path.dirname(__file__), "wl.txt")
ADMIN_USER_ID = safe_int(os.getenv("ADMIN_USER_ID", "0"))
ALLOWED_GUILD_ID = safe_int(os.getenv("ALLOWED_GUILD_ID", "0"))

# In-Memory Cache for Whitelist
WHITELIST_CACHE = []


def setup_interactive_credentials():
    """Checks credentials in .env and prompts in terminal if missing or placeholder."""
    global ADMIN_USER_ID, ALLOWED_GUILD_ID
    env_file = os.path.join(os.path.dirname(__file__), '.env')

    token = os.getenv("DISCORD_BOT_TOKEN", "").strip()
    guild_str = os.getenv("ALLOWED_GUILD_ID", "").strip()
    admin_str = os.getenv("ADMIN_USER_ID", "").strip()

    is_placeholder_token = not token or token == "your_discord_bot_token_here" or "your_token" in token.lower()
    is_placeholder_guild = not guild_str or guild_str == "your_discord_server_guild_id_here" or not guild_str.isdigit()
    is_placeholder_admin = not admin_str or admin_str == "your_discord_user_id_here" or not admin_str.isdigit()

    needs_prompt = is_placeholder_token or is_placeholder_guild or is_placeholder_admin or not os.path.exists(env_file)

    if needs_prompt:
        print("\n" + "=" * 60)
        print(f"       ⚡ {BOT_NAME} - First-Time Configuration Setup ⚡")
        print(f"       Developed by {AUTHOR_NAME} (@Rudra-Sarkarr)")
        print("=" * 60)
        print("Please enter your configuration details below:\n")

        # 1. Prompt Discord Bot Token
        if is_placeholder_token:
            while True:
                user_token = input("👉 Enter your Discord Bot Token: ").strip()
                if user_token and len(user_token) >= 25:
                    token = user_token
                    break
                print("❌ Invalid token. Please paste a valid Discord Bot Token from Discord Developer Portal.")
        else:
            print(f"✓ Discord Bot Token: {'*' * 12}{token[-4:] if len(token) > 4 else '****'}")

        # 2. Prompt Allowed Guild ID
        if is_placeholder_guild:
            user_guild = input("👉 Enter Allowed Server/Guild ID (or press Enter for 0 / unlocked): ").strip()
            guild_str = user_guild if user_guild.isdigit() else "0"
        else:
            print(f"✓ Allowed Server ID: {guild_str}")

        # 3. Prompt Admin User ID
        if is_placeholder_admin:
            user_admin = input("👉 Enter Bot Owner Discord User ID (for whitelist admin rights): ").strip()
            admin_str = user_admin if user_admin.isdigit() else "0"
        else:
            print(f"✓ Bot Owner User ID: {admin_str}")

        # Write to .env file
        try:
            with open(env_file, 'w', encoding='utf-8') as f:
                f.write("# DISCORD BOT CONFIGURATION\n")
                f.write(f"DISCORD_BOT_TOKEN={token}\n")
                f.write(f"ALLOWED_GUILD_ID={guild_str}\n")
                f.write(f"ADMIN_USER_ID={admin_str}\n")
            print(f"\n💾 Configuration saved to: {env_file}")
        except Exception as e:
            print(f"⚠️ Warning: Could not write to .env file: {e}")

        # Update environment & runtime variables
        os.environ["DISCORD_BOT_TOKEN"] = token
        os.environ["ALLOWED_GUILD_ID"] = guild_str
        os.environ["ADMIN_USER_ID"] = admin_str

        ADMIN_USER_ID = safe_int(admin_str)
        ALLOWED_GUILD_ID = safe_int(guild_str)

        print("✅ Credentials configured successfully!")
        print("=" * 60 + "\n")

    return token


def ensure_whitelist_file():
    if not os.path.exists(WHITELIST_FILE):
        with open(WHITELIST_FILE, "w", encoding="utf-8") as f:
            if ADMIN_USER_ID:
                f.write(str(ADMIN_USER_ID) + "\n")
            else:
                f.write("")


def get_whitelist():
    global WHITELIST_CACHE
    ensure_whitelist_file()
    try:
        with open(WHITELIST_FILE, "r", encoding="utf-8") as f:
            wl = [line.strip() for line in f if line.strip()]
            if ADMIN_USER_ID and str(ADMIN_USER_ID) not in wl:
                wl.append(str(ADMIN_USER_ID))
            WHITELIST_CACHE = wl
            return wl
    except Exception:
        return [str(ADMIN_USER_ID)] if ADMIN_USER_ID else []


def is_whitelisted(user_id):
    uid_str = str(user_id)
    if ADMIN_USER_ID and (user_id == ADMIN_USER_ID or uid_str == str(ADMIN_USER_ID)):
        return True
    wl = WHITELIST_CACHE if WHITELIST_CACHE else get_whitelist()
    return uid_str in wl


def add_to_whitelist(user_id):
    wl = get_whitelist()
    uid_str = str(user_id)
    if uid_str not in wl:
        wl.append(uid_str)
        with open(WHITELIST_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(wl) + "\n")
        get_whitelist()
        return True
    return False


def remove_from_whitelist(user_id):
    wl = get_whitelist()
    uid_str = str(user_id)
    if uid_str in wl:
        wl.remove(uid_str)
        with open(WHITELIST_FILE, "w", encoding="utf-8") as f:
            f.write("\n".join(wl) + "\n")
        get_whitelist()
        return True
    return False


def is_allowed_server(guild):
    if not guild:
        return False
    if ALLOWED_GUILD_ID == 0:
        return True
    return guild.id == ALLOWED_GUILD_ID


def send_unauthorized_embed():
    embed = discord.Embed(
        title=f"🔒 {BOT_NAME} Access Restricted",
        description=(
            "`❌` **You are not authorized to use this bot.**\n\n"
            f"**{BOT_NAME}** is running in **Private Whitelist Mode**. Contact the administrator for access."
        ),
        color=discord.Color.red()
    )
    embed.set_footer(text=WATERMARK)
    return embed


def send_wrong_server_embed():
    embed = discord.Embed(
        title=f"⛔ {BOT_NAME} Server Locked",
        description=f"`❌` **{BOT_NAME} is locked to Server ID `{ALLOWED_GUILD_ID}`.**",
        color=discord.Color.red()
    )
    embed.set_footer(text=WATERMARK)
    return embed


def format_author_footer(embed, author):
    avatar_url = author.avatar.url if getattr(author, 'avatar', None) else author.default_avatar.url
    embed.set_thumbnail(url=avatar_url)
    embed.set_footer(text=f"{WATERMARK} • Req: {author.name}", icon_url=avatar_url)
    return embed


# --- Presence Auto-Refresh Loop ---
@tasks.loop(seconds=10)
async def auto_refresh_loop():
    try:
        get_whitelist()
        latency = round(bot.latency * 1000) if bot.latency else 0
        loop_cnt = auto_refresh_loop.current_loop
        statuses = [
            f"⚡ {BOT_NAME} by {AUTHOR_NAME} | {latency}ms",
            f"✉️ {BOT_NAME} | Direct Messages (/help)",
            f"🔒 Whitelist: {len(WHITELIST_CACHE)} authorized",
            f"🛡️ Server ID: {ALLOWED_GUILD_ID}"
        ]
        status_name = statuses[loop_cnt % len(statuses)]
        await bot.change_presence(activity=discord.Activity(type=discord.ActivityType.watching, name=status_name))
    except Exception as e:
        print(f"Error in presence auto refresh loop: {e}")


@auto_refresh_loop.before_loop
async def before_auto_refresh():
    await bot.wait_until_ready()


# --- Discord Bot Client Setup ---
intents = discord.Intents.all()
bot = commands.Bot(command_prefix="/", intents=intents)


@bot.event
async def on_ready():
    print("==================================================")
    print(f"🚀 {BOT_NAME} Discord Bot Online!")
    print(f"👑 Created by: {AUTHOR_NAME} (@Rudra-Sarkarr)")
    print(f"🔒 Locked to Server ID: {ALLOWED_GUILD_ID if ALLOWED_GUILD_ID else 'All Servers (Unlocked)'}")
    print(f"🛡️ Admin User ID: {ADMIN_USER_ID if ADMIN_USER_ID else 'None set'}")
    print(f"🤖 Bot User: {bot.user} (ID: {bot.user.id})")
    print(f"👥 Initial Whitelisted Users: {len(get_whitelist())}")
    print("==================================================")

    # 1. Sync global slash commands
    try:
        synced = await bot.tree.sync()
        print(f"✅ Synced {len(synced)} Slash Commands globally!")
    except Exception as err:
        print(f"Note on Global Sync: {err}")

    # 2. Sync to specific guild if configured and accessible
    if ALLOWED_GUILD_ID:
        try:
            guild_obj = discord.Object(id=ALLOWED_GUILD_ID)
            bot.tree.copy_global_to(guild=guild_obj)
            synced_guild = await bot.tree.sync(guild=guild_obj)
            print(f"⚡ Synced {len(synced_guild)} Slash Commands directly to Guild {ALLOWED_GUILD_ID}!")
        except Exception:
            pass

    if not auto_refresh_loop.is_running():
        auto_refresh_loop.start()


# ==============================================================================
# SLASH COMMANDS
# ==============================================================================

@bot.tree.command(name="ping", description=f"Displays {BOT_NAME} latency")
async def ping_slash(interaction: discord.Interaction):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if not is_whitelisted(interaction.user.id):
        await interaction.response.send_message(embed=send_unauthorized_embed(), ephemeral=True)
        return
    latency = round(bot.latency * 1000)
    embed = discord.Embed(
        title=f"⚡ {BOT_NAME} Latency",
        description=f"`🤖` **{BOT_NAME}** latency is **`{latency}ms`**.",
        color=discord.Color(0x17004e)
    )
    embed.set_footer(text=WATERMARK)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="help", description=f"Learn how to use {BOT_NAME}")
async def help_slash(interaction: discord.Interaction):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if not is_whitelisted(interaction.user.id):
        await interaction.response.send_message(embed=send_unauthorized_embed(), ephemeral=True)
        return

    embed = discord.Embed(
        title=f"ℹ️ {BOT_NAME} Help & Commands",
        description=(
            f"Welcome to **{BOT_NAME}** — Direct Messaging, Mass Broadcast & Whitelist Management bot.\n\n"
            "**✉️ DM & Broadcast Commands:**\n"
            "🔹 `/dm @user <message>` — Send a direct message to a specific member\n"
            "🔹 `/dmall <cooldown> <target> <message>` — Broadcast DM to server members (`all`, `on`, `off`)\n\n"
            "**🔒 Whitelist Management:**\n"
            "🔹 `/wl @user` — Add member to bot whitelist (Admin only)\n"
            "🔹 `/unwl @user` — Remove member from bot whitelist (Admin only)\n\n"
            "**⚡ Utility Commands:**\n"
            "🔹 `/ping` — Check bot latency\n"
            "🔹 `/cmd` — Display interactive commands panel\n"
            "🔹 `/help` — Show this help menu\n"
            "🔹 `/servers` — View servers where bot is present\n"
            "🔹 `/get <server_id>` — Generate instant invite for a server"
        ),
        color=discord.Color.gold()
    )
    embed.set_footer(text=WATERMARK)
    await interaction.response.send_message(embed=embed, ephemeral=True)


@bot.tree.command(name="cmd", description=f"Display {BOT_NAME} full commands panel")
async def cmd_slash(interaction: discord.Interaction):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if not is_whitelisted(interaction.user.id):
        await interaction.response.send_message(embed=send_unauthorized_embed(), ephemeral=True)
        return

    embed = discord.Embed(
        title=f"📋 {BOT_NAME} Commands Panel",
        description=(
            "**✉️ DM & Management Commands:**\n"
            "1. `/ping` → Displays bot latency\n"
            "2. `/dm @user <message>` → Send a DM to a member\n"
            "3. `/dmall <cooldown> <all/on/off> <message>` → Broadcast DM to server members\n"
            "4. `/servers` → Show servers list where bot is present\n"
            "5. `/get <server_id>` → Get server invite link\n"
            "6. `/wl @user` / `/unwl @user` → Whitelist manager\n"
            "7. `/help` → Show detailed command guide"
        ),
        color=discord.Color(0x17004e)
    )
    embed.set_footer(text=WATERMARK)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="wl", description="Whitelist a user")
@app_commands.describe(user="Select/Mention the Discord User to whitelist")
async def wl_slash(interaction: discord.Interaction, user: discord.User):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if ADMIN_USER_ID and interaction.user.id != ADMIN_USER_ID:
        embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description="`❌` **Only the bot owner can use this command.**", color=discord.Color(0x17004e))
        embed.set_footer(text=WATERMARK)
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    added = add_to_whitelist(user.id)
    msg = f"`✅` **User {user.mention} (`{user.id}`) has been added to the whitelist.**" if added else f"`✅` **User {user.mention} (`{user.id}`) is already whitelisted.**"
    embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description=msg, color=discord.Color(0x17004e))
    embed.set_footer(text=WATERMARK)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="unwl", description="Remove a user from whitelist")
@app_commands.describe(user="Select/Mention the Discord User to remove from whitelist")
async def unwl_slash(interaction: discord.Interaction, user: discord.User):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if ADMIN_USER_ID and interaction.user.id != ADMIN_USER_ID:
        embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description="`❌` **Only the bot owner can use this command.**", color=discord.Color(0x17004e))
        embed.set_footer(text=WATERMARK)
        await interaction.response.send_message(embed=embed, ephemeral=True)
        return

    removed = remove_from_whitelist(user.id)
    msg = f"`✅` **User {user.mention} (`{user.id}`) removed from whitelist.**" if removed else f"`❌` **User {user.mention} is not in whitelist.**"
    embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description=msg, color=discord.Color(0x17004e))
    embed.set_footer(text=WATERMARK)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="dm", description="Send a direct message to a member")
@app_commands.describe(user="Select/Mention the target user", message="The message to send")
async def dm_slash(interaction: discord.Interaction, user: discord.User, message: str):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if not is_whitelisted(interaction.user.id):
        await interaction.response.send_message(embed=send_unauthorized_embed(), ephemeral=True)
        return

    # Defer response immediately to prevent Discord interaction timeout
    await interaction.response.defer()

    try:
        final_message = f"{message}{DM_WATERMARK}"
        await user.send(final_message)
        embed = discord.Embed(
            title=f"✉️ {BOT_NAME} Direct Message",
            description=f"`✅` Message sent to {user.mention} (`{user.name}`)!\n\n**Message**:\n*{message}*",
            color=discord.Color(0x17004e)
        )
        embed.set_footer(text=WATERMARK)
        await interaction.followup.send(embed=embed)
    except discord.Forbidden:
        await interaction.followup.send(f"❌ Cannot DM {user.mention}. User may have DMs disabled or blocked the bot.", ephemeral=True)
    except Exception as e:
        await interaction.followup.send(f"❌ Error sending DM: {e}", ephemeral=True)


@bot.tree.command(name="dmall", description="Broadcast a DM message to server members")
@app_commands.describe(cooldown="Delay in seconds (0 to 3)", target="Filter: all, on, or off", message="The message to broadcast")
@app_commands.choices(target=[
    app_commands.Choice(name="All Members (all)", value="all"),
    app_commands.Choice(name="Online Only (on)", value="on"),
    app_commands.Choice(name="Offline Only (off)", value="off")
])
async def dmall_slash(interaction: discord.Interaction, cooldown: int, target: app_commands.Choice[str], message: str):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if not is_whitelisted(interaction.user.id):
        await interaction.response.send_message(embed=send_unauthorized_embed(), ephemeral=True)
        return

    if cooldown < 0 or cooldown > 3:
        await interaction.response.send_message("❌ Cooldown must be between 0 and 3 seconds.", ephemeral=True)
        return

    # Defer response immediately for long-running broadcast
    await interaction.response.defer()

    target_val = target.value
    if target_val == 'all':
        members = interaction.guild.members
    elif target_val == 'off':
        members = [m for m in interaction.guild.members if m.status == discord.Status.offline and not m.bot]
    elif target_val == 'on':
        members = [m for m in interaction.guild.members if m.status in [discord.Status.online, discord.Status.dnd, discord.Status.idle] and not m.bot]

    final_message = f"{message}{DM_WATERMARK}"
    success_count, failure_count = 0, 0
    for member in members:
        if not member.bot:
            try:
                await member.send(final_message)
                success_count += 1
                await asyncio.sleep(cooldown)
            except Exception:
                failure_count += 1

    embed = discord.Embed(
        title=f"📢 {BOT_NAME} DM Broadcast Finished",
        description=f"`✅` **Broadcast Complete!**\n\n• Successfully sent: `{success_count}` users\n• Failures (DMs closed): `{failure_count}` users",
        color=discord.Color(0x17004e)
    )
    embed.set_footer(text=WATERMARK)
    await interaction.followup.send(embed=embed)


@bot.tree.command(name="servers", description="Show list of servers where the bot is present")
async def servers_slash(interaction: discord.Interaction):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if not is_whitelisted(interaction.user.id):
        await interaction.response.send_message(embed=send_unauthorized_embed(), ephemeral=True)
        return
    guilds_info = [{'name': g.name, 'id': g.id, 'members_count': len(g.members)} for g in bot.guilds]
    guilds_info.sort(key=lambda x: x['members_count'], reverse=True)
    embed = discord.Embed(title=f"🌐 {BOT_NAME} Server List", description="Servers where bot is present:", color=discord.Color(0x17004e))
    for info in guilds_info:
        embed.add_field(name=f"- {info['name']} (ID: {info['id']})", value=f" - Members: {info['members_count']}", inline=False)
    embed.set_footer(text=WATERMARK)
    await interaction.response.send_message(embed=embed)


@bot.tree.command(name="get", description="Get an invite link to a server")
@app_commands.describe(server_id="The Server ID to get invite link for")
async def get_slash(interaction: discord.Interaction, server_id: str):
    if not is_allowed_server(interaction.guild):
        await interaction.response.send_message(embed=send_wrong_server_embed(), ephemeral=True)
        return
    if not is_whitelisted(interaction.user.id):
        await interaction.response.send_message(embed=send_unauthorized_embed(), ephemeral=True)
        return

    await interaction.response.defer()

    try:
        sid = int(server_id)
        server = bot.get_guild(sid)
        if server is None:
            await interaction.followup.send(f"❌ Server with ID `{sid}` not found.", ephemeral=True)
            return
        text_channel = next((c for c in server.text_channels if c.permissions_for(server.me).create_instant_invite), None) or server.text_channels[0]
        invite = await text_channel.create_invite(max_uses=1, unique=True)
        embed = discord.Embed(title=f"🔗 {BOT_NAME} Server Invite Manager", description=f"`✅` **Invitation for server `{server_id}`:**\n{invite.url}", color=discord.Color(0x17004e))
        embed.set_footer(text=WATERMARK)
        await interaction.followup.send(embed=embed)
    except Exception as e:
        await interaction.followup.send(f"❌ Error: {e}", ephemeral=True)


# ==============================================================================
# PREFIX COMMANDS (Prefix: /)
# ==============================================================================

@bot.command(name='wl')
async def whitelist_cmd(ctx, user: discord.User):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if ADMIN_USER_ID and ctx.author.id != ADMIN_USER_ID:
        embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description="`❌` **Only the bot owner can use this command.**", color=discord.Color(0x17004e))
        await ctx.send(embed=format_author_footer(embed, ctx.author))
        return
    added = add_to_whitelist(user.id)
    msg = f"`✅` **User {user.mention} (`{user.id}`) added to whitelist.**" if added else f"`✅` **User {user.mention} is already whitelisted.**"
    embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description=msg, color=discord.Color(0x17004e))
    await ctx.send(embed=format_author_footer(embed, ctx.author))


@bot.command(name='unwl')
async def unwhitelist_cmd(ctx, user: discord.User):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if ADMIN_USER_ID and ctx.author.id != ADMIN_USER_ID:
        embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description="`❌` **Only the bot owner can use this command.**", color=discord.Color(0x17004e))
        await ctx.send(embed=format_author_footer(embed, ctx.author))
        return
    removed = remove_from_whitelist(user.id)
    msg = f"`✅` **User {user.mention} (`{user.id}`) removed from whitelist.**" if removed else f"`❌` **User {user.mention} is not in whitelist.**"
    embed = discord.Embed(title=f"🛡️ {BOT_NAME} WL Manager", description=msg, color=discord.Color(0x17004e))
    await ctx.send(embed=format_author_footer(embed, ctx.author))


@bot.command(name='cmd')
async def command_panel(ctx):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if not is_whitelisted(ctx.author.id):
        await ctx.send(embed=send_unauthorized_embed())
        return
    embed = discord.Embed(
        title=f"📋 {BOT_NAME} Commands Panel (Server Locked)",
        description=(
            "**✉️ DM & Management Commands:**\n"
            "1. `/ping` → Displays bot latency\n"
            "2. `/dm @user <message>` → Send a DM to a member by selecting/@mentioning\n"
            "3. `/dmall <cooldown> <all/on/off> <message>` → Send DM to server members\n"
            "4. `/servers` → Show servers list where bot is present\n"
            "5. `/get <server_id>` → Get server invite link\n"
            "6. `/wl @user` / `/unwl @user` → Whitelist manager\n"
            "7. `/help` → Show detailed command guide"
        ),
        color=discord.Color(0x17004e)
    )
    await ctx.send(embed=format_author_footer(embed, ctx.author))


@bot.command(name='ping')
async def ping_cmd(ctx):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if not is_whitelisted(ctx.author.id):
        await ctx.send(embed=send_unauthorized_embed())
        return
    latency = round(bot.latency * 1000)
    embed = discord.Embed(title=f"⚡ {BOT_NAME} Latency", description=f"`🤖` **{BOT_NAME}** latency is **`{latency}ms`**.", color=discord.Color(0x17004e))
    await ctx.send(embed=format_author_footer(embed, ctx.author))


@bot.command(name='dm')
async def send_dm_cmd(ctx, user: discord.User, *, message: str):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if not is_whitelisted(ctx.author.id):
        await ctx.send(embed=send_unauthorized_embed())
        return
    try:
        final_message = f"{message}{DM_WATERMARK}"
        await user.send(final_message)
        embed = discord.Embed(title=f"✉️ {BOT_NAME} Direct Message", description=f"`✅` Message sent to {user.mention} (`{user.name}`)!\n\n**Message**:\n*{message}*", color=discord.Color(0x17004e))
        await ctx.send(embed=format_author_footer(embed, ctx.author))
    except discord.Forbidden:
        await ctx.send(f"❌ Cannot DM {user.mention}. DMs may be closed or blocked.")
    except Exception as e:
        await ctx.send(f"❌ Error: {e}")


@bot.command(name='dmall')
async def send_dm_all_cmd(ctx, cooldown: int, target: str, *, message_content: str):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if not is_whitelisted(ctx.author.id):
        await ctx.send(embed=send_unauthorized_embed())
        return

    if cooldown < 0 or cooldown > 3:
        embed = discord.Embed(title=f"📢 {BOT_NAME} DMall", description="`❌` **Cooldown must be between `0` and `3` seconds.**", color=discord.Color(0x17004e))
        await ctx.send(embed=format_author_footer(embed, ctx.author))
        return

    target = target.lower()
    if target not in ['all', 'off', 'on']:
        embed = discord.Embed(title=f"📢 {BOT_NAME} DMall", description="`❌` **Target must be `all`, `off` or `on`.**", color=discord.Color(0x17004e))
        await ctx.send(embed=format_author_footer(embed, ctx.author))
        return

    if target == 'all':
        members = ctx.guild.members
    elif target == 'off':
        members = [m for m in ctx.guild.members if m.status == discord.Status.offline and not m.bot]
    elif target == 'on':
        members = [m for m in ctx.guild.members if m.status in [discord.Status.online, discord.Status.dnd, discord.Status.idle] and not m.bot]

    final_message = f"{message_content}{DM_WATERMARK}"
    success_count, failure_count = 0, 0
    for member in members:
        if not member.bot:
            try:
                await member.send(final_message)
                success_count += 1
                await asyncio.sleep(cooldown)
            except Exception:
                failure_count += 1

    embed = discord.Embed(
        title=f"📢 {BOT_NAME} DM Broadcast Finished",
        description=f"`✅` **Broadcast Complete!**\n\n• Successfully sent: `{success_count}` users\n• Failures (DMs closed): `{failure_count}` users",
        color=discord.Color(0x17004e)
    )
    await ctx.send(embed=format_author_footer(embed, ctx.author))


@bot.command(name='servers')
async def show_servers_cmd(ctx):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if not is_whitelisted(ctx.author.id):
        await ctx.send(embed=send_unauthorized_embed())
        return

    guilds_info = [{'name': g.name, 'id': g.id, 'members_count': len(g.members)} for g in bot.guilds]
    guilds_info.sort(key=lambda x: x['members_count'], reverse=True)
    embed = discord.Embed(title=f"🌐 {BOT_NAME} Servers List", description="Servers where bot is present:", color=discord.Color(0x17004e))
    for info in guilds_info:
        embed.add_field(name=f"- {info['name']} (ID: {info['id']})", value=f" - Members: {info['members_count']}", inline=False)
    await ctx.send(embed=format_author_footer(embed, ctx.author))


@bot.command(name='get')
async def get_server_invite_cmd(ctx, server_id: int):
    if not is_allowed_server(ctx.guild):
        await ctx.send(embed=send_wrong_server_embed())
        return
    if not is_whitelisted(ctx.author.id):
        await ctx.send(embed=send_unauthorized_embed())
        return

    server = bot.get_guild(server_id)
    if server is None:
        embed = discord.Embed(title=f"🔗 {BOT_NAME} Server Invite Manager", description=f"`❌` Server `{server_id}` not found.", color=discord.Color(0x17004e))
        await ctx.send(embed=format_author_footer(embed, ctx.author))
        return

    try:
        text_channel = next((c for c in server.text_channels if c.permissions_for(server.me).create_instant_invite), None) or server.text_channels[0]
        invite = await text_channel.create_invite(max_uses=1, unique=True)
        embed = discord.Embed(title=f"🔗 {BOT_NAME} Server Invite Manager", description=f"`✅` **Invitation for server `{server_id}`:**\n{invite.url}", color=discord.Color(0x17004e))
    except Exception as e:
        embed = discord.Embed(title=f"🔗 {BOT_NAME} Server Invite Manager", description=f"`❌` Unable to create invite: {e}", color=discord.Color(0x17004e))

    await ctx.send(embed=format_author_footer(embed, ctx.author))


# --- On Message Listener for Prefix Commands & Guild Check ---
@bot.event
async def on_message(message: discord.Message):
    if message.author.bot:
        return

    content = message.content.strip()

    # Process commands starting with '/'
    if content.startswith('/'):
        if not is_allowed_server(message.guild):
            await message.channel.send(embed=send_wrong_server_embed())
            return
        await bot.process_commands(message)
        return


if __name__ == "__main__":
    # Check credentials and prompt in terminal if .env is missing or incomplete
    token = setup_interactive_credentials()

    if token:
        try:
            bot.run(token)
        except discord.LoginFailure:
            print("\n❌ Login Failed: The Discord Bot Token provided is invalid.")
            print("👉 Please check your token in .env or run the bot again to update it.\n")
        except Exception as e:
            print(f"\n❌ Error starting bot: {e}\n")
    else:
        print("❌ No token provided. Exiting.")
