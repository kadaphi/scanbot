import os
from telethon import TelegramClient, events
from telethon.tl.functions.contacts import ResolveUsernameRequest
from telethon.tl.functions.messages import GetDialogsRequest
from telethon.tl.types import InputPeerEmpty
from dotenv import load_dotenv

load_dotenv()
api_id = int(os.getenv("API_ID"))
api_hash = os.getenv("API_HASH")
bot_token = os.getenv("BOT_TOKEN")

client = TelegramClient('scanner_session', api_id, api_hash).start(bot_token=bot_token)

async def get_user_groups(target):
    """Fetch all groups a user is in (by username or user ID)."""
    try:
        # Resolve username/user_id to peer
        if isinstance(target, str) and target.startswith("@"):
            user = await client(ResolveUsernameRequest(target[1:]))
            target_id = user.users[0].id
        else:
            try:
                target_id = int(target)  # Try converting to int (user ID)
            except ValueError:
                return ["Error: Invalid username or user ID."]

        # Get all dialogs (chats/groups) the client is in
        dialogs = await client(GetDialogsRequest(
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
                    async for participant in client.iter_participants(dialog, aggressive=True):
                        if participant.id == target_id:
                            groups.append(f"• {dialog.title} (ID: {dialog.id})")
                            break
                except:
                    continue

        return groups if groups else ["No groups found or user is private."]

    except Exception as e:
        return [f"Error: {str(e)}"]

@client.on(events.NewMessage(pattern='/start'))
async def start(event):
    await event.reply("Send me a Telegram username (e.g., @user) or user ID to scan their groups.")

@client.on(events.NewMessage)
async def scan(event):
    target = event.raw_text.strip()
    if not target:
        return

    await event.reply(f"Scanning groups for `{target}`...")
    groups = await get_user_groups(target)  # Await the async function
    await event.reply("\n".join(groups))

if __name__ == "__main__":
    print("Bot running...")
    client.run_until_disconnected()
