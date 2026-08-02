const messages = {
	ar: {},
	en: {},
}

export function setMessages(lang, msgs) {
	messages[lang] = msgs
}

export function t(key, lang = 'ar') {
	return messages[lang]?.[key] || messages['en']?.[key] || key
}

export function useI18n() {
	const store = null // injected via boot store
	return {
		t: (key) => {
			try {
				const { useBootStore } = await_import('../stores/index.js')
				const store = useBootStore()
				return messages[store.language]?.[key] || messages['en']?.[key] || key
			} catch {
				return key
			}
		},
	}
}
