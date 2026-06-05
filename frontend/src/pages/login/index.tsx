import { useReducer, useState } from 'react'
import { Input, message } from 'antd'
import styles from './index.module.css'
import { checkRegisterData, checkLoginData } from '@/utils/checkData'
import { registerReducer } from '@/utils/registerReducer'
import { register, login } from '@/service/request'
import { useNavigate } from 'react-router-dom'
import { setAccessToken } from '@/utils/authToken'
import { getRequestErrorMessage } from '@/utils/requestError'

// 注册组件
export const Register = (
  { setIsLogin }: { setIsLogin: (isLogin: boolean) => void }
) => {
  const [state, dispatch] = useReducer(registerReducer, {
    email: '',
    password: '',
    repassword: ''
  })
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleRegisterSubmit = async () => {
    // 先进行前端校验，确保输入合法
    if (isSubmitting || !checkRegisterData(state)) {
      return
    }

    try {
      setIsSubmitting(true)
      const data = await register(state)
      // 根据后端返回的结果进行提示
      if (data.success) {
        message.success('注册成功,请继续登录')
        setIsLogin(true) // 注册成功后切换到登录界面
      } else {
        message.error(data.message || '注册失败')
      }
    } catch (error) {
      message.error(getRequestErrorMessage(error, '注册失败'))
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section className={styles.loginPanel}>
      <div className={styles.loginCard}>
        <div className={styles.cardHeader}>
          <small className={styles.cardLabel}>CREATE ACCOUNT</small>
          <h2>注册账号</h2>
        </div>

        <form
          className={styles.form}
          onSubmit={(e) => {
            e.preventDefault()
            handleRegisterSubmit()
          }}
        >
          <label className={styles.field}>
            <span>邮箱</span>
            <Input
              className={styles.textInput}
              placeholder="请输入邮箱地址"
              value={state.email}
              onChange={(e) => dispatch({ type: 'set_email', payload: e.target.value })}
            />
          </label>

          <label className={styles.field}>
            <span>密码</span>
            <Input.Password
              className={styles.passwordInput}
              placeholder="请设置登录密码"
              value={state.password}
              onChange={(e) => dispatch({ type: 'set_password', payload: e.target.value })}
            />
          </label>

          <label className={styles.field}>
            <span>确认密码</span>
            <Input.Password
              className={styles.passwordInput}
              placeholder="请再次输入密码"
              value={state.repassword}
              onChange={(e) => dispatch({ type: 'set_repassword', payload: e.target.value })}
            />
          </label>

          <div className={styles.formMeta}>
            <label className={styles.checkRow}>
              <input type="checkbox" />
              <span>我已阅读并同意服务条款</span>
            </label>
          </div>

          <button type="submit" className={styles.primaryButton} disabled={isSubmitting}>
            {isSubmitting ? '正在创建...' : '创建账号'}
          </button>
        </form>

        <div className={styles.divider}>
          <span>或</span>
        </div>

        <div className={styles.extraActions}>
          <button type="button" className={styles.secondaryButton}>
            使用邮箱验证码注册
          </button>
          <button type="button" className={styles.secondaryButton}>
            使用 GitHub 创建账号
          </button>
        </div>

        <div className={styles.bottomRow}>
          <span>已经有账号？</span>
          <button type="button" className={styles.linkButton} onClick={() => setIsLogin(true)}>
            立即登录
          </button>
        </div>
      </div>
    </section>
  )
}

export const Login = (
  { setIsLogin }: { setIsLogin: (isLogin: boolean) => void }
) => {
  const navigate = useNavigate()
  const [state, dispatch] = useReducer(registerReducer, {
    email: '',
    password: ''
  })
  const [isSubmitting, setIsSubmitting] = useState(false)

  const handleLoginSubmit = async () => {
    // 先进行前端校验，确保输入合法
    if (isSubmitting || !checkLoginData(state)) {
      return
    }

    try {
      setIsSubmitting(true)
      const data = await login(state)
      // 根据后端返回的结果进行提示
      if (data.success) {
        setAccessToken(data.data.access_token)
        message.success('登录成功')
        navigate('/trip') // 登录成功后导航到仪表板
      } else {
        message.error(data.message || '登录失败')
      }
    } catch (error) {
      message.error(getRequestErrorMessage(error, '登录失败'))
    } finally {
      setIsSubmitting(false)
    }
  }

  return (
    <section className={styles.loginPanel}>
      <div className={styles.loginCard}>
        <div className={styles.cardHeader}>
          <small className={styles.cardLabel}>ACCOUNT ACCESS</small>
          <h2>欢迎登录</h2>
          <p>登录后继续你的旅行规划与导出操作。</p>
        </div>

        <form className={styles.form} onSubmit={(e) => {
          e.preventDefault()
          handleLoginSubmit()
        }}>
          <label className={styles.field}>
            <span>邮箱</span>
            <Input 
            className={styles.textInput} 
            placeholder="请输入邮箱地址"
            value={state.email}
            onChange={(e) => dispatch({ type: 'set_email', payload: e.target.value })} />
          </label>

          <label className={styles.field}>
            <span>密码</span>
            <Input.Password
              className={styles.passwordInput}
              placeholder="请输入密码"
              value={state.password}
              onChange={(e) => dispatch({ type: 'set_password', payload: e.target.value })} />
          </label>

          <div className={styles.formMeta}>
            <label className={styles.checkRow}>
              <input type="checkbox" />
              <span>记住我</span>
            </label>

            <button type="button" className={styles.linkButton}>
              忘记密码
            </button>
          </div>

          <button type="submit" className={styles.primaryButton} disabled={isSubmitting}>
            {isSubmitting ? '正在登录...' : '登录系统'}
          </button>
        </form>

        <div className={styles.divider}>
          <span>或</span>
        </div>

        <div className={styles.extraActions}>
          <button type="button" className={styles.secondaryButton}>
            使用验证码登录
          </button>
          <button type="button" className={styles.secondaryButton}>
            使用 GitHub 登录
          </button>
        </div>

        <div className={styles.bottomRow}>
          <span>还没有账号？</span>
          <button type="button" className={styles.linkButton} onClick={() => setIsLogin(false)}>
            立即注册
          </button>
        </div>
      </div>
    </section>
  )
}

const Home = () => {
  const [isLogin, setIsLogin] = useState<boolean>(true)

  return (
    <div className={styles.page}>
      <div className={styles.layout}>
        <section className={styles.brandPanel}>
          <div className={styles.brandBadge}>INTELLIGENT TRIP SYSTEM</div>
          <h1 className={styles.brandTitle}>智能旅行助手</h1>
          <p className={styles.brandSubtitle}>
            用更稳定的方式整合天气、景点、酒店与路线，生成一份真正可执行的旅行计划。
          </p>

          <div className={styles.featureList}>
            <div className={styles.featureCard}>
              <small>01</small>
              <strong>多日行程生成</strong>
              <p>根据日期、偏好和出行方式，自动拆解每日行程安排。</p>
            </div>

            <div className={styles.featureCard}>
              <small>02</small>
              <strong>酒店与景点联动</strong>
              <p>把住宿位置、景点分布和路线规划放在同一套结果里统一处理。</p>
            </div>

            <div className={styles.featureCard}>
              <small>03</small>
              <strong>计划可导出</strong>
              <p>支持把结构化的旅行计划整理成 PDF，便于保存和分享。</p>
            </div>
          </div>

          <div className={styles.brandFooter}>
            <span>Adaptive Scenic Decision Engine</span>
            <span>Route / Weather / Hotel / Export</span>
          </div>
        </section>

        {isLogin ? <Login setIsLogin={setIsLogin} /> : <Register setIsLogin={setIsLogin} />}
      </div>
    </div>
  )
}

export default Home
