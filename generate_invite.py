"""Generate invite codes for new users.

Usage:
    python generate_invite.py          # generate 1 code
    python generate_invite.py 5        # generate 5 codes
"""

import sys
import asyncio
from web.database import init_db, create_invite_code


async def main():
    count = int(sys.argv[1]) if len(sys.argv) > 1 else 1
    await init_db()
    print(f"Generating {count} invite code(s):\n")
    for _ in range(count):
        code = await create_invite_code()
        print(f"  {code}")
    print("\nShare these with users to let them sign up.")


if __name__ == "__main__":
    asyncio.run(main())
