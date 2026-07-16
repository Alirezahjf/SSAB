"""Auth Service"""
class AuthService:
    def authenticate(self, username: str, password: str) -> bool:
        from config import Config
        return username == Config.SECURITY.ADMIN_USERNAME and password == Config.SECURITY.ADMIN_PASSWORD
