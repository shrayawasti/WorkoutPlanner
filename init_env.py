"""Create development credentials once per checkout."""
from secrets import token_urlsafe

with open(".env", "x") as env:
    env.write(f"DJANGO_SECRET_KEY={token_urlsafe(48)}\n")
    env.write(f"POSTGRES_PASSWORD={token_urlsafe(32)}\n")
    env.write("DJANGO_DEBUG=1\n")
