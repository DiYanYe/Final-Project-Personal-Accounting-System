"""账户管理：将 users.csv 的读写操作封装在 Account 类中。"""
import os


class Account:
    def __init__(self, base_dir: str | None = None):
        '''检查并创建必要的目录和文件结构'''
        if base_dir is None:
            base_dir = os.path.dirname(__file__)
        self.data_dir = os.path.join(base_dir, "data")
        self.system_dir = os.path.join(self.data_dir, "system")
        os.makedirs(self.system_dir, exist_ok=True)
        self.users_file = os.path.join(self.system_dir, "users.csv")
        if not os.path.exists(self.users_file):
            open(self.users_file, "w", encoding="utf-8").close()

    def load_users(self) -> list:
        '''读取已注册的用户'''
        with open(self.users_file, "r", encoding="utf-8") as f:
            return f.read().splitlines()

    def register_user(self, username: str, password: str) -> bool:
        '''用户注册'''
        # 用户名和密码不能为空或为字符串 '0'
        if username is None or password is None:
            return False
        if str(username).strip() == "" or str(password).strip() == "":
            return False
        if str(username) == "0" or str(password) == "0":
            return False

        # 写入主 users.csv
        with open(self.users_file, "a", encoding="utf-8") as f:
            f.write(f"{username},{password}\n")

        # 注册成功后，在 data/UsersFile 下为该用户创建单独的 csv 文件
        users_dir = os.path.join(self.data_dir, "UsersFile")
        os.makedirs(users_dir, exist_ok=True)
        user_file = os.path.join(users_dir, f"{username}.csv")
        if not os.path.exists(user_file):
            open(user_file, "w", encoding="utf-8").close()

        return True

    def is_user_exists(self, username: str) -> bool:
        '''判断用户名是否已经被注册'''
        users = self.load_users()
        for user in users:
            parts = user.split(",")
            if parts and parts[0] == username:
                return True
        return False

    def login_user(self, username: str, password: str) -> bool:
        '''判断用户名和密码是否正确，正确则返回True'''
        users = self.load_users()
        for user in users:
            parts = user.split(",")
            if len(parts) >= 2 and parts[0] == username and parts[1] == password:
                return True
        return False
