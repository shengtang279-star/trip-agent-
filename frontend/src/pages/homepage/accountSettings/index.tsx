import { useNavigate } from 'react-router-dom'

import styles from './index.module.css'

export const AccountSettings = () => {
  const navigate = useNavigate()

  return (
    <div className={styles.page}>
      <div className={styles.backgroundGrid} />

      <main className={styles.shell}>
        <header className={styles.header}>
          <div>
            <span className={styles.eyebrow}>ACCOUNT SETTINGS</span>
            <h1>账号设置</h1>
            <p>查看当前账号资料，并管理旅行规划页默认使用的偏好信息。</p>
          </div>

          <button type="button" className={styles.backButton} onClick={() => navigate('/trip')}>
            返回规划页
          </button>
        </header>

        <section className={styles.heroCard}>
          <div className={styles.heroAvatar}>TS</div>
          <div className={styles.heroContent}>
            <span>当前账号</span>
            <strong>2813447258@qq.com</strong>
            <p>这一页用于维护账号展示信息和旅行偏好。当前先保留静态结构，后续再接入后端用户数据。</p>
          </div>
        </section>

        <section className={styles.grid}>
          <article className={styles.card}>
            <div className={styles.cardHeader}>
              <span className={styles.cardIcon}>ID</span>
              <h2>基础资料</h2>
            </div>

            <div className={styles.infoList}>
              <div>
                <span>显示名称</span>
                <strong>旅行规划者</strong>
              </div>
              <div>
                <span>注册邮箱</span>
                <strong>2813447258@qq.com</strong>
              </div>
              <div>
                <span>注册时间</span>
                <strong>2026-05-17</strong>
              </div>
              <div>
                <span>账号状态</span>
                <strong>正常使用中</strong>
              </div>
            </div>
          </article>

          <article className={styles.card}>
            <div className={styles.cardHeader}>
              <span className={styles.cardIcon}>TRIP</span>
              <h2>默认旅行偏好</h2>
            </div>

            <form className={styles.form}>
              <label>
                <span>默认出发城市</span>
                <input type="text" placeholder="例如：上海" />
              </label>
              <label>
                <span>默认交通方式</span>
                <select defaultValue="public">
                  <option value="public">公共交通</option>
                  <option value="drive">自驾</option>
                  <option value="walk">步行</option>
                  <option value="mixed">混合</option>
                </select>
              </label>
              <label>
                <span>默认住宿偏好</span>
                <select defaultValue="comfort">
                  <option value="budget">经济型酒店</option>
                  <option value="comfort">舒适型酒店</option>
                  <option value="luxury">豪华酒店</option>
                  <option value="homestay">民宿</option>
                </select>
              </label>

              <div className={styles.preferenceBlock}>
                <span>默认兴趣标签</span>
                <div className={styles.tags}>
                  <label><input type="checkbox" defaultChecked /> 历史文化</label>
                  <label><input type="checkbox" /> 自然风光</label>
                  <label><input type="checkbox" defaultChecked /> 美食</label>
                  <label><input type="checkbox" /> 购物</label>
                  <label><input type="checkbox" /> 艺术</label>
                  <label><input type="checkbox" /> 休闲</label>
                </div>
              </div>

              <button type="button" className={styles.primaryButton}>
                保存设置
              </button>
            </form>
          </article>

          <article className={styles.card}>
            <div className={styles.cardHeader}>
              <span className={styles.cardIcon}>NOTE</span>
              <h2>使用说明</h2>
            </div>

            <div className={styles.tipList}>
              <div>
                <strong>账号资料</strong>
                <p>后续可以接入 `/user/me` 接口，自动显示邮箱、注册时间和用户昵称。</p>
              </div>
              <div>
                <strong>默认偏好</strong>
                <p>保存后可在进入旅行规划页时自动回填，减少重复输入。</p>
              </div>
              <div>
                <strong>安全相关</strong>
                <p>修改密码、退出登录和清除令牌继续放在安全中心处理，职责更清晰。</p>
              </div>
            </div>
          </article>
        </section>
      </main>
    </div>
  )
}
