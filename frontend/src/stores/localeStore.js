import { defineStore } from 'pinia';
import { ref } from 'vue';
import ru from '@/locales/ru.js';
import en from '@/locales/en.js';

export const useLocaleStore = defineStore('locale', () => {
  const savedLang = localStorage.getItem('app-lang');
  const defaultLang = savedLang || (navigator.language.startsWith('ru') ? 'ru' : 'en');

  // Устанавливаем язык документа при инициализации стора
  document.documentElement.setAttribute('lang', defaultLang);

  const currentLang = ref(defaultLang);
  const translations = { ru, en };

  function t(key) {
    const keys = key.split('.');
    let obj = translations[currentLang.value];
    for (const k of keys) {
      if (obj && obj[k] !== undefined) {
        obj = obj[k];
      } else {
        return key;
      }
    }
    return obj;
  }

  function toggleLang() {
    const nextLang = currentLang.value === 'ru' ? 'en' : 'ru';
    currentLang.value = nextLang;
    localStorage.setItem('app-lang', nextLang);
    document.documentElement.setAttribute('lang', nextLang);
  }

  return {
    currentLang,
    t,
    toggleLang
  };
});