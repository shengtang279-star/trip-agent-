const defaultApiBaseUrl = 'http://127.0.0.1:8000'

// Centralize frontend runtime configuration so API and map integrations do not
// each hardcode their own env lookups and fallback values.
export const APP_CONFIG = {
  apiBaseUrl: import.meta.env.VITE_API_BASE_URL || defaultApiBaseUrl,
  amapWebJsKey: import.meta.env.VITE_AMAP_WEB_JS_KEY || ''
}
