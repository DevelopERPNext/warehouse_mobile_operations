<template>
	<div class="min-h-screen bg-gray-50 dark:bg-gray-900">
		<header class="bg-white dark:bg-gray-800 border-b dark:border-gray-700 px-4 py-3 flex items-center justify-between">
			<div class="flex items-center">
				<button @click="goBack" class="text-blue-600 dark:text-blue-400 ml-3">
					<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
					</svg>
				</button>
				<h1 class="text-lg font-semibold dark:text-white">{{ isEdit ? 'Edit / تعديل' : 'New Delivery / صرف جديد' }}</h1>
			</div>
			<button @click="themeStore.toggle" class="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition">
				<svg v-if="!themeStore.darkMode" class="w-6 h-6 text-gray-600 dark:text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
					<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
				</svg>
				<svg v-else class="w-6 h-6 text-gray-600 dark:text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
					<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
				</svg>
			</button>
		</header>

		<main class="p-4 max-w-lg mx-auto space-y-4">
			<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4 space-y-4">
				<div>
					<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Company</label>
					<input v-model="form.company" class="w-full px-3 py-2 border dark:border-gray-600 rounded-lg text-sm dark:bg-gray-700 dark:text-gray-200" readonly />
				</div>

				<div>
					<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Customer</label>
					<LinkSheet
						v-model="form.customer"
						:doctype="'Customer'"
						placeholder="Select customer..."
						title="Customer"
						@select="onCustomerSelect"
					/>
				</div>

				<div>
					<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Warehouse</label>
					<LinkSheet
						v-model="form.warehouse"
						:doctype="'Warehouse'"
						placeholder="Select warehouse..."
						title="Warehouse"
						:filters="{ is_group: 0, disabled: 0 }"
					/>
				</div>

				<div>
					<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">Sales Order (optional)</label>
					<LinkSheet
						v-model="form.against_sales_order"
						:doctype="'Sales Order'"
						placeholder="Select sales order..."
						title="Sales Order"
					/>
				</div>
			</div>

			<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4">
				<div class="flex items-center justify-between mb-3">
					<h3 class="font-semibold dark:text-white">Scan / المسح</h3>
					<button @click="showScanner = !showScanner" class="text-blue-600 dark:text-blue-400 text-sm">
						{{ showScanner ? 'Close' : 'Camera' }} 📷
					</button>
				</div>

				<CameraScanner
					v-if="showScanner"
					@scanned="handleScan"
					@close="showScanner = false"
				/>

				<div class="flex gap-2 mt-2">
					<input
						v-model="manualBarcode"
						@keyup.enter="handleScan(manualBarcode)"
						type="text"
						placeholder="Scan..."
						class="flex-1 px-3 py-2 border dark:border-gray-600 rounded-lg text-sm dark:bg-gray-700 dark:text-gray-200"
					/>
					<button @click="handleScan(manualBarcode)" class="px-4 py-2 bg-gray-100 dark:bg-gray-700 dark:text-gray-200 rounded-lg text-sm">
						Add
					</button>
				</div>
			</div>

			<div v-if="form.items.length > 0" class="space-y-3">
				<h3 class="font-semibold px-1 dark:text-white">Items ({{ form.items.length }})</h3>
				<ItemCard
					v-for="(item, index) in form.items"
					:key="index"
					:item="item"
					:show-rate="true"
					:show-amount="true"
					@update:qty="updateItem(index, $event)"
					@remove="removeItem(index)"
				/>
			</div>

			<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4 space-y-2">
				<div class="flex justify-between items-center">
					<span class="text-sm text-gray-500 dark:text-gray-400">Total Qty</span>
					<span class="font-bold text-lg dark:text-white">{{ totalQty }}</span>
				</div>
				<div class="flex justify-between items-center">
					<span class="text-sm text-gray-500 dark:text-gray-400">Grand Total</span>
					<span class="font-bold text-lg dark:text-white">{{ currency }} {{ grandTotal }}</span>
				</div>
			</div>

			<div v-if="error" class="bg-red-50 dark:bg-red-900 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-200 px-4 py-3 rounded-lg text-sm">
				{{ error }}
			</div>

			<div class="flex gap-3">
				<button
					@click="saveDraft"
					:disabled="submitting"
					class="flex-1 py-3 bg-gray-800 dark:bg-gray-600 text-white rounded-lg font-medium disabled:opacity-50"
				>
					{{ submitting ? 'Saving...' : 'Save / حفظ' }}
				</button>
				<button
					@click="submitDoc"
					:disabled="submitting"
					class="flex-1 py-3 bg-blue-600 text-white rounded-lg font-medium disabled:opacity-50"
				>
					{{ submitting ? 'Submitting...' : 'Submit / اعتماد' }}
				</button>
			</div>
		</main>
	</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useBootStore } from '../../stores/index.js'
import { useThemeStore } from '../../stores/theme.js'
import { useWdroStore } from '../../stores/wdro.js'
import { apiCall } from '../../utils/api.js'
import LinkSheet from '../../components/LinkSheet.vue'
import CameraScanner from '../../components/CameraScanner.vue'
import ItemCard from '../../components/ItemCard.vue'

const route = useRoute()
const router = useRouter()
const bootStore = useBootStore()
const themeStore = useThemeStore()
const store = useWdroStore()

const isEdit = computed(() => route.params.id && route.name === 'WDROEdit')
const submitting = ref(false)
const showScanner = ref(false)
const manualBarcode = ref('')
const error = ref('')
const currency = ref('SAR')

const form = ref({
	company: bootStore.defaults?.company || '',
	customer: '',
	warehouse: bootStore.defaults?.warehouse || '',
	against_sales_order: '',
	items: [],
	remarks: '',
})

const totalQty = computed(() => form.value.items.reduce((sum, i) => sum + (i.qty || 0), 0))
const grandTotal = computed(() => {
	return form.value.items.reduce((sum, i) => sum + (i.amount || i.qty * (i.rate || 0)), 0).toFixed(2)
})

function onCustomerSelect(item) {
	form.value.customer = item.name
}

async function handleScan(barcode) {
	if (!barcode) return
	manualBarcode.value = ''
	showScanner.value = false
	error.value = ''

	try {
		const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.scan_batch', {
			barcode,
			context: {
				doctype: 'Warehouse Delivery Request Operations',
				warehouse: form.value.warehouse,
			},
		})

		if (result.error_code) {
			error.value = result.message_en || 'Scan failed'
			return
		}

		let rate = 0
		if (form.value.customer) {
			try {
				const price = await apiCall('warehouse_mobile_operations.wmo.api.mobile.get_item_price', {
					item_code: result.item_code,
					customer: form.value.customer,
					company: form.value.company,
				})
				rate = price.rate || 0
				currency.value = price.currency || 'SAR'
			} catch {
				rate = 0
			}
		}

		const newItem = {
			item_code: result.item_code,
			item_name: result.item_name,
			batch_no: result.batch_no,
			qty: bootStore.settings?.default_scan_qty || 1,
			uom: result.uom,
			warehouse: form.value.warehouse,
			rate,
			amount: rate * (bootStore.settings?.default_scan_qty || 1),
			available_qty: result.available_qty,
		}

		if (bootStore.settings?.merge_duplicate_scan_rows) {
			const existing = form.value.items.find(
				i => i.batch_no === result.batch_no && i.item_code === result.item_code
			)
			if (existing) {
				existing.qty += newItem.qty
				existing.amount = existing.qty * existing.rate
				return
			}
		}

		form.value.items.push(newItem)
	} catch (e) {
		error.value = e.message
	}
}

function updateItem(index, updated) {
	form.value.items[index] = updated
	form.value.items[index].amount = updated.qty * (updated.rate || 0)
}

function removeItem(index) {
	form.value.items.splice(index, 1)
}

async function saveDraft() {
	submitting.value = true
	error.value = ''
	try {
		const payload = {
			company: form.value.company,
			customer: form.value.customer,
			warehouse: form.value.warehouse,
			against_sales_order: form.value.against_sales_order || null,
			items: form.value.items.map(i => ({
				item_code: i.item_code,
				batch_no: i.batch_no,
				qty: i.qty,
				uom: i.uom,
				warehouse: i.warehouse,
				rate: i.rate || 0,
				amount: (i.qty || 0) * (i.rate || 0),
			})),
		}
		await store.create(payload)
		router.push('/wdro')
	} catch (e) {
		error.value = e.message
	} finally {
		submitting.value = false
	}
}

async function submitDoc() {
	submitting.value = true
	error.value = ''
	try {
		const payload = {
			company: form.value.company,
			customer: form.value.customer,
			warehouse: form.value.warehouse,
			against_sales_order: form.value.against_sales_order || null,
			items: form.value.items.map(i => ({
				item_code: i.item_code,
				batch_no: i.batch_no,
				qty: i.qty,
				uom: i.uom,
				warehouse: i.warehouse,
				rate: i.rate || 0,
				amount: (i.qty || 0) * (i.rate || 0),
			})),
		}
		const doc = await store.create(payload)
		if (doc && doc.name) {
			await store.submit(doc.name)
		}
		router.push('/wdro')
	} catch (e) {
		error.value = e.message
	} finally {
		submitting.value = false
	}
}

function goBack() {
	router.push('/wdro')
}

onMounted(async () => {
	if (isEdit.value) {
		try {
			const doc = await store.fetchOne(route.params.id)
			if (doc) {
				form.value = {
					company: doc.company || '',
					customer: doc.customer || '',
					warehouse: doc.warehouse || '',
					against_sales_order: doc.against_sales_order || '',
					items: (doc.items || []).map(i => ({ ...i })),
					remarks: doc.remarks || '',
				}
			}
		} catch (e) {
			error.value = e.message
		}
	}
})
</script>
