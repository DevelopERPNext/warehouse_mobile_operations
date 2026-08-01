import { defineStore } from 'pinia'
import { ref, computed } from 'vue'

export const useLanguageStore = defineStore('language', () => {
	const lang = ref(localStorage.getItem('wmo_language') || 'ar')

	const dir = computed(() => (lang.value === 'ar' ? 'rtl' : 'ltr'))

	function setLanguage(l) {
		lang.value = l
		localStorage.setItem('wmo_language', l)
		document.documentElement.lang = l
		document.documentElement.dir = dir.value
	}

	function toggle() {
		setLanguage(lang.value === 'ar' ? 'en' : 'ar')
	}

	return { lang, dir, setLanguage, toggle }
})
