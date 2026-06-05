import { message } from 'antd'
import { useNavigate } from 'react-router-dom'
import { setPassword } from '@/service/request'
import styles from './index.module.css'
import { useState } from 'react'
import type { SetPasswordResponse } from '@/types'
import { clearAccessToken } from '@/utils/authToken'
import { getRequestErrorMessage } from '@/utils/requestError'

export const SafeCenter = () => {
  const navigate = useNavigate()
  // 处理退出登录
  const handleLogout = (): void => {
    clearAccessToken()
    message.success('已退出登录')
    navigate('/')
  }
  // 处理清除本机令牌
  const handleClearToken = (): void => {
    clearAccessToken()
    message.success('已清除本机令牌')
    navigate('/')
  }

  // 修改密码相关状态
  const [oldPassword, setOldPassword] = useState<string>('')
  const [newPassword, setNewPassword] = useState<string>('')
  const [confirmNewPassword, setConfirmNewPassword] = useState<string>('')
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false)

  // 处理修改密码
  const handleChangePassword = async (): Promise<void> => {
    if (isSubmitting) {
      return
    }

    if (!oldPassword || !newPassword || !confirmNewPassword) {
      message.error('请完整填写所有密码字段')
      return
    }
    if (newPassword !== confirmNewPassword) {
      message.error('新密码和确认新密码不匹配')
      return
    }
    // 调用接口修改密码
    try {
      setIsSubmitting(true)
      const response: SetPasswordResponse = await setPassword({ oldPassword, newPassword, confirmNewPassword })
      if (response.success) {
        clearAccessToken()
        message.success('密码修改成功,请重新登录')
        // 清空输入框
        setOldPassword('')
        setNewPassword('')
        setConfirmNewPassword('')
        navigate('/')
      } else {
        message.error(response.message || '密码修改失败')
      }
    } catch (error) {
      message.error(getRequestErrorMessage(error, '密码修改失败'))
    } finally {
      setIsSubmitting(false)
    }

    }

  return (
    <div className={styles.page}>
      <div className={styles.backgroundGrid} />

      <main className={styles.shell}>
        <header className={styles.header}>
          <div>
            <span className={styles.eyebrow}>ACCOUNT SECURITY</span>
            <h1>安全中心</h1>
            <p>管理当前账号的登录状态、密码安全和本机授权信息。</p>
          </div>

          <button type="button" className={styles.backButton} onClick={() => navigate('/trip')}>
            返回规划页
          </button>
        </header>

        <section className={styles.statusPanel}>
          <div className={styles.statusIcon}>✓</div>
          <div>
            <span>当前状态</span>
            <strong>账号已通过 JWT 登录验证</strong>
            <p>后续访问旅行规划、路线规划和 PDF 导出接口时会自动携带访问令牌。</p>
          </div>
        </section>

        <section className={styles.grid}>
          <article className={styles.card}>
            <div className={styles.cardHeader}>
              <span className={styles.cardIcon}>ID</span>
              <h2>账号信息</h2>
            </div>

            <div className={styles.infoList}>
              <div>
                <span>当前账号</span>
                <strong>2813447258@qq.com</strong>
              </div>
              <div>
                <span>登录方式</span>
                <strong>邮箱密码</strong>
              </div>
              <div>
                <span>令牌有效期</span>
                <strong>24 小时</strong>
              </div>
            </div>
          </article>

          <article className={styles.card}>
            <div className={styles.cardHeader}>
              <span className={styles.cardIcon}>KEY</span>
              <h2>修改密码</h2>
            </div>

            <form className={styles.passwordForm}>
              <label>
                <span>当前密码</span>
                <input
                  type="password"
                  placeholder="请输入当前密码"
                  value={oldPassword}
                  onChange={(e) => setOldPassword(e.target.value)}
                />
              </label>
              <label>
                <span>新密码</span>
                <input 
                type="password" 
                placeholder="至少 6 位字符" 
                value={newPassword}
                onChange={(e) => setNewPassword(e.target.value)}
                />
              </label>
              <label>
                <span>确认新密码</span>
                <input 
                type="password" 
                placeholder="请再次输入新密码" 
                value={confirmNewPassword}
                onChange={(e) => setConfirmNewPassword(e.target.value)}
                />
              </label>
              <button type="button" onClick={handleChangePassword} disabled={isSubmitting}>
                {isSubmitting ? '正在修改...' : '修改密码'}
              </button>
            </form>
          </article>

          <article className={styles.card}>
            <div className={styles.cardHeader}>
              <span className={styles.cardIcon}>JWT</span>
              <h2>本机登录</h2>
            </div>

            <p className={styles.cardText}>
              当前登录状态保存在本机浏览器中。退出后会清除 access_token，需要重新登录才能继续使用受保护接口。
            </p>

            <div className={styles.actionGroup}>
              <button type="button" className={styles.secondaryButton} onClick={handleClearToken}>
                清除本机令牌
              </button>
              <button type="button" className={styles.dangerButton} onClick={handleLogout}>
                退出登录
              </button>
            </div>
          </article>
        </section>
      </main>
    </div>
  )
}
