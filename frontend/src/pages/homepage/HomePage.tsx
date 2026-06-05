import { useMemo, useState } from 'react'
import { message } from 'antd'
import styles from './HomePage.module.css'
import { submitTripPlan } from '../../service/request'
import type { Options, TripPlan, TripPlanResponse } from '../../types'
import { useDispatch } from 'react-redux'
import { useNavigate } from 'react-router-dom'
import { clearAccessToken } from '@/utils/authToken'
import { appLogger } from '@/utils/logger'
import { getRequestErrorMessage } from '@/utils/requestError'

// 交通方式选项
const transportationOptions: Options[] = [
  { value: 'public', label: '🚌 公共交通' },
  { value: 'drive', label: '🚗 自驾' },
  { value: 'walk', label: '🚶 步行' },
  { value: 'mixed', label: '🚕 混合' }
]

// 住宿选项
const accommodationOptions: Options[] = [
  { value: 'budget', label: '🏨 经济型酒店' },
  { value: 'comfort', label: '🏩 舒适型酒店' },
  { value: 'luxury', label: '⭐ 豪华酒店' },
  { value: 'homestay', label: '🏡 民宿' }
]

// 旅行偏好选项
const preferenceOptions: string[] = [
  '🏛️ 历史文化',
  '🌿 自然风光',
  '🍜 美食',
  '🛍️ 购物',
  '🎨 艺术',
  '☕ 休闲'
]

function HomePage() {
  // 路由跳转
  const navigate = useNavigate()
  // 表单状态
  // 目的地、日期、旅行天数、交通方式、住宿偏好、旅行偏好、额外要求
  const [destination, setDestination] = useState<string>('')
  const [startDate, setStartDate] = useState<string>('')
  const [endDate, setEndDate] = useState<string>('')
  const [transportation, setTransportation] = useState<string>(transportationOptions[0].value)
  const [accommodation, setAccommodation] = useState<string>(accommodationOptions[0].value)
  const [preferences, setPreferences] = useState<string[]>([])
  const [extraInfo, setExtraInfo] = useState<string>('')

  // 处理偏好勾选
  const appendPreferenceOptions = (e: React.ChangeEvent<HTMLInputElement>) => {
    const { checked, value } = e.target

    if (checked) {
      setPreferences((prev) => [...prev, value])
      return
    }

    setPreferences((prev) => prev.filter((option) => option !== value))
  }


  const tripDays = useMemo(() => {
    if (!startDate || !endDate || startDate > endDate) {
      return 1
    }

    const start = new Date(startDate)
    const end = new Date(endDate)
    const diffTime = end.getTime() - start.getTime()
    return Math.ceil(diffTime / (1000 * 60 * 60 * 24)) + 1
  }, [startDate, endDate])

  // 组织要提交的数据
  const travelOptions: TripPlan = {
    destination,
    startDate,
    endDate,
    tripDays,
    transportation,
    accommodation,
    preferences,
    extraInfo
  }

  // 是否提交数据
  const [isSubmitting, setIsSubmitting] = useState<boolean>(false)

  // 将后端返回数据存入全局store
  const dispatch = useDispatch()
  // 提交旅行计划
  const handleSubmit = async (options: TripPlan) => {
    if (!destination || !startDate || !endDate) {
      message.error('请完整填写目的地和日期信息')
      return
    }

    // 成功提交
    setIsSubmitting(true)
    try {
      const data: TripPlanResponse = await submitTripPlan(options)
      // 将后端返回数据存入全局store
      dispatch({type: 'backendDateSlice/setData',payload: data})
      appLogger.info('提交旅行计划结果:', data)
      message.success('提交成功')
      navigate('/result')
    } catch (error) {
      appLogger.error('提交旅行计划失败:', error)
      message.error(getRequestErrorMessage(error, '提交失败，请检查后端服务是否正常'))
    } finally {
      setIsSubmitting(false)
    }
  }

  // 处理退出登录
  const handleLogout = () => {
    // 清除用户信息（例如：token）
    clearAccessToken()
    navigate('/')
    message.success('退出登录成功')
  }

  return (
    <div className={styles.page}>
      <div className={styles.backgroundDecor}>
        <div className={`${styles.circle} ${styles.circleOne}`} />
        <div className={`${styles.circle} ${styles.circleTwo}`} />
        <div className={`${styles.circle} ${styles.circleThree}`} />
      </div>

      <header className={styles.hero}>
        <div className={styles.heroIconWrapper}>
          <span className={styles.heroIcon}>✈️</span>
        </div>
        <h1 className={styles.heroTitle}>智能旅行助手</h1>
        <p className={styles.heroSubtitle}>基于 AI 的个性化旅行规划，让每一次出行都更轻松</p>
      </header>

      <main className={styles.workspace}>
        <aside className={styles.profilePanel}>
          <div className={styles.profileHeader}>
            <div className={styles.avatar}>TS</div>
            <div>
              <p className={styles.profileLabel}>个人中心</p>
              <h2 className={styles.profileName}>旅行规划者</h2>
            </div>
          </div>

          <div className={styles.accountCard}>
            <span className={styles.accountStatus}>已登录</span>
            <strong>2813447258@qq.com</strong>
            <p>当前账号可生成、导出并管理自己的旅行计划。</p>
          </div>

          <div className={styles.profileStats}>
            <div>
              <strong>0</strong>
              <span>历史计划</span>
            </div>
            <div>
              <strong>0</strong>
              <span>导出 PDF</span>
            </div>
          </div>

          <nav className={styles.profileNav}>
            <button type="button" className={styles.profileNavItem} onClick={() => navigate('/trip-history')}>
              我的旅行计划
            </button>
            <button type="button" className={styles.profileNavItem} onClick={() => navigate('/account')}>
              账号设置
            </button>
            <button type="button" className={styles.profileNavItem} onClick={() => navigate('/safe')}>
              安全中心
            </button>
            <button
              type="button"
              className={styles.profileNavItem}
              onClick={() =>
                navigate('/rag', {
                  state: {
                    ragContext: {
                      destination,
                      tripDays,
                      transportation,
                      accommodation,
                      preferences,
                      extraInfo
                    }
                  }
                })
              }
            >
              RAG 助手
            </button>
          </nav>

          <button 
          type="button" 
          className={styles.logoutButton}
          onClick={handleLogout}
          >
            退出登录
          </button>
        </aside>

        <div className={styles.formShell}>
        <section className={styles.sectionCard}>
          <div className={styles.sectionHeader}>
            <span className={styles.sectionIcon}>📍</span>
            <span className={styles.sectionTitle}>目的地与日期</span>
          </div>

          <div className={styles.gridFour}>
            <label className={styles.field}>
              <span className={styles.label}>目的地城市</span>
              <div className={styles.inputShell}>
                <span className={styles.inputPrefix}>🏙️</span>
                <input
                  className={styles.input}
                  type="text"
                  placeholder="例如：北京"
                  value={destination}
                  onChange={(e) => setDestination(e.target.value)}
                />
              </div>
            </label>

            <label className={styles.field}>
              <span className={styles.label}>开始日期</span>
              <input
                className={styles.input}
                type="date"
                value={startDate}
                onChange={(e) => setStartDate(e.target.value)}
              />
            </label>

            <label className={styles.field}>
              <span className={styles.label}>结束日期</span>
              <input
                className={styles.input}
                type="date"
                value={endDate}
                min={startDate}
                onChange={(e) => setEndDate(e.target.value)}
              />
            </label>

            <div className={styles.field}>
              <span className={styles.label}>旅行天数</span>
              <div className={styles.daysBadge}>
                <span className={styles.daysValue}>{tripDays}</span>
                <span className={styles.daysUnit}>天</span>
              </div>
            </div>
          </div>
        </section>

        <section className={styles.sectionCard}>
          <div className={styles.sectionHeader}>
            <span className={styles.sectionIcon}>⚙️</span>
            <span className={styles.sectionTitle}>偏好设置</span>
          </div>

          <div className={styles.gridThree}>
            <label className={styles.field}>
              <span className={styles.label}>交通方式</span>
              <select
                className={styles.select}
                value={transportation}
                onChange={(e) => setTransportation(e.target.value)}
              >
                {transportationOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>

            <label className={styles.field}>
              <span className={styles.label}>住宿偏好</span>
              <select
                className={styles.select}
                value={accommodation}
                onChange={(e) => setAccommodation(e.target.value)}
              >
                {accommodationOptions.map((option) => (
                  <option key={option.value} value={option.value}>
                    {option.label}
                  </option>
                ))}
              </select>
            </label>

            <div className={styles.field}>
              <span className={styles.label}>旅行偏好</span>
              <div className={styles.tagGroup}>
                {preferenceOptions.map((option) => (
                  <label key={option} className={styles.tag}>
                    <input
                      type="checkbox"
                      value={option}
                      checked={preferences.includes(option)}
                      onChange={appendPreferenceOptions}
                    />
                    <span>{option}</span>
                  </label>
                ))}
              </div>
            </div>
          </div>
        </section>

        <section className={styles.sectionCard}>
          <div className={styles.sectionHeader}>
            <span className={styles.sectionIcon}>📝</span>
            <span className={styles.sectionTitle}>额外要求</span>
          </div>

          <label className={styles.field}>
            <textarea
              className={styles.textarea}
              rows={3}
              placeholder="请输入额外要求，例如：想看升旗、需要无障碍设施、对海鲜过敏等"
              value={extraInfo}
              onChange={(e) => setExtraInfo(e.target.value)}
            />
          </label>
        </section>

        <div className={styles.actionArea}>
          <button type="button" 
          className={styles.submitButton} 
          onClick={() => handleSubmit(travelOptions)}
          disabled={isSubmitting}
          >
            <span className={styles.submitIcon}>
              {isSubmitting ? '...' : '🎯'}
            </span>
            <span>{isSubmitting ? '正在生成行程...' : '开始规划我的旅行'}</span>
          </button>
        </div>
        </div>
      </main>

      {isSubmitting && (
        <div className={styles.loadingOverlay}>
          <div className={styles.loadingPanel}>
            <div className={styles.loadingSpinner} />
            <h3>AI 正在规划你的旅行</h3>
            <p>正在查询天气、景点和酒店信息，请稍候...</p>
          </div>
        </div>
      )}
    </div>
  )
}

export default HomePage
