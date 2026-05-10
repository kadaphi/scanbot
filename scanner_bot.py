import os
from telethon import TelegramClient, events
from telethon.tl.functions.contacts import ResolveUsernameRequest
from dotenv import load_dotenv

load_dotenv()
api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")

# Initialize client (USER MODE ONLY - no bot token)
client = TelegramClient(
    'scanner_session',
    api_id,
    api_hash,
    device_model="GroupScanner",
    system_version="4.16.30"
)

async def get_user_groups(target):
    """Fetch all groups a user is in (by username or user ID)."""
    try:
        # Resolve username/user_id to peer
        if isinstance(target, str) and target.startswith("@"):
            user = await client(ResolveUsernameRequest(target[1:]))
            target_id = user.users[0].id
        else:
            try:
                target_id = int(target)
            except ValueError:
                return ["Error: Invalid username or user ID."]

        # Get all groups the user is in
        groups = []
        async for dialog in client.iter_dialogs():
            if dialog.is_group or dialog.is_channel:
                try:
                    # Check if target is in the group
                    async for participant in client.iter_participants(dialog.id):
                        if participant.id == target_id:
                            groups.append(f"• {dialog.name} (ID: {dialog.id})")
                            break
                except:
                    continue

        return groups if groups else ["No groups found or user is private."]

    except Exception as e:
        return [f"Error: {str(e)}"]

@client.on(events.NewMessage(pattern='/scan (.+)'))
async def scan(event):
    target = event.pattern_match.group(1).strip()
    await event.reply(f"Scanning groups for `{target}`...")
    groups = await get_user_groups(target)
    await event.reply("\n".join(groups))

@client.on(events.NewMessage(pattern='/start'))
async def start(event):
    await event.reply("Send /scan @username or /scan user_id to scan groups")

if __name__ == "__main__":
    print("Running in USER MODE (no bot restrictions)...")
    client.start(password=lambda: input("Enter 2FA password (if enabled): "))
    client.run_until_disconnected()
