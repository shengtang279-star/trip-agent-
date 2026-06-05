import { useCallback, useEffect, useRef, useState } from 'react'
import { message } from 'antd'
import styles from './index.module.css'
import AMapLoader from '@amap/amap-jsapi-loader'
import { useDispatch, useSelector } from 'react-redux'
import type { RootState } from '@/utils/storage'
import type { RoutePlanState } from '@/utils/routePlanInfo'
import type {
    RouteDay,
    RouteNode,
    RoutePlanRequest,
    RoutePlanResponse,
    RouteSegment,
    SelectedItem
} from '@/types'
import { routePlan } from '@/service/request'
import { APP_CONFIG } from '@/config/env'
import type { SplitTripData, TripMetaData } from '@/utils/tripDataFormatter.ts'
import { appLogger } from '@/utils/logger'
import { getRequestErrorMessage } from '@/utils/requestError'

type MapOverlay = unknown
type MapMarker = MapOverlay & {
    setIcon: (icon: MapOverlay) => void
}
type MapInstance = {
    add: (items: MapOverlay | MapOverlay[]) => void
    remove: (items: MapOverlay[]) => void
    resize: () => void
    destroy: () => void
    setFitView: (items: MapOverlay[], immediately?: boolean, padding?: [number, number, number, number]) => void
}
type AMapConstructor<T> = new (...args: unknown[]) => T
type AMapNamespace = {
    Map: AMapConstructor<MapInstance>
    Marker: new (options: Record<string, unknown>) => MapMarker
    Icon: AMapConstructor<MapOverlay>
    Size: AMapConstructor<MapOverlay>
    Pixel: AMapConstructor<MapOverlay>
    Polyline: AMapConstructor<MapOverlay>
}

export const Map = ({ isVisible = true }: { isVisible?: boolean }) => {
    // 地图最终会挂载到这个 div 容器里
    const mapRef = useRef<HTMLDivElement | null>(null)
    const mapCardRef = useRef<HTMLDivElement | null>(null)
    // 保存高德地图实例，后续绘制 marker 和 polyline 都依赖它
    const mapInstanceRef = useRef<MapInstance | null>(null)
    // 保存当前绘制到地图上的覆盖物，切换天数或重新请求时要清理
    const overlaysRef = useRef<MapOverlay[]>([])

    // 读取用户已经选择好的景点和酒店
    const routePlanState: RoutePlanState = useSelector((state: RootState) => state.routePlan)
    const attractions: SelectedItem[][] = routePlanState.attractions
    const hotel: RoutePlanState['hotel'] = routePlanState.hotel

    // 读取基础行程信息，用于组装路线请求
    const backendData: SplitTripData = useSelector((state: RootState) => state.backendData)
    const tripMeta: TripMetaData = backendData.tripMeta

    // 保存后端返回的路线结果，以及当前显示的是第几天
    const [routeDays, setRouteDays] = useState<RouteDay[]>([])
    const [activeDayIndex, setActiveDayIndex] = useState<number>(0)
    // 用 state 标记地图是否已经准备完成，避免 ref 变化时无法触发重新绘制
    const [mapReady, setMapReady] = useState(false)
    // 用户修改景点或酒店后，路线会重新请求；这里用来给地图区域一个明确反馈
    const [isRouteLoading, setIsRouteLoading] = useState(false)

    const dispatch = useDispatch()

    // 把后端返回的 polyline 字符串转成高德地图需要的坐标数组
    const parsePolyline = useCallback((polyline: string): [number, number][] => {
        if (!polyline) return []

        return polyline
            .split(';')
            .map((point) => point.trim())
            .filter(Boolean)
            .map((point) => {
                const [longitude, latitude] = point.split(',').map(Number)
                return [longitude, latitude] as [number, number]
            })
            .filter(([longitude, latitude]) => !Number.isNaN(longitude) && !Number.isNaN(latitude))
    }, [])

    // 每次重绘前，先把上一轮的 marker / polyline 清掉
    const clearMapOverlays = useCallback(() => {
        if (!mapInstanceRef.current || !overlaysRef.current.length) return
        mapInstanceRef.current.remove(overlaysRef.current)
        overlaysRef.current = []
    }, [])

    const getNodeLabel = useCallback((node: RouteNode, index: number) => {
        const nodeClass = node.node_type === 'hotel' ? styles.hotelLabel : styles.attractionLabel
        return `<div class="${styles.nodeLabel} ${nodeClass}">
            <span>${String(index + 1).padStart(2, '0')}</span>
            <strong>${node.name}</strong>
        </div>`
    }, [])

    // 根据节点绘制 marker，酒店和景点用不同颜色区分
    const renderDayNodes = useCallback((AMap: AMapNamespace, nodes: RouteNode[]) => {
        const mapInstance = mapInstanceRef.current
        if (!mapInstance) return

        const markers = nodes.map((node, index) => {
            const marker = new AMap.Marker({
                position: [node.location.longitude, node.location.latitude],
                title: node.name,
                label: {
                    content: getNodeLabel(node, index),
                    direction: 'top',
                    offset: new AMap.Pixel(0, -8)
                }
            })

            marker.setIcon(
                new AMap.Icon({
                    size: new AMap.Size(14, 14),
                    image:
                        node.node_type === 'hotel'
                            ? 'https://webapi.amap.com/theme/v1.3/markers/n/mark_bs.png'
                            : 'https://webapi.amap.com/theme/v1.3/markers/n/mark_rs.png',
                    imageSize: new AMap.Size(14, 14)
                })
            )

            return marker
        })

        overlaysRef.current.push(...markers)
        mapInstance.add(markers)
    }, [getNodeLabel])

    const getSegmentStyle = useCallback((index: number, total: number) => {
        const isReturn = index === total - 1

        return {
            strokeColor: isReturn ? '#ff8a3d' : index % 2 === 0 ? '#1f7aff' : '#13c2c2',
            strokeStyle: isReturn ? 'dashed' : 'solid',
            strokeWeight: isReturn ? 5 : 6,
            strokeOpacity: isReturn ? 0.86 : 0.94,
            zIndex: isReturn ? 42 : 48
        }
    }, [])

    // 根据真实 polyline 绘制每天的路线
    const renderDaySegments = useCallback((AMap: AMapNamespace, segments: RouteSegment[]) => {
        const mapInstance = mapInstanceRef.current
        if (!mapInstance) return

        const polylines = segments
            .map((segment, index) => {
                const path = parsePolyline(segment.polyline)
                if (!path.length) return null
                const segmentStyle = getSegmentStyle(index, segments.length)

                return new AMap.Polyline({
                    path,
                    ...segmentStyle,
                    lineJoin: 'round',
                    lineCap: 'round'
                })
            })
            .filter((polyline): polyline is MapOverlay => Boolean(polyline))

        if (!polylines.length) return

        overlaysRef.current.push(...polylines)
        mapInstance.add(polylines)
    }, [getSegmentStyle, parsePolyline])

    useEffect(() => {
        // 只在当前步骤真正显示时初始化地图，避免在隐藏容器里过早挂载
        if (!isVisible) return

        // 地图实例已经存在时，不重复创建，只在切回来时同步一次尺寸
        if (mapInstanceRef.current) {
            requestAnimationFrame(() => {
                mapInstanceRef.current?.resize()
            })
            return
        }

        const initMap = async (): Promise<void> => {
            // 动态加载高德 JS API，完成后再创建地图实例
            const AMap = await AMapLoader.load({
                key: APP_CONFIG.amapWebJsKey,
                version: '2.0'
            })

            if (!mapRef.current) return

            mapInstanceRef.current = new AMap.Map(mapRef.current, {
                zoom: 11,
                center: [106.630153, 26.647661]
            })

            // 用状态告诉后面的路线绘制 effect：地图已经可用
            setMapReady(true)

            requestAnimationFrame(() => {
                mapInstanceRef.current?.resize()
            })
        }

        void initMap()
    }, [isVisible])

    // 组件卸载时销毁地图实例，清理资源
    useEffect(() => {
        return () => {
            clearMapOverlays()
            if (mapInstanceRef.current) {
                mapInstanceRef.current.destroy()
                mapInstanceRef.current = null
            }
        }
    }, [clearMapOverlays])

    useEffect(() => {
        if (!mapCardRef.current) return

        const resizeObserver = new ResizeObserver(() => {
            mapInstanceRef.current?.resize()
        })

        resizeObserver.observe(mapCardRef.current)

        return () => {
            resizeObserver.disconnect()
        }
    }, [])

    useEffect(() => {
        const hasHotel = typeof hotel === 'object' && hotel !== null && Object.keys(hotel).length > 0
        const hasAttractions = attractions.some((day) => day.length > 0)

        if (!tripMeta.city || !hasHotel || !hasAttractions) return

        const fetchRouteData = async () => {
            try {
                // 请求开始时先显示地图局部加载态，让用户知道正在重新规划
                setIsRouteLoading(true)

                const selectedInfo: RoutePlanRequest = {
                    city: tripMeta.city,
                    start_date: tripMeta.startDate,
                    end_date: tripMeta.endDate,
                    attractions,
                    hotel
                }

                const data: RoutePlanResponse = await routePlan(selectedInfo)
                setRouteDays(data.data?.days ?? [])
                setActiveDayIndex(0)

                dispatch({
                    type:'routePlan/setRouteDays',
                    payload: data.data?.days ?? []
                })

            } catch (error: unknown) {
                const detail = typeof error === 'object' && error !== null && 'response' in error
                    ? (error as { response?: { data?: unknown } }).response?.data
                    : error
                appLogger.error('route request failed detail:', detail)
                message.error(getRequestErrorMessage(error, '路线规划失败，请稍后重试'))
                setRouteDays([])
            } finally {
                setIsRouteLoading(false)
            }
        }

        void fetchRouteData()
    }, [tripMeta.city, tripMeta.startDate, tripMeta.endDate, attractions, hotel, dispatch])

    useEffect(() => {
        const drawRoute = async () => {
            // 路线绘制必须等地图和数据都准备好，否则这次 effect 会直接白跑
            if (!isVisible || !mapReady || !mapInstanceRef.current || !routeDays.length) return

            const activeDay = routeDays[activeDayIndex]
            if (!activeDay) return

            const AMap = await AMapLoader.load({
                key: APP_CONFIG.amapWebJsKey,
                version: '2.0'
            })

            clearMapOverlays()
            // 切换路线前先同步一次地图尺寸，避免容器变化后只显示局部瓦片
            const mapInstance = mapInstanceRef.current
            if (!mapInstance) return

            mapInstance.resize()
            renderDayNodes(AMap, activeDay.nodes)
            renderDaySegments(AMap, activeDay.segments)
            mapInstance.setFitView(overlaysRef.current, false, [40, 40, 40, 40])
        }

        void drawRoute()
    }, [activeDayIndex, clearMapOverlays, isVisible, mapReady, renderDayNodes, renderDaySegments, routeDays])

    return (
        <div className={styles.wrapper}>
            {routeDays.length > 0 && routeDays[activeDayIndex] && (
                <div className={styles.panel}>
                    <div className={styles.panelTitle}>
                        <small>ROUTE PLAN</small>
                        <strong>{routeDays[activeDayIndex].route_summary}</strong>
                    </div>

                    <div className={styles.panelMeta}>
                        <div className={styles.metaItem}>
                            <small>MODE</small>
                            <strong>{routeDays[activeDayIndex].transportation_mode}</strong>
                        </div>
                        <div className={styles.metaItem}>
                            <small>DISTANCE</small>
                            <strong>{routeDays[activeDayIndex].total_distance} m</strong>
                        </div>
                        <div className={styles.metaItem}>
                            <small>DURATION</small>
                            <strong>{routeDays[activeDayIndex].total_duration} min</strong>
                        </div>
                    </div>
                </div>
            )}

            {routeDays.length > 0 && (
                <div className={styles.days}>
                    {routeDays.map((day) => (
                        <button
                            key={day.day_index}
                            type="button"
                            className={`${styles.dayButton} ${day.day_index === activeDayIndex ? styles.dayButtonActive : ''}`}
                            onClick={() => setActiveDayIndex(day.day_index)}
                        >
                            DAY {day.day_index + 1}
                        </button>
                    ))}
                </div>
            )}

            <div ref={mapCardRef} className={styles.mapCard}>
                {isRouteLoading && (
                    <div className={styles.mapLoading}>
                        <div className={styles.mapLoadingInner}>
                            <span className={styles.mapLoadingDot} />
                            <strong>正在重新规划路线</strong>
                            <small>景点或酒店变更后，地图正在同步最新结果</small>
                        </div>
                    </div>
                )}

                <div className={styles.legend}>
                    <span><i className={styles.outboundLine} />游玩路线</span>
                    <span><i className={styles.returnLine} />返回酒店</span>
                </div>
                <div ref={mapRef} className={styles.map} />
            </div>
        </div>
    )
}
