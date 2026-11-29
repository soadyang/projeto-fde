def allowed(user: dict, sector_slug: str) -> bool:
    if user["role"] == "admin":
        return False
    return user.get("sector_slug") == sector_slug
