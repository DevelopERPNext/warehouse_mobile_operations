import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { apiCall } from '../utils/api.js'

export const useBootStore = defineStore('boot', () => {
	const user = ref(null)
	const fullName = ref('')
	const roles = ref([])
	const language = ref('ar')
	const defaults = ref({})
	const settings = ref({})
	const translations = ref({})
	const csrfToken = ref('')
	const loaded = ref(false)
	const error = ref(null)

	const dir = computed(() => (language.value === 'ar' ? 'rtl' : 'ltr'))

	async function load() {
		try {
			const data = await apiCall('warehouse_mobile_operations.wmo.api.mobile.get_boot')
			user.value = data.user
			fullName.value = data.full_name
			roles.value = data.roles
			language.value = data.language || 'ar'
			defaults.value = data.defaults || {}
			settings.value = data.settings || {}
			translations.value = data.translations || {}
			csrfToken.value = data.csrf_token
			loaded.value = true

			if (window.boot_data) {
				language.value = window.boot_data.language || language.value
			}

			document.documentElement.lang = language.value
			document.documentElement.dir = dir.value
		} catch (e) {
			error.value = e
			console.error('Boot load failed', e)
		}
	}

	function setLanguage(lang) {
		language.value = lang
		document.documentElement.lang = lang
		document.documentElement.dir = dir.value
		localStorage.setItem('wmo_language', lang)
	}

	return {
		user, fullName, roles, language, defaults, settings, translations, csrfToken,
		loaded, error, dir, load, setLanguage,
	}
})
