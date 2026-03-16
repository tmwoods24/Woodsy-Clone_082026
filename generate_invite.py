"""Generate a demo invite code tied to a specific email address.

Usage:
    python generate_invite.py user@example.com
"""

import sys
import asyncio
from web.database import init_db, create_demo_invite


async def main():
    if len(sys.argv) != 2:
        print("Usage: python generate_invite.py <email>")
        sys.exit(1)

    email = sys.argv[1].strip().lower()
    await init_db()
    code = await create_demo_invite(email)
    print(f"\nDemo invite generated for {email}")
    print(f"Code: {code}\n")
    print("Send this code to the user. It is single-use and only valid for their email address.")


if __name__ == "__main__":
    asyncio.run(main())
