import styles from './index.module.css'
import { useSelector } from 'react-redux'
import type { RootState } from '../../../utils/storage'
import type { TripMetaData } from '../../../utils/tripDataFormatter'
import { type MonitorItem, type WeatherInfo } from '../../../types'

const getShortDate = (date: string) => date.replace(/^(\d{4})-/, '').replace('-', '.')

const hasRainInForecast = (weatherInfo: WeatherInfo[]) =>
  weatherInfo.some((item) => item.day_weather.includes('雨') || item.night_weather.includes('雨'))

// 天气页的主标题只保留一句结论，不再直接使用后端的长文本总建议。
const buildWeatherHeadline = (weatherInfo: WeatherInfo[]): string => {
  if (!weatherInfo.length) {
    return '当前天气窗口适合按计划安排行程'
  }

  if (hasRainInForecast(weatherInfo)) {
    return '前期可优先户外游览，降雨日切换室内行程'
  }

  return '整体天气平稳，适合优先安排步行较多的景点'
}

// 副标题也控制在一小段里，避免天气组件被长文案撑爆。
const buildWeatherDetail = (weatherInfo: WeatherInfo[]): string => {
  if (!weatherInfo.length) {
    return '天气数据暂未返回，建议稍后刷新后再查看详细出行建议。'
  }

  const rainyDay = weatherInfo.find(
    (item) => item.day_weather.includes('雨') || item.night_weather.includes('雨')
  )

  if (rainyDay) {
    return `${rainyDay.date} 附近可能有降雨，建议把博物馆、展馆或返程前活动放在这一天，其余日期优先安排户外路线。`
  }

  return '这几天天气以稳定为主，可以把公园、城市漫游和步行量较大的景点优先安排在前面。'
}

export const Weather = () => {
  const backendData = useSelector((state: RootState) => state.backendData)
  const tripMeta: TripMetaData = backendData.tripMeta
  const weatherInfo: WeatherInfo[] = backendData.weather

  // 这里改成由天气数据自己生成摘要，职责更单一，也更稳定。
  const headline = buildWeatherHeadline(weatherInfo)
  const detail = buildWeatherDetail(weatherInfo)
  const hasRain = hasRainInForecast(weatherInfo)

  const dayTemps = weatherInfo.map((item) => item.day_temp)
  const nightTemps = weatherInfo.map((item) => item.night_temp)
  const maxTemp = dayTemps.length ? Math.max(...dayTemps) : null
  const minTemp = nightTemps.length ? Math.min(...nightTemps) : null

  const climateStatus = hasRain ? 'RAIN WATCH' : 'OUTDOOR READY'
  const climateRange =
    maxTemp !== null && minTemp !== null ? `${minTemp}°C - ${maxTemp}°C` : 'WEATHER STABLE'

  const monitorData: MonitorItem[] = weatherInfo.length
    ? [
        { label: '当前日期', value: tripMeta.startDate },
        { label: '白天 / 夜间', value: `${weatherInfo[0].day_weather} / ${weatherInfo[0].night_weather}` },
        { label: '风向 / 风力', value: `${weatherInfo[0].wind_direction} / ${weatherInfo[0].wind_power}` },
        { label: '策略信号', value: hasRain ? 'Rain Watch' : 'Outdoor Priority' }
      ]
    : []

  return (
    <div className={styles.context}>
      <div className={styles.firstrow}>
        <div className={styles.firstcol}>
          <div className={styles.climateHeader}>
            <span className={styles.span1}>CLIMATE CONSOLE</span>
            <div className={styles.climateStatus}>
              <strong>{climateStatus}</strong>
              <small>{climateRange}</small>
            </div>
          </div>

          <div className={styles.climateBody}>
            <p className={styles.climateEyebrow}>Travel weather overview</p>
            <h2>{headline}</h2>
            <p className={styles.climateDetail}>{detail}</p>
          </div>

          <div className={styles.summary2}>
            <div className={styles.summaryCard}>
              <small>TRAVEL WINDOW</small>
              <h3>{getShortDate(tripMeta.startDate)}</h3>
              <p>to {getShortDate(tripMeta.endDate)}</p>
            </div>
            <div className={styles.summaryCard}>
              <small>DAY COUNT</small>
              <h3>{tripMeta.dayCount} DAYS</h3>
              <p>adaptive planning cycle</p>
            </div>
            <div className={styles.summaryCard}>
              <small>TRAVEL CITY</small>
              <h3>{tripMeta.city}</h3>
              <p>primary destination zone</p>
            </div>
          </div>
        </div>

        <div className={styles.secondcol}>
          <span>FORECAST MONITOR</span>
          <div className={styles.monitorList}>
            {monitorData.map((item, index) => (
              <div
                key={item.label}
                className={`${styles.monitorItem} ${index === monitorData.length - 1 ? styles.monitorItemAccent : ''}`}
              >
                <div className={styles.monitorLabel}>{item.label}</div>
                <div className={styles.monitorValue}>{item.value}</div>
              </div>
            ))}
          </div>
        </div>
      </div>

      <div className={styles.secondrow}>
        <div className={styles.firstcol}>
          <span>FORECAST ARRAY</span>
          <h3 className={styles.forecastTitle}>天气总览</h3>
          <p className={styles.forecastIntro}>根据每日天气情况调整户外与室内安排。</p>
          <div className={styles.forecastScroller}>
            <div className={styles.forecastTrack}>
              {weatherInfo.map((item, index) => (
                <div key={item.date} className={styles.forecastCard}>
                  <small>DAY {String(index + 1).padStart(2, '0')}</small>
                  <h3>{getShortDate(item.date)}</h3>
                  <p className={styles.forecastTemp}>
                    {item.day_temp}° / {item.night_temp}°
                  </p>
                  <div className={styles.forecastMeta}>
                    <p>白天: {item.day_weather}</p>
                    <p>夜间: {item.night_weather}</p>
                  </div>
                  <p className={styles.forecastWind}>
                    {item.wind_direction} {item.wind_power}
                  </p>
                </div>
              ))}
            </div>
          </div>
        </div>

        <div className={styles.secondcol}>
          <span>SYSTEM INSIGHT</span>
          <h3 className={styles.insightTitle}>天气驱动建议</h3>
          <p className={styles.insightIntro}>
            先看天气，再决定当天是否优先户外、步行，或者切换到室内景点。
          </p>
          <div className={styles.insightList}>
            {weatherInfo.map((item, index) => (
              <div key={item.date} className={styles.insightItem}>
                <div className={styles.insightDay}>
                  <small>DAY {String(index + 1).padStart(2, '0')}</small>
                  <strong>{getShortDate(item.date)}</strong>
                </div>
                <div className={styles.insightContent}>{item.day_suggestion}</div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
