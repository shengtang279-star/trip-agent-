import type { LoginData } from '@/types/index'
import { message } from 'antd'
export const checkRegisterData = (registerData: LoginData): boolean => {
    
    const email: string = registerData.email.trim()
    const password: string = registerData.password.trim()
    const repassword: string | undefined = registerData.repassword?.trim()

    // 基础校验：邮箱和密码不能为空，且如果有确认密码则必须与密码一致
    if (!email) {
    message.error('请完整填写邮箱地址')
    return false
    }

    if (!password) {
    message.error('请完整填写密码')
    return false
    }

    if (password.length < 6) {
    message.error('密码长度至少 6 位')
    return false
    }

    if (registerData.repassword !== undefined) {
    if (!repassword) {
        message.error('请再次输入确认密码')
        return false
    }

    if (password !== repassword) {
        message.error('两次输入的密码不一致')
        return false
    }
    }

    // 检查邮箱格式
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(email)) {
        message.error('请输入有效的邮箱地址')
        return false
    }
    return true
}

export const checkLoginData = (loginData: LoginData): boolean => {
    
    const email: string = loginData.email.trim()
    const password: string = loginData.password.trim()

    // 基础校验：邮箱和密码不能为空，且如果有确认密码则必须与密码一致
    if (!email) {
    message.error('请完整填写邮箱地址')
    return false
    }

    if (!password) {
    message.error('请完整填写密码')
    return false
    }

    if (password.length < 6) {
    message.error('密码长度至少 6 位')
    return false
    }

    // 检查邮箱格式
    const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
    if (!emailRegex.test(email)) {
        message.error('请输入有效的邮箱地址')
        return false
    }
    return true
}