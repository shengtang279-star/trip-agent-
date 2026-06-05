import type { RouteDay, RouteNodeInput, SelectedHotel, SelectedItem } from '@/types/index'
import { createSlice, type PayloadAction } from '@reduxjs/toolkit'

export interface RoutePlanState {
    attractions: SelectedItem[][]
    hotel: SelectedHotel | Record<string, never>
    meals: RouteNodeInput[]
    routeDays: RouteDay[]
}

const initialState: RoutePlanState = {
    attractions: [],
    hotel: {},
    meals: [],
    routeDays: []
}

export const routePlanInfo = createSlice({
    name: 'routePlan',
    initialState,
    reducers: {
        setAttractions: function (state, action: PayloadAction<SelectedItem[][]>) {
            state.attractions = action.payload
        },
        setHotel: function (state, action: PayloadAction<SelectedHotel | Record<string, never>>) {
            state.hotel = action.payload
        },
        setMeals: function (state, action: PayloadAction<RouteNodeInput[]>) {
            state.meals = action.payload
        },
        // 路线规划完成后，把每天的路线结果放进 Redux，供导出和其他组件复用
        setRouteDays: function (state, action: PayloadAction<RouteDay[]>) {
            state.routeDays = action.payload
        }
    }
})

export const { setAttractions, setHotel, setMeals, setRouteDays } = routePlanInfo.actions
