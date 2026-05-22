"""
JARVIS Database Setup Script.
"""

import asyncio
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from jarvis.models.database import init_db, close_db
from jarvis.utils.crypto import hash_password


async def setup():
    """Initialize the database and create default user."""
    print("Initializing JARVIS database...")

    await init_db()
    print("✅ Database tables created")

    # Create default user
    from jarvis.models.database import get_session
    from jarvis.models.user import User
    from sqlalchemy import select

    async with get_session() as session:
        # Check if default user exists
        stmt = select(User).where(User.username == "admin")
        result = await session.execute(stmt)
        user = result.scalar_one_or_none()

        if not user:
            user = User(
                username="admin",
                email="admin@jarvis.local",
                password_hash=hash_password("jarvis"),
                preferences={"theme": "dark", "voice": "en-US-GuyNeural"},
            )
            session.add(user)
            print("✅ Default user created (admin/jarvis)")
        else:
            print("ℹ️  Default user already exists")

    await close_db()
    print("✅ Database setup complete!")


if __name__ == "__main__":
    asyncio.run(setup())
