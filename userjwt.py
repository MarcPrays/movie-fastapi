import jwt

def create_token(data: dict):
    token: str = jwt.encode(data, "secret", algorithm="HS256")
    return token


def verificate_token(token: str):
    verificado: dict = jwt.decode(token, "secret", algorithms=["HS256"])
    return verificado