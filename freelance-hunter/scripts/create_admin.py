import asyncio
import getpass

from app.core.security import Role, hash_password
from app.database.models import User, UserSettings
from app.database.session import AsyncSessionLocal


async def main() -> None:
    email = input("Admin email: ").strip().lower()
    password = getpass.getpass("Admin password: ")
    async with AsyncSessionLocal() as session:
        user = User(email=email, hashed_password=hash_password(password), role=Role.ADMIN.value)
        session.add(user)
        await session.flush()
        session.add(UserSettings(user_id=user.id))
        await session.commit()
        print(f"Created admin {email}")


if __name__ == "__main__":
    asyncio.run(main())

