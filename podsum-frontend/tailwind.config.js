/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{js,ts,jsx,tsx}'],
  theme: { extend: {
    fontFamily: { sans: ['DM Sans', 'sans-serif'], display: ['Space Grotesk', 'sans-serif'] },
    colors: { ink: '#090b10', panel: '#11151d', line: '#252b36', muted: '#929baa', accent: '#b7f36b', violet: '#a78bfa' },
    boxShadow: { glow: '0 0 60px rgba(183,243,107,.12)' }
  }},
  plugins: []
}
