import type { Config } from 'tailwindcss'

const config: Config = {
  content: ['./src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: {
        fire: {
          safe: '#22c55e',
          low: '#eab308',
          medium: '#f97316',
          high: '#ef4444',
          critical: '#991b1b',
        },
      },
    },
  },
  plugins: [],
}
export default config
