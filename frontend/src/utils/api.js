import { useBootStore } from '../stores/index.js'

const BASE_URL = '/api/method'

export async function apiCall(method, args = {}) {
	const store = useBootStore()
	const csrfToken = store.csrfToken || window.csrf_token

	const response = await fetch(`${BASE_URL}/${method}`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			'X-Frappe-CSRF-Token': csrfToken,
			'Accept': 'application/json',
		},
		credentials: 'include',
		body: JSON.stringify(args),
	})

	if (!response.ok) {
		const errorData = await response.json().catch(() => ({}))
		throw new Error(errorData.message || `HTTP ${response.status}`)
	}

	const data = await response.json()
	if (data.message?.error_code) {
		throw new Error(data.message.message_en || 'Unknown error')
	}

	return data.message || data
}

export async function apiCallRaw(method, args = {}) {
	const response = await fetch(`${BASE_URL}/${method}`, {
		method: 'POST',
		headers: {
			'Content-Type': 'application/json',
			'Accept': 'application/json',
		},
		credentials: 'include',
		body: JSON.stringify(args),
	})
	return response.json()
}
