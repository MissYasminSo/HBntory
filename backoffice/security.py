from pwdlib import PasswordHash

password_hash = PasswordHash.recommended()

def get_hashed_password(plain_password):
    return password_hash.hash(plain_password)

def verify_password(plain_password, hashed_password):
    password_hash.verify(plain_password, hashed_password)
