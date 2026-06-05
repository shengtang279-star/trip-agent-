import { useState } from 'react'
import { message } from 'antd'
import { useSelector } from 'react-redux'
import styles from './ResultPage.module.css'
import type { Budget, ComponentItem, SelectedHotel, SelectedItem, StepItem } from '../../types'
import { Attractions } from './attractions/index.tsx'
import { Hotel } from './hotel/index.tsx'
import { Weather } from './weather/index.tsx'
import type { RootState } from '../../utils/storage'
import type { TripMetaData } from '@/utils/tripDataFormatter'
import { useCalcHeight } from '@/hooks/useCalcHeight.ts'
import { Map } from '@/pages/resultpage/map/index.tsx'
import { TravelSummary } from '@/pages/resultpage/summary/index.tsx'
import { useNavigate } from 'react-router-dom'
import { buildExportTripPlanData } from '@/utils/exportTripPlan.ts'
import type { ExportTripPlanData, RouteDay } from '@/types'
import { exportPlan } from '@/service/request.ts'
import { appLogger } from '@/utils/logger'
import { getRequestErrorMessage } from '@/utils/requestError'

const Header = ({
  activeStepId,
  setActiveStepId,
  onExportPlan
}: {
  activeStepId: string
  setActiveStepId: React.Dispatch<React.SetStateAction<string>>
  onExportPlan: () => void
}) => {

  const navigate = useNavigate()
  const date: string = new Date().toLocaleDateString()

  const steps: StepItem[] = [
    { id: 'weather', title: 'Weather', subtitle: '天气概况' },
    { id: 'spots', title: 'Attractions', subtitle: '景点选择' },
    { id: 'hotel', title: 'Hotel', subtitle: '酒店选择' },
    { id: 'map', title: 'Map', subtitle: '路线规划' },
    { id: 'travelSummary', title: 'Summary', subtitle: '最终计划' }
  ]

  return (
    <header className={styles.topbar}>
      <div className={styles.brand}>
        <small>ADAPTIVE SCENIC SYSTEM</small>
        <strong>Trip Planner / Beijing</strong>
        <strong>{date}</strong>
      </div>

      <div className={styles.steps}>
        {steps.map((step, index) => (
          <button
            key={step.id}
            className={`${styles.step} ${activeStepId === step.id ? styles.stepActive : ''}`}
            type="button"
            onClick={() => setActiveStepId(step.id)}
          >
            <small>STEP {String(index + 1).padStart(2, '0')}</small>
            <strong>{step.title}</strong>
            <span>{step.subtitle}</span>
          </button>
        ))}
      </div>

      <div className={styles.topActions}>
        <button className={styles.ghostBtn} 
        type="button"
        onClick={()=>navigate('/')}>
          BACK
        </button>
        <button className={styles.primaryBtn} type="button" onClick={onExportPlan}>
          Export Plan
        </button>
      </div>
    </header>
  )
}

const Context = ({ activeStepId }: { activeStepId: string }) => {
  const components: ComponentItem[] = [
    { id: 'weather', component: Weather },
    { id: 'hotel', component: Hotel },
    { id: 'spots', component: Attractions },
    { id: 'map', component: Map },
    { id: 'travelSummary', component: TravelSummary }
  ]

  return (
    <div className={styles.detail}>
      {components.map((item) => (
        <div key={item.id} style={{ display: item.id === activeStepId ? '' : 'none' }}>
          <item.component isVisible={item.id === activeStepId} />
        </div>
      ))}
    </div>
  )
}

const isSelectedHotel = (hotel: SelectedHotel | Record<string, never>): hotel is SelectedHotel =>
  'name' in hotel && typeof hotel.name === 'string'

const Summary = () => {
  // 从redux获取数据
  const backendData = useSelector((state: RootState) => state.backendData)
  // 景点
  const selectedAttractions: SelectedItem[][] = useSelector((state: RootState) => state.routePlan.attractions)
  // 酒店
  const selectHotel = useSelector((state: RootState) => state.routePlan.hotel)
  // 元数据
  const tripMeta: TripMetaData = backendData.tripMeta
  // 开销
  const budget: Budget | null = backendData.summary.budget
  // 天气
  const weatherInfo = backendData.weather
  const selectedAttractionTotal = selectedAttractions.reduce((total, day) => total + day.length, 0)
  const hasSelectedHotel = isSelectedHotel(selectHotel)

  return (
    <aside className={styles.summary}>
      <div className={styles.title}>MEMORY CORE</div>

      <div className={styles.draft}>
        <p className={styles.draftStatus}>实时草稿</p>
        <p className={styles.draftAction}>保存</p>
      </div>

      <div className={styles.asideList}>
        <div className={styles.asideFirstItem}>
          <small className={styles.asideCardTitle}>BASE DATA</small>
          <p className={styles.baseCity}>{tripMeta.city}</p>
          <p className={styles.baseRange}>
            {tripMeta.startDate} - {tripMeta.endDate}
          </p>
          <p className={styles.baseBudget}>预算：{budget?.total ?? '--'}</p>
        </div>

        <div className={styles.asideSecondItem}>
          <small className={styles.asideCardTitle}>WEATHER DECISION</small>
          <div className={styles.weatherDecisionList}>
            {weatherInfo.map((item) => (
              <div key={item.date} className={styles.weatherDecisionItem}>
                <strong>{item.date}</strong>
                <p>{item.day_weather} / {item.night_weather}</p>
              </div>
            ))}
          </div>
        </div>

        <div className={styles.asideThirdItem}>
          <div className={styles.selectedDraftHeader}>
            <small className={styles.asideCardTitle}>SELECTED SPOTS</small>
            <span>{selectedAttractionTotal} 个</span>
          </div>

          {selectedAttractionTotal > 0 ? (
            <div className={styles.selectedDayList}>
              {selectedAttractions.map((day, dayIndex) => (
                <div key={dayIndex} className={styles.selectedDayBlock}>
                  <strong>DAY {String(dayIndex + 1).padStart(2, '0')}</strong>
                  <div className={styles.selectedSpotList}>
                    {day.length > 0 ? (
                      day.map((item) => (
                        <span key={item.poi_id} className={styles.selectedSpotChip}>
                          {item.name}
                        </span>
                      ))
                    ) : (
                      <p className={styles.emptyText}>暂无选择</p>
                    )}
                  </div>
                </div>
              ))}
            </div>
          ) : (
            <p className={styles.emptyText}>还没有选择景点</p>
          )}
        </div>

        <div className={styles.asideFourthItem}>
          <small className={styles.asideCardTitle}>SELECTED HOTEL</small>
          {hasSelectedHotel ? (
            <div className={styles.selectedHotelBox}>
              <strong>{selectHotel.name}</strong>
              <p>{selectHotel.address}</p>
              <span>{selectHotel.type}</span>
            </div>
          ) : (
            <p className={styles.emptyText}>还没有选择酒店</p>
          )}
        </div>
      </div>
    </aside>
  )
}

function ResultPage() {
  const [activeStepId, setActiveStepId] = useState<string>('weather')
  const { calcRef, distance } = useCalcHeight()

  // 这里把“导出旅游计划”需要的核心数据一次性从 Redux 取齐。
  // 后面无论导出 PDF、打印版还是别的格式，都优先基于这组数据来组装。
  const backendData = useSelector((state: RootState) => state.backendData)
  const selectedAttractions: SelectedItem[][] = useSelector((state: RootState) => state.routePlan.attractions)
  const selectedHotel = useSelector((state: RootState) => state.routePlan.hotel)
  const routeDays: RouteDay[] = useSelector((state: RootState) => state.routePlan.routeDays)

  const handleExportPlan = async () => {
    // 先把页面里分散的数据整理成一份标准导出对象。
    // 这一步只负责“准备导出数据”，暂时还不直接生成 PDF。
    const exportData: ExportTripPlanData = buildExportTripPlanData({
      backendData,
      selectedAttractions,
      selectedHotel,
      routeDays
    })
    appLogger.info('导出旅游计划数据:', exportData)

    try {
      const pdfBlob: Blob = await exportPlan(exportData)
      // 给这份 PDF 临时生成一个本地访问地址
      const url: string = window.URL.createObjectURL(pdfBlob)
      // 创建一个隐藏的链接，模拟点击下载 PDF 文件，生成一个a标签
      const link: HTMLAnchorElement = document.createElement('a')
      // 把刚才生成的临时 PDF 地址挂到这个链接上
      link.href = url
      // 如果不写 download，浏览器可能会直接尝试预览 PDF，而不是下载
      link.download = 'trip_plan.pdf'
      document.body.appendChild(link)
      link.click()
      // 下载完成后清理这个临时链接和 URL 对象
      document.body.removeChild(link)
      window.URL.revokeObjectURL(url)
    } catch(error) {
      appLogger.error("导出请求失败：", error)
      message.error(getRequestErrorMessage(error, '导出失败，请稍后重试'))
    }
  }

  return (
    <div className={styles.page}>
      <Header
        activeStepId={activeStepId}
        setActiveStepId={setActiveStepId}
        onExportPlan={handleExportPlan}
      />
      <div className={styles.context} ref={calcRef}
      style={{height:`${distance}px`}}>
        <Context activeStepId={activeStepId} />
        <Summary />
      </div>
    </div>
  )
}

export default ResultPage
