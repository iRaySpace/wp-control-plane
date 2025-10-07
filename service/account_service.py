import asyncio


_USERS = {
    "ivan@example.com": "password"
}


class AccountService:
    async def auth(self, email: str, password: str):
        await asyncio.sleep(3) # Simulate logging in via API
        existing_password = _USERS.get(email, None)
        if not existing_password or password != existing_password:
            return {"status": 401, "message": "User credentials is not valid. Please try again"}
        return {"token": email}
