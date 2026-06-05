import type { LoginData } from '@/types/index'

// 初始状态
const initialState: LoginData = {
    email: '',
    password: '',
    repassword: ''
}

// 定义动作类型
type Action = { type: 'set_email'; payload: string }
    | { type: 'set_password'; payload: string }
    | { type: 'set_repassword'; payload: string }

export const registerReducer = (state: LoginData = initialState, action: Action) => {
    switch (action.type) {
        case 'set_email':
            return { ...state, email: action.payload }
        case 'set_password':
            return { ...state, password: action.payload }
        case 'set_repassword':
            return { ...state, repassword: action.payload }
        default:
            return state
    }
}

