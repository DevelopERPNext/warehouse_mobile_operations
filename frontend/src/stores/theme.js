import { defineStore } from 'pinia'
import { ref } from 'vue'

export const useThemeStore = defineStore('theme', () => {
	const darkMode = ref(localStorage.getItem('wmo_theme') === 'dark')

	function setDarkMode(val) {
		darkMode.value = val
		localStorage.setItem('wmo_theme', val ? 'dark' : 'light')
		document.documentElement.classList.toggle('dark', val)
	}

	function toggle() {
		setDarkMode(!darkMode.value)
	}

	function init() {
		setDarkMode(darkMode.value)
	}

	return { darkMode, setDarkMode, toggle, init }
})
