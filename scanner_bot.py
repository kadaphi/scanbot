import os
from telethon import TelegramClient, events
from telethon.tl.functions.contacts import ResolveUsernameRequest
from telethon.tl.functions.messages import GetDialogsRequest
from telethon.tl.types import InputPeerEmpty, InputPeerUser, InputPeerChannel
from dotenv import load_dotenv

# Load API credentials from .env
load_dotenv()
api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
bot_token = os.getenv("BOT_TOKEN")

# Initialize Telethon client
client = TelegramClient('scanner_session', api_id, api_hash).start(bot_token=bot_token)

def get_user_groups(target):
    """Fetch all groups a user is in (by username or user ID)."""
    try:
        # Resolve username/user_id to peer
        if isinstance(target, str) and target.startswith("@"):
            user = client(ResolveUsernameRequest(target[1:]))
            target_id = user.users[0].id
        else:
            target_id = int(target)

        # Get all dialogs (chats/groups) the client is in
        dialogs = client(GetDialogsRequest(
            offset_date=None,
            offset_id=0,
            offset_peer=InputPeerEmpty(),
            limit=500,
            hash=0
        ))

        groups = []
        for dialog in dialogs.chats:
            if hasattr(dialog, 'id'):
                try:
                    # Check if target is in the group
                    member = client.get_participants(dialog, aggressive=True, filter=lambda p: p.id == target_id)
                    if member:
                        groups.append(f"• {dialog.title} (ID: {dialog.id})")
                except:
                    continue

        return groups if groups else ["No groups found or user is private."]

    except Exception as e:
        return [f"Error: {str(e)}"]

# Bot command handler
@client.on(events.NewMessage(pattern='/start'))
async def start(event):
    await event.reply("Send me a Telegram username (e.g., @user) or user ID to scan their groups.")

@client.on(events.NewMessage)
async def scan(event):
    target = event.raw_text.strip()
    if not target:
        return

    await event.reply(f"Scanning groups for `{target}`...")
    groups = get_user_groups(target)
    await event.reply("\n".join(groups))

if __name__ == "__main__":
    print("Bot running...")
    client.run_until_disconnected()
