import { useRef } from "react"
import { useEffect, useState } from "react"

export const useCalcHeight = () => {
    const calcRef = useRef<HTMLDivElement | null>(null)
    const [distance, setDistance] = useState<number>(0)

    useEffect(() => {
        // 计算元素顶部到浏览器视图底部的距离
        const calcDistance = (element: HTMLElement) => {
        const rect = element.getBoundingClientRect()
        // 视口高度
        const viewHeight: number = window.innerHeight
        // 元素顶部到视口底部的距离
        const distanceToBottom: number = viewHeight - rect.top
        setDistance(distanceToBottom)
    }
        calcDistance(calcRef.current!)
    })
    return {calcRef, distance}
}

