import { useBootStore } from '../stores/index.js'

const BASE_URL = '/api/method'

function getErrorMessage(data) {
	const msg = data.message || data
	if (!msg) return null

	if (typeof msg === 'object') {
		return msg.message_en || msg.message_ar || msg.error_message || null
	}
	if (typeof msg === 'string') {
		return msg || null
	}
	return null
}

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

	const data = await response.json().catch(() => ({}))

	if (!response.ok) {
		const errorObj = data.message || {}
		const message = getErrorMessage(data) || data._error_message || `HTTP ${response.status}`
		const err = new Error(typeof message === 'string' ? message : String(message))
		if (errorObj && typeof errorObj === 'object' && errorObj.message_ar) {
			err.message_ar = errorObj.message_ar
		}
		throw err
	}

	const msg = data.message || data
	if (msg && typeof msg === 'object' && msg.error_code) {
		const err = new Error(msg.message_en || msg.message_ar || 'Unknown error')
		if (msg.message_ar) {
			err.message_ar = msg.message_ar
		}
		throw err
	}

	return msg || data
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
