import secrets
print("SECRET_KEY=" + secrets.token_urlsafe(48))
print("HASH_SALT=" + secrets.token_urlsafe(48))
