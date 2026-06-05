import { useEffect, useMemo, useState } from 'react'
import styles from './index.module.css'
import { useDispatch, useSelector } from 'react-redux'
import type { RootState } from '../../../utils/storage'
import type { SplitTripData, TripMetaData } from '@/utils/tripDataFormatter.ts'
import type { Attraction, DayPlan, WeatherInfo } from '../../../types/index.ts'
import type { SelectedItem } from '@/types/index.ts'

const buildSelectList = (attractions: Attraction[]): SelectedItem[] =>
  attractions.map((item, index) => ({
    isSelected: index === 0,
    name: item.name,
    poi_id: item.poi_id,
    address: item.address,
    location: item.location,
    node_type: 'attraction'
  }))

const isSameAttractionList = (selectList: SelectedItem[], attractions: Attraction[]) =>
  selectList.length === attractions.length &&
  selectList.every((item, index) => item.poi_id === attractions[index]?.poi_id)

const buildSelectListByDay = (days: DayPlan[]) =>
  days.reduce<Record<number, SelectedItem[]>>((result, day, index) => {
    result[index] = buildSelectList(day.attractions ?? [])
    return result
  }, {})

const getShortDate = (date: string) => date.replace(/^(\d{4})-/, '').replace('-', '.')

const isRainyWeather = (weather?: WeatherInfo) =>
  !!weather && (weather.day_weather.includes('雨') || weather.night_weather.includes('雨'))

const isIndoorAttraction = (item: Attraction) => {
  const sourceText = `${item.category ?? ''} ${item.description ?? ''} ${item.name}`.toLowerCase()
  return ['博物馆', '展馆', '美术馆', '室内', '科技馆', 'museum'].some((keyword) => sourceText.includes(keyword))
}

const getWeatherFitLabel = (item: Attraction, weather?: WeatherInfo) => {
  if (isIndoorAttraction(item)) {
    return isRainyWeather(weather) ? 'Rain Friendly' : 'Indoor Option'
  }

  return isRainyWeather(weather) ? 'Weather Sensitive' : 'Outdoor Priority'
}

const getPaceLevel = (totalDuration: number) => {
  if (totalDuration < 4) return { key: 'light', label: '轻松' }
  if (totalDuration <= 7) return { key: 'balanced', label: '适中' }
  return { key: 'packed', label: '紧凑' }
}

export const Attractions = () => {
  const [activeDayIndex, setActiveDayIndex] = useState<number>(0)
  const [detailAttraction, setDetailAttraction] = useState<Attraction | null>(null)

  const backendData: SplitTripData = useSelector((state: RootState) => state.backendData)
  const tripMeta: TripMetaData = backendData.tripMeta
  const weatherInfo: WeatherInfo[] = backendData.weather
  const days: DayPlan[] = backendData.days
  const dayCount: number = tripMeta.dayCount

  const activeWeather: WeatherInfo | undefined = weatherInfo[activeDayIndex]
  const activeDay: DayPlan | undefined = days[activeDayIndex]
  const dayAttractions: Attraction[] = useMemo(
    () => activeDay?.attractions ?? [],
    [activeDay]
  )

  const [selectListByDay, setSelectListByDay] = useState<Record<number, SelectedItem[]>>(() =>
    buildSelectListByDay(days)
  )

  const dispatch = useDispatch()

  useEffect(() => {
    queueMicrotask(() => {
      setSelectListByDay((prev) => {
        let hasChanged = false
        const nextSelectListByDay = { ...prev }

        days.forEach((day, index) => {
          const attractions = day.attractions ?? []
          const current = prev[index]

          if (!current || !isSameAttractionList(current, attractions)) {
            nextSelectListByDay[index] = buildSelectList(attractions)
            hasChanged = true
          }
        })

        return hasChanged ? nextSelectListByDay : prev
      })
    })
  }, [days])

  useEffect(() => {
    if (!dayCount) return

    const selectedAttractions: SelectedItem[][] = Array.from({ length: dayCount }, (_, index) =>
      (selectListByDay[index] ?? []).filter((item) => item.isSelected)
    )

    dispatch({ type: 'routePlan/setAttractions', payload: selectedAttractions })
  }, [dayCount, dispatch, selectListByDay])

  useEffect(() => {
    if (!detailAttraction) return

    const stillExists = dayAttractions.some((item) => item.poi_id === detailAttraction.poi_id)
    if (!stillExists) {
      queueMicrotask(() => setDetailAttraction(null))
    }
  }, [activeDayIndex, dayAttractions, detailAttraction])

  const selectList = useMemo(
    () => selectListByDay[activeDayIndex] ?? buildSelectList(dayAttractions),
    [activeDayIndex, dayAttractions, selectListByDay]
  )

  const selectedAttractions = useMemo(
    () => dayAttractions.filter((_, index) => selectList[index]?.isSelected),
    [dayAttractions, selectList]
  )

  const selectedCount = selectedAttractions.length
  const totalDuration = selectedAttractions.reduce((sum, item) => sum + item.visit_duration, 0)
  const totalTickets = selectedAttractions.reduce((sum, item) => sum + item.ticket_price, 0)
  const pace = getPaceLevel(totalDuration)
  const pacePercent = Math.min(Math.round((totalDuration / 10) * 100), 100)
  const hasRain = isRainyWeather(activeWeather)

  const activeDetailAttraction = detailAttraction ?? selectedAttractions[0] ?? dayAttractions[0] ?? null

  const toggleAttraction = (index: number) => {
    setSelectListByDay((prev) => {
      const current: SelectedItem[] = prev[activeDayIndex] ?? buildSelectList(dayAttractions)
      return {
        ...prev,
        [activeDayIndex]: current.map((item, itemIndex) =>
          itemIndex === index ? { ...item, isSelected: !item.isSelected } : item
        )
      }
    })
  }

  const removeAttraction = (poiId: string) => {
    const index = selectList.findIndex((item) => item.poi_id === poiId)
    if (index >= 0) {
      toggleAttraction(index)
    }
  }

  return (
    <div className={styles.context}>
      <div className={styles.topPanel}>
        <div className={styles.header}>
          <p className={styles.title}>ATTRACTION POOL</p>
          <h2>筛出适合当天节奏的景点</h2>
          <p>按日期查看候选景点，结合天气、门票、游玩时长和位置关系，先把每天真正值得去的地方收敛出来。</p>
          <div className={styles.headerMeta}>
            <span>{tripMeta.city}</span>
            <span>{dayCount} 天</span>
            <span>{selectedCount} 个已选</span>
          </div>
        </div>

        <div className={styles.days}>
          {[...Array(dayCount)].map((_, index) => (
            <button
              key={index}
              className={`${styles.dayButton} ${index === activeDayIndex ? styles.dayButtonActive : ''}`}
              type="button"
              onClick={() => setActiveDayIndex(index)}
            >
              <small>DAY</small>
              <span>{String(index + 1).padStart(2, '0')}</span>
            </button>
          ))}
        </div>
      </div>

      <div className={styles.attractionAndDays}>
        <div className={styles.attractionList}>
          {dayAttractions.length > 0 ? (
            dayAttractions.map((item, index) => {
              const isSelected = !!selectList[index]?.isSelected

              return (
                <article
                  key={item.poi_id ?? item.name}
                  className={`${styles.attractionCard} ${isSelected ? styles.attractionCardSelected : ''}`}
                >
                  <div
                    className={styles.cardVisual}
                    style={item.image_url ? { backgroundImage: `url(${item.image_url})` } : undefined}
                  >
                    <div className={styles.cardVisualContent}>
                      <div>
                        <h3>{item.name}</h3>
                        <p>{item.category ?? '景点'}</p>
                      </div>
                      <span>{isSelected ? 'SELECTED' : 'CANDIDATE'}</span>
                    </div>
                  </div>

                  <div className={styles.cardBody}>
                    <p className={styles.cardDesc}>{item.description}</p>

                    <div className={styles.cardMeta}>
                      <div>
                        <strong>{Math.round(item.visit_duration * 60)} 分钟</strong>
                        <small>DURATION</small>
                      </div>
                      <div>
                        <strong>¥{item.ticket_price}</strong>
                        <small>TICKET</small>
                      </div>
                      <div>
                        <strong>{getWeatherFitLabel(item, activeWeather)}</strong>
                        <small>WEATHER FIT</small>
                      </div>
                      <div>
                        <strong>{item.address}</strong>
                        <small>LOCATION</small>
                      </div>
                    </div>

                    <div className={styles.cardActions}>
                      <button className={styles.removeButton} type="button" onClick={() => toggleAttraction(index)}>
                        {isSelected ? 'REMOVE' : 'ADD'}
                      </button>
                      <button className={styles.detailButton} type="button" onClick={() => setDetailAttraction(item)}>
                        VIEW DETAIL
                      </button>
                    </div>
                  </div>
                </article>
              )
            })
          ) : (
            <div className={styles.emptyState}>
              <strong>当前这一天还没有候选景点</strong>
              <p>先检查后端景点返回，或者切换到其他日期继续筛选。</p>
            </div>
          )}
        </div>

        <div className={styles.daySummary}>
          <div className={styles.summaryCard}>
            <small className={styles.summaryCardLabel}>CURRENT DAY</small>

            <div className={styles.summaryDayHeader}>
              <span className={styles.summaryDayNumber}>
                DAY {String(activeDayIndex + 1).padStart(2, '0')}
              </span>
              <span className={styles.summaryDayBadge}>{hasRain ? 'RAIN WATCH' : 'OUTDOOR READY'}</span>
            </div>

            {activeWeather ? (
              <>
                <div className={styles.summaryInfoRow}>
                  <span className={styles.summaryInfoIcon}>☁</span>
                  <span className={styles.summaryInfoLabel}>天气</span>
                  <span className={styles.summaryInfoValue}>
                    {activeWeather.day_weather} / {activeWeather.night_weather}
                  </span>
                </div>
                <div className={styles.summaryInfoRow}>
                  <span className={styles.summaryInfoIcon}>T</span>
                  <span className={styles.summaryInfoLabel}>温度</span>
                  <span className={styles.summaryInfoValue}>
                    {activeWeather.night_temp}°C - {activeWeather.day_temp}°C
                  </span>
                </div>
                <div className={styles.summaryInfoRow}>
                  <span className={styles.summaryInfoIcon}>!</span>
                  <span className={styles.summaryInfoLabel}>建议</span>
                  <span className={styles.summaryInfoValue}>{activeWeather.day_suggestion}</span>
                </div>
              </>
            ) : (
              <p className={styles.queueEmpty}>当天暂无天气信息</p>
            )}

            {activeDay && (
              <>
                <hr className={styles.summaryDivider} />
                <div className={styles.summaryInfoRow}>
                  <span className={styles.summaryInfoIcon}>#</span>
                  <span className={styles.summaryInfoLabel}>日期</span>
                  <span className={styles.summaryInfoValue}>{getShortDate(activeDay.date)}</span>
                </div>
                <div className={styles.summaryInfoRow}>
                  <span className={styles.summaryInfoIcon}>→</span>
                  <span className={styles.summaryInfoLabel}>交通</span>
                  <span className={styles.summaryInfoValue}>{activeDay.transportation || '--'}</span>
                </div>
              </>
            )}
          </div>

          <div className={styles.summaryCard}>
            <div className={styles.selectedQueueHeader}>
              <small className={styles.summaryCardLabel}>SELECTED QUEUE</small>
              <span>{selectedCount} / {dayAttractions.length}</span>
            </div>

            {selectedAttractions.length > 0 ? (
              <div className={styles.queueList}>
                {selectedAttractions.map((item, index) => (
                  <div key={item.poi_id ?? item.name} className={styles.queueItem}>
                    <span className={styles.queueIndex}>{String(index + 1).padStart(2, '0')}</span>
                    <div className={styles.queueInfo}>
                      <strong>{item.name}</strong>
                      <span>
                        {Math.round(item.visit_duration * 60)}min · ¥{item.ticket_price}
                      </span>
                    </div>
                    <button className={styles.queueRemove} type="button" onClick={() => removeAttraction(item.poi_id)}>
                      ✕
                    </button>
                  </div>
                ))}
              </div>
            ) : (
              <p className={styles.queueEmpty}>还没有选中景点，先从左侧卡片加入当天路线。</p>
            )}
          </div>

          <div className={styles.summaryCard}>
            <small className={styles.summaryCardLabel}>DAY IMPACT</small>

            {selectedAttractions.length > 0 ? (
              <>
                <div className={styles.summaryInfoRow}>
                  <span className={styles.summaryInfoIcon}>⌚</span>
                  <span className={styles.summaryInfoLabel}>总时长</span>
                  <span className={styles.summaryInfoValue}>{totalDuration.toFixed(1)} 小时</span>
                </div>
                <div className={styles.summaryInfoRow}>
                  <span className={styles.summaryInfoIcon}>¥</span>
                  <span className={styles.summaryInfoLabel}>门票</span>
                  <span className={styles.summaryInfoValue}>¥{totalTickets}</span>
                </div>
                <hr className={styles.summaryDivider} />
                <small className={styles.summaryCardLabel}>PACE</small>
                <div className={styles.paceBar}>
                  <div
                    className={`${styles.paceFill} ${
                      pace.key === 'light'
                        ? styles.paceFillLight
                        : pace.key === 'balanced'
                          ? styles.paceFillBalanced
                          : styles.paceFillPacked
                    }`}
                    style={{ width: `${pacePercent}%` }}
                  />
                </div>
                <div className={styles.paceLabel}>
                  <span>节奏</span>
                  <span>{pace.label}</span>
                </div>
              </>
            ) : (
              <p className={styles.impactEmpty}>选中景点后，这里会显示当天强度和门票成本。</p>
            )}
          </div>

          {activeDetailAttraction && (
            <div className={styles.summaryCard}>
              <small className={styles.summaryCardLabel}>DETAIL PREVIEW</small>
              <div className={styles.detailHeader}>
                <strong>{activeDetailAttraction.name}</strong>
                <span>{activeDetailAttraction.category ?? '景点'}</span>
              </div>
              <p className={styles.detailText}>{activeDetailAttraction.description}</p>
              <div className={styles.detailList}>
                <div>
                  <small>地址</small>
                  <strong>{activeDetailAttraction.address}</strong>
                </div>
                <div>
                  <small>时长</small>
                  <strong>{Math.round(activeDetailAttraction.visit_duration * 60)} 分钟</strong>
                </div>
                <div>
                  <small>门票</small>
                  <strong>¥{activeDetailAttraction.ticket_price}</strong>
                </div>
                <div>
                  <small>天气适配</small>
                  <strong>{getWeatherFitLabel(activeDetailAttraction, activeWeather)}</strong>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </div>
  )
}
