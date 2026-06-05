import re

from app.schemas.datatype import RegisterData, RegisterResponse


def check_register_data(data: RegisterData) -> RegisterResponse:
    email = data.email.strip()
    password = data.password.strip()
    repassword = data.repassword.strip() if data.repassword else ""

    if not email:
        return RegisterResponse(success=False, message="邮箱不能为空")

    if not password:
        return RegisterResponse(success=False, message="密码不能为空")

    email_regex = r"^[^\s@]+@[^\s@]+\.[^\s@]+$"
    if not re.match(email_regex, email):
        return RegisterResponse(success=False, message="邮箱格式不正确")

    if not repassword:
        return RegisterResponse(success=False, message="确认密码不能为空")

    if password != repassword:
        return RegisterResponse(success=False, message="两次输入的密码不一致")

    return RegisterResponse(success=True, message="注册信息合法", data=data)
