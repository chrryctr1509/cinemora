import type { Config } from 'tailwindcss'

export default <Partial<Config>>{
  theme: {
    extend: {
      colors: {
        ink: { 950: '#07070a', 900: '#0d0d12', 800: '#14141b', 700: '#1d1d27' },
        crimson: { 400: '#e0344f', 500: '#c8102e', 600: '#a00d25', 700: '#7a0a1c' },
      },
      fontFamily: { sans: ['Inter', 'ui-sans-serif', 'system-ui', 'sans-serif'] },
    },
  },
}
