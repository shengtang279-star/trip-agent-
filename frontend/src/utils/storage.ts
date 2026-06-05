import { configureStore } from "@reduxjs/toolkit";
import backendData from "./backendDataSlice";
import { routePlanInfo } from './routePlanInfo'

const store = configureStore({
    reducer:{
        backendData:backendData.reducer,
        routePlan: routePlanInfo.reducer
    }
})
// 取 store.getState 这个函数的返回值类型
export type RootState = ReturnType<typeof store.getState>
// 表示这个项目里 dispatch 函数的类型
export type AppDispatch = typeof store.dispatch
export default store
