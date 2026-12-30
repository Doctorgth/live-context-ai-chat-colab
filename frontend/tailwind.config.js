/** @type {import('tailwindcss').Config} */
export default {
  // Настройка путей сканирования шаблонов для автоматической очистки неиспользуемых стилей (PurgeCSS)
  content: [
    "./index.html",
    "./src/**/*.{vue,js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        mantle: 'rgb(var(--color-mantle) / <alpha-value>)',
        crust: 'rgb(var(--color-crust) / <alpha-value>)',
        text: 'rgb(var(--color-text) / <alpha-value>)',
        subtext: 'rgb(var(--color-subtext) / <alpha-value>)',
        accent: 'rgb(var(--color-accent) / <alpha-value>)',
        surface: 'rgb(var(--color-surface) / <alpha-value>)',
        borderLine: 'rgb(var(--color-border) / <alpha-value>)',
        'code-bg': 'rgb(var(--color-code-bg) / <alpha-value>)',
      },
      backgroundColor: {
        base: 'rgb(var(--color-base) / <alpha-value>)',
      },
      borderColor: {
        base: 'rgb(var(--color-base) / <alpha-value>)',
      }
    },
  },
  plugins: [],
}