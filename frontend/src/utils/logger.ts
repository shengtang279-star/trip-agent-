const canLog = import.meta.env.DEV

export const appLogger = {
  info: (...args: unknown[]) => {
    if (canLog) {
      console.info(...args)
    }
  },
  warn: (...args: unknown[]) => {
    if (canLog) {
      console.warn(...args)
    }
  },
  error: (...args: unknown[]) => {
    if (canLog) {
      console.error(...args)
    }
  }
}
