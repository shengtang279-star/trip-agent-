import { useDispatch, useSelector } from 'react-redux'
import styles from './index.module.css'
import type { RootState } from '@/utils/storage'
import type { SplitTripData } from '@/utils/tripDataFormatter'
import type { HotelInfo } from '@/types'
import { useEffect, useState } from 'react'
export const Hotel = () => {

    // 获取酒店信息
    const backendData: SplitTripData = useSelector((state: RootState) => state.backendData)
    const hotel: HotelInfo[] = backendData.hotels
    // 被选择的酒店
    const [selectedIndex, setselectedIndex] = useState<number>(0)
    const selectedHotel: HotelInfo | undefined = hotel[selectedIndex]
    const getHotelImage = (item?: HotelInfo) => item?.image_url
    const selectedHotelImage: string | null | undefined = getHotelImage(selectedHotel)

    const dispatch = useDispatch()

    useEffect(() => {
        if (!selectedHotel?.location) return

        dispatch({
            type: 'routePlan/setHotel',
            payload: {
                name: selectedHotel.name,
                address: selectedHotel.address,
                location: selectedHotel.location,
                type: 'hotel'
            }
        })
    }, [dispatch, selectedHotel])

    return (
        <div className={styles.context}>
            <div className={styles.header}>
                <div>
                    <div className={styles.title}>HOTEL STRATEGY</div>
                    <p>住宿不是选一个点，而是在路线中选择每天的落脚基地</p>
                    <p>系统会结合景点分布、交通压力、换酒店成本和舒适度，判断是否需要分段住宿</p>
                </div>
                <div className={styles.strategyStats}>
                    <div>
                        <small>STAY MODE</small>
                        <strong>SAME HOTEL</strong>
                    </div>
                    <div>
                        <small>SWITCH RISK</small>
                        <strong>MEDIUM</strong>
                    </div>
                    <div>
                        <small>HOTELS</small>
                        <strong>{hotel.length}</strong>
                    </div>
                </div>
            </div>

            <div className={styles.hotel}>
                <div className={styles.hotelOptions}>
                    <div className={styles.sectionTitle}>HOTEL OPTIONS</div>
                    {hotel.map((item, index) => {
                        const imageUrl = getHotelImage(item)

                        return (
                            <article key={item.name} className={styles.hotelCard}>
                                <div className={styles.hotelIndex}>{String(index + 1).padStart(2, '0')}</div>
                                <div
                                    className={styles.hotelCover}
                                    style={imageUrl ? { backgroundImage: `url(${imageUrl})` } : undefined}
                                >
                                    {!imageUrl && <span>HOTEL</span>}
                                </div>

                                <div className={styles.hotelMain}>
                                    <div className={styles.hotelTop}>
                                        <div>
                                            <small>{item.type}</small>
                                            <h3>{item.name}</h3>
                                        </div>
                                        <span onClick={() => setselectedIndex(index)}>
                                                {index === selectedIndex ? 'SELECTED' : 'OPTION'}
                                            </span>
                                    </div>

                                    <p className={styles.hotelAddress}>{item.address}</p>

                                    <div className={styles.hotelMeta}>
                                        <div>
                                            <strong>{item.rating}</strong>
                                            <small>RATING</small>
                                        </div>
                                        <div>
                                            <strong>{item.price_range}</strong>
                                            <small>PRICE</small>
                                        </div>
                                        <div>
                                            <strong>{item.traffic_time_to_core ?? '--'}</strong>
                                            <small>TO CORE</small>
                                        </div>
                                        <div>
                                            <strong>{item.traffic_mode ?? '--'}</strong>
                                            <small>TRAFFIC</small>
                                        </div>
                                    </div>

                                    <p className={styles.hotelReason}>
                                        {item.recommendation_reason ?? '等待住宿策略分析。'}
                                    </p>
                                </div>
                            </article>
                        )
                    })}
                </div>

                <aside className={styles.selectedHotel}>
                    <div className={styles.sectionTitle}>SELECTED HOTEL</div>
                    <div
                        className={styles.selectedCover}
                        style={selectedHotelImage ? { backgroundImage: `url(${selectedHotelImage})` } : undefined}
                    >
                        {!selectedHotelImage && <span>HOTEL</span>}
                    </div>
                    <h3>{selectedHotel?.name ?? '暂无推荐酒店'}</h3>
                    <p>{selectedHotel?.recommendation_reason ?? '等待后端返回酒店推荐理由。'}</p>

                    <div className={styles.selectedBlock}>
                        <small>PROS</small>
                        {(selectedHotel?.pros ?? []).map((item) => (
                            <span key={item}>{item}</span>
                        ))}
                    </div>

                    <div className={styles.selectedBlock}>
                        <small>CONS</small>
                        {(selectedHotel?.cons ?? []).map((item) => (
                            <span key={item}>{item}</span>
                        ))}
                    </div>
                </aside>
            </div>
        </div>
    )
}
