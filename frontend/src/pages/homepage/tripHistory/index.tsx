import { useNavigate } from 'react-router-dom'

import styles from './index.module.css'

const mockPlans = [
  {
    id: 'plan-001',
    city: '北京',
    dateRange: '2026-06-01 ~ 2026-06-03',
    dayCount: '3 天',
    createdAt: '2026-05-18 10:20',
    status: '已生成',
    tags: ['历史文化', '美食', '公共交通'],
  },
  {
    id: 'plan-002',
    city: '杭州',
    dateRange: '2026-06-10 ~ 2026-06-12',
    dayCount: '3 天',
    createdAt: '2026-05-17 21:08',
    status: '已导出',
    tags: ['自然风光', '舒适型酒店', '步行'],
  },
  {
    id: 'plan-003',
    city: '成都',
    dateRange: '2026-07-02 ~ 2026-07-06',
    dayCount: '5 天',
    createdAt: '2026-05-15 18:42',
    status: '待继续优化',
    tags: ['美食', '休闲', '民宿'],
  },
]

export const TripHistory = () => {
  const navigate = useNavigate()

  return (
    <div className={styles.page}>
      <div className={styles.backgroundGrid} />

      <main className={styles.shell}>
        <header className={styles.header}>
          <div>
            <span className={styles.eyebrow}>TRIP HISTORY</span>
            <h1>我的旅行计划</h1>
            <p>查看已经保存的旅行计划，后续可接入历史记录接口做真实数据展示。</p>
          </div>

          <div className={styles.headerActions}>
            <button type="button" className={styles.secondaryButton} onClick={() => navigate('/trip')}>
              返回规划页
            </button>
            <button type="button" className={styles.primaryButton}>
              新建计划
            </button>
          </div>
        </header>

        <section className={styles.summaryGrid}>
          <article className={styles.summaryCard}>
            <span>累计计划</span>
            <strong>12</strong>
            <p>当前账号下已保存的旅行计划数量</p>
          </article>

          <article className={styles.summaryCard}>
            <span>最近出发地</span>
            <strong>北京</strong>
            <p>上一次完成路线规划的目的地城市</p>
          </article>

          <article className={styles.summaryCard}>
            <span>已导出 PDF</span>
            <strong>5</strong>
            <p>已经整理并导出为 PDF 的计划数量</p>
          </article>
        </section>

        <section className={styles.filterBar}>
          <div className={styles.searchBox}>
            <span>检索</span>
            <input type="text" placeholder="按城市或日期搜索历史计划" />
          </div>

          <div className={styles.filterGroup}>
            <select defaultValue="latest">
              <option value="latest">按创建时间排序</option>
              <option value="travel">按出行日期排序</option>
              <option value="city">按城市排序</option>
            </select>

            <select defaultValue="all">
              <option value="all">全部状态</option>
              <option value="generated">已生成</option>
              <option value="exported">已导出</option>
              <option value="draft">待继续优化</option>
            </select>
          </div>
        </section>

        <section className={styles.list}>
          {mockPlans.map((plan) => (
            <article key={plan.id} className={styles.planCard}>
              <div className={styles.planMain}>
                <div className={styles.planTitleRow}>
                  <div>
                    <span className={styles.planCode}>{plan.id}</span>
                    <h2>{plan.city} · {plan.dayCount}</h2>
                  </div>
                  <span className={styles.statusBadge}>{plan.status}</span>
                </div>

                <div className={styles.planMeta}>
                  <div>
                    <span>出行日期</span>
                    <strong>{plan.dateRange}</strong>
                  </div>
                  <div>
                    <span>创建时间</span>
                    <strong>{plan.createdAt}</strong>
                  </div>
                </div>

                <div className={styles.tagRow}>
                  {plan.tags.map((tag) => (
                    <span key={tag} className={styles.tag}>{tag}</span>
                  ))}
                </div>
              </div>

              <div className={styles.planActions}>
                <button type="button" className={styles.actionButton}>查看详情</button>
                <button type="button" className={styles.actionButton}>重新打开</button>
                <button type="button" className={styles.actionButton}>导出 PDF</button>
                <button type="button" className={styles.dangerButton}>删除计划</button>
              </div>
            </article>
          ))}
        </section>
      </main>
    </div>
  )
}
