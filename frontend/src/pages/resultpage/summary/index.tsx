import { useSelector } from 'react-redux'
import type { ReactElement } from 'react'
import styles from './index.module.css'
import type { Attraction, Budget, HotelInfo, Meal, SelectedHotel, SelectedItem } from '@/types'
import type { RootState } from '@/utils/storage'

type BudgetTone = 'cyan' | 'amber' | 'green' | 'blue'

type BudgetRow = {
    label: string
    value: number
    tone: BudgetTone
}

const isSelectedHotel = (hotel: SelectedHotel | Record<string, never>): hotel is SelectedHotel =>
    'name' in hotel && typeof hotel.name === 'string'

// 统一处理金额展示，避免在 JSX 中重复写空值兜底。
const formatMoney = (value?: number | null): string => `¥${value ?? 0}`

// 根据 Attractions 步骤中的选择，筛出每天最终进入总结页的景点。
const getSelectedAttractions = (
    attractions: Attraction[],
    selectedItems: SelectedItem[] = []
): Attraction[] => {
    if (!selectedItems.length) return attractions

    const selectedIds = new Set<string>(selectedItems.map((item) => item.poi_id))
    return attractions.filter((item) => selectedIds.has(item.poi_id))
}

// 把预算对象转换成列表，方便循环渲染右侧的费用进度条。
const getBudgetRows = (budget: Budget | null): BudgetRow[] => [
    { label: '景点门票', value: budget?.total_attractions ?? 0, tone: 'cyan' },
    { label: '酒店住宿', value: budget?.total_hotels ?? 0, tone: 'amber' },
    { label: '餐饮安排', value: budget?.total_meals ?? 0, tone: 'green' },
    { label: '交通费用', value: budget?.total_transportation ?? 0, tone: 'blue' }
]

// 餐饮数据可能为空，这里集中转成页面可直接展示的一行文案。
const getMealText = (meals: Meal[]): string => {
    if (!meals.length) return '暂无餐饮安排'
    return meals.map((meal) => `${meal.type}: ${meal.name}`).join(' / ')
}

export const TravelSummary = (): ReactElement => {
    // backendData 是后端返回的完整行程；routePlan 是用户在景点/酒店步骤中的最新选择。
    const backendData = useSelector((state: RootState) => state.backendData)
    const routePlan = useSelector((state: RootState) => state.routePlan)

    // 拆出基础数据，下面再计算页面展示需要的派生值。
    const { tripMeta, weather, days, attractions, hotels, summary } = backendData
    const budget: Budget | null = summary.budget
    const selectedHotel: SelectedHotel | null = isSelectedHotel(routePlan.hotel) ? routePlan.hotel : null

    // 优先展示用户选择的酒店；如果还没选择，就回退到后端推荐酒店。
    const fallbackHotel: HotelInfo | undefined = hotels[0] ?? days.find((day) => day.hotel)?.hotel ?? undefined
    const hotelName: string = selectedHotel?.name ?? fallbackHotel?.name ?? '暂无酒店'
    const hotelAddress: string = selectedHotel?.address ?? fallbackHotel?.address ?? '等待选择住宿'
    const hotelType: string = selectedHotel?.type ?? fallbackHotel?.type ?? 'hotel'

    // 指标卡优先统计用户已选景点；没有选择记录时展示后端原始景点数量。
    const selectedAttractionCount: number = routePlan.attractions.reduce((total, day) => total + day.length, 0)
    const visibleAttractionCount: number = selectedAttractionCount || attractions.length

    // maxBudgetValue 用于把预算金额换算成进度条宽度。
    const budgetRows: BudgetRow[] = getBudgetRows(budget)
    const maxBudgetValue: number = Math.max(...budgetRows.map((item) => item.value), 1)

    return (
        <div className={styles.wrapper}>
            {/* 顶部总览：让用户先看到目的地、日期范围和总预算。 */}
            <section className={styles.hero}>
                <div>
                    <small>FINAL TRAVEL PLAN</small>
                    <h2>{tripMeta.city || '目的地'} {tripMeta.dayCount || days.length} 日旅行计划</h2>
                    <p>{tripMeta.startDate || '--'} - {tripMeta.endDate || '--'}</p>
                </div>
                <div className={styles.heroBudget}>
                    <span>总预算</span>
                    <strong>{formatMoney(budget?.total)}</strong>
                </div>
            </section>

            {/* 指标卡片：用数字快速概括整个计划规模。 */}
            <section className={styles.metrics}>
                <div className={styles.metricItem}>
                    <small>DAYS</small>
                    <strong>{tripMeta.dayCount || days.length}</strong>
                    <span>行程天数</span>
                </div>
                <div className={styles.metricItem}>
                    <small>SPOTS</small>
                    <strong>{visibleAttractionCount}</strong>
                    <span>已纳入景点</span>
                </div>
                <div className={styles.metricItem}>
                    <small>HOTEL</small>
                    <strong>{hotels.length || 1}</strong>
                    <span>住宿方案</span>
                </div>
                <div className={styles.metricItem}>
                    <small>WEATHER</small>
                    <strong>{weather.length}</strong>
                    <span>天气参考</span>
                </div>
            </section>

            <div className={styles.mainGrid}>
                {/* 每日时间线：按天展示天气、景点、时长、门票、住宿和餐饮。 */}
                <section className={styles.timeline}>
                    <div className={styles.sectionHeader}>
                        <small>DAY BY DAY</small>
                        <h3>每日行程</h3>
                    </div>

                    {days.map((day, index) => {
                        // 每天单独计算已选景点、门票总额和游玩时长，避免 JSX 里堆复杂表达式。
                        const dayWeather = weather[index]
                        const selectedAttractions: Attraction[] = getSelectedAttractions(
                            day.attractions,
                            routePlan.attractions[index]
                        )
                        const dayTicketTotal: number = selectedAttractions.reduce(
                            (total, item) => total + item.ticket_price,
                            0
                        )
                        const dayDuration: number = selectedAttractions.reduce(
                            (total, item) => total + item.visit_duration,
                            0
                        )

                        return (
                            <article key={day.date || index} className={styles.dayBlock}>
                                <div className={styles.dayHead}>
                                    <div>
                                        <small>DAY {String(index + 1).padStart(2, '0')}</small>
                                        <strong>{day.date}</strong>
                                    </div>
                                    <span>{dayWeather ? `${dayWeather.day_weather} / ${dayWeather.night_weather}` : '暂无天气'}</span>
                                </div>

                                <div className={styles.dayStats}>
                                    <span>{selectedAttractions.length} 个景点</span>
                                    <span>{dayDuration.toFixed(1)} 小时</span>
                                    <span>{formatMoney(dayTicketTotal)} 门票</span>
                                </div>

                                <div className={styles.spotList}>
                                    {selectedAttractions.map((item, spotIndex) => (
                                        <div key={item.poi_id ?? item.name} className={styles.spotRow}>
                                            <span className={styles.spotIndex}>{String(spotIndex + 1).padStart(2, '0')}</span>
                                            <div>
                                                <strong>{item.name}</strong>
                                                <p>{item.address}</p>
                                            </div>
                                            <small>{Math.round(item.visit_duration * 60)} min / {formatMoney(item.ticket_price)}</small>
                                        </div>
                                    ))}
                                </div>

                                <div className={styles.dayFoot}>
                                    <span>住宿：{day.hotel?.name ?? hotelName}</span>
                                    <span>餐饮：{getMealText(day.meals)}</span>
                                </div>
                            </article>
                        )
                    })}
                </section>

                <aside className={styles.sidePanel}>
                    {/* 住宿摘要：展示最终采用的酒店，如果用户没选则展示推荐酒店。 */}
                    <section className={styles.hotelPanel}>
                        <div className={styles.sectionHeader}>
                            <small>STAY BASE</small>
                            <h3>住宿选择</h3>
                        </div>
                        <strong>{hotelName}</strong>
                        <p>{hotelAddress}</p>
                        <div className={styles.hotelMeta}>
                            <span>{hotelType}</span>
                            <span>{fallbackHotel?.traffic_time_to_core ?? '通勤待确认'}</span>
                        </div>
                    </section>

                    {/* 预算拆分：用条形占比展示各项费用，避免只显示普通数字列表。 */}
                    <section className={styles.budgetPanel}>
                        <div className={styles.sectionHeader}>
                            <small>BUDGET</small>
                            <h3>费用拆分</h3>
                        </div>
                        <div className={styles.budgetList}>
                            {budgetRows.map((item) => (
                                <div key={item.label} className={styles.budgetRow}>
                                    <div>
                                        <span>{item.label}</span>
                                        <strong>{formatMoney(item.value)}</strong>
                                    </div>
                                    <div className={styles.budgetTrack}>
                                        <i
                                            className={`${styles.budgetFill} ${styles[item.tone]}`}
                                            style={{ width: `${Math.round((item.value / maxBudgetValue) * 100)}%` }}
                                        />
                                    </div>
                                </div>
                            ))}
                        </div>
                        <div className={styles.totalBudget}>
                            <span>合计</span>
                            <strong>{formatMoney(budget?.total)}</strong>
                        </div>
                    </section>

                    {/* 后端生成的整体建议，作为最终计划的补充说明。 */}
                    <section className={styles.suggestionPanel}>
                        <div className={styles.sectionHeader}>
                            <small>ADVICE</small>
                            <h3>整体建议</h3>
                        </div>
                        <p>{summary.overallSuggestions || '暂无整体建议'}</p>
                    </section>
                </aside>
            </div>
        </div>
    )
}
