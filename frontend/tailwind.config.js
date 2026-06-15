/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: {
    extend: {
      colors: {
        sentinel: {
          bg: '#0f172a',
          card: '#1e293b',
          primary: '#3b82f6',
          danger: '#ef4444',
          warning: '#f59e0b',
          success: '#10b981',
          info: '#06b6d4',
          text: '#f8fafc',
          muted: '#94a3b8',
          border: '#334155',
        },
      },
    },
  },
  plugins: [],
};
