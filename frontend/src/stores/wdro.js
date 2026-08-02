import { defineStore } from 'pinia'
import { ref } from 'vue'
import { apiCall } from '../utils/api.js'

const DOCTYPE = 'Warehouse Delivery Request Operations'

export const useWdroStore = defineStore('wdro', () => {
	const documents = ref([])
	const currentDoc = ref(null)
	const total = ref(0)
	const loading = ref(false)
	const error = ref(null)

	async function fetchList(params = {}) {
		loading.value = true
		error.value = null
		const append = params.append || false
		delete params.append
		try {
			const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.list_documents', {
				doctype: DOCTYPE,
				...params,
			})
			if (append) {
				documents.value = [...documents.value, ...(result.data || [])]
			} else {
				documents.value = result.data || []
			}
			total.value = result.total || 0
		} catch (e) {
			error.value = e.message
		} finally {
			loading.value = false
		}
	}

	async function fetchOne(name) {
		loading.value = true
		error.value = null
		try {
			const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.get_document', {
				doctype: DOCTYPE,
				name,
			})
			currentDoc.value = result
			return result
		} catch (e) {
			error.value = e.message
			throw e
		} finally {
			loading.value = false
		}
	}

	async function create(payload) {
		error.value = null
		try {
			const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.create_document', {
				doctype: DOCTYPE,
				payload,
			})
			return result
		} catch (e) {
			error.value = e.message
			throw e
		}
	}

	async function update(name, payload) {
		error.value = null
		try {
			const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.update_document', {
				doctype: DOCTYPE,
				name,
				payload,
			})
			return result
		} catch (e) {
			error.value = e.message
			throw e
		}
	}

	async function submit(name) {
		error.value = null
		try {
			const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.submit_document', {
				doctype: DOCTYPE,
				name,
			})
			return result
		} catch (e) {
			error.value = e.message
			throw e
		}
	}

	async function getItemPrice(itemCode, customer, company) {
		error.value = null
		try {
			return await apiCall('warehouse_mobile_operations.wmo.api.mobile.get_item_price', {
				item_code: itemCode,
				customer,
				company,
			})
		} catch (e) {
			error.value = e.message
			return null
		}
	}

	return {
		documents, currentDoc, total, loading, error,
		fetchList, fetchOne, create, update, submit, getItemPrice,
	}
})
