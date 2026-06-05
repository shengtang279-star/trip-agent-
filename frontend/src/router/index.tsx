import { lazy, Suspense } from 'react'
import type { ReactNode } from 'react'
import { RouterProvider, createBrowserRouter } from 'react-router-dom'

const Home = lazy(() => import('@/pages/login/index'))
const HomePage = lazy(() => import('@/pages/homepage/HomePage'))
const ResultPage = lazy(() => import('@/pages/resultpage/ResultPage'))
const SafeCenter = lazy(() =>
  import('@/pages/homepage/safeCenter/index').then((module) => ({ default: module.SafeCenter }))
)
const AccountSettings = lazy(() =>
  import('@/pages/homepage/accountSettings/index').then((module) => ({ default: module.AccountSettings }))
)
const TripHistory = lazy(() =>
  import('@/pages/homepage/tripHistory/index').then((module) => ({ default: module.TripHistory }))
)
const Rag = lazy(() =>
  import('@/pages/homepage/rag').then((module) => ({ default: module.Rag }))
)

const RouteFallback = () => (
  <div style={{ minHeight: '100vh', display: 'grid', placeItems: 'center' }}>
    <span>页面加载中...</span>
  </div>
)

const withSuspense = (element: ReactNode) => (
  <Suspense fallback={<RouteFallback />}>{element}</Suspense>
)

const router = createBrowserRouter([
  {
    path: '/',
    element: withSuspense(<Home />)
  },
  {
    path: '/result',
    element: withSuspense(<ResultPage />)
  },
  {
    path: '/trip',
    element: withSuspense(<HomePage />)
  },
  {
    path: '/safe',
    element: withSuspense(<SafeCenter />)
  },
  {
    path: '/account',
    element: withSuspense(<AccountSettings />)
  },
  {
    path: '/trip-history',
    element: withSuspense(<TripHistory />)
  },
  {
    path: '/rag',
    element: withSuspense(<Rag />)
  }
])

const Router = () => {
  return <RouterProvider router={router} />
}

export default Router
