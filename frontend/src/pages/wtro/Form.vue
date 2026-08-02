<template>
	<div class="min-h-screen bg-gray-50 dark:bg-gray-900">
		<header class="bg-white dark:bg-gray-800 border-b dark:border-gray-700 px-4 py-3 flex items-center justify-between">
			<div class="flex items-center">
				<button @click="goBack" class="text-blue-600 dark:text-blue-400 ml-3">
					<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
					</svg>
				</button>
				<h1 class="text-lg font-semibold dark:text-white">{{ isEdit ? 'Edit / تعديل' : 'New Transfer / نقل جديد' }}</h1>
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
					<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">{{ t('company') }}</label>
					<input v-model="form.company" class="w-full px-3 py-2 border dark:border-gray-600 rounded-lg text-sm dark:bg-gray-700 dark:text-gray-200" readonly />
				</div>

				<div>
					<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">{{ t('from_warehouse') }}</label>
					<LinkSheet
						v-model="form.from_warehouse"
						:doctype="'Warehouse'"
						:placeholder="t('select_warehouse')"
						:title="t('from_warehouse')"
						:filters="{ is_group: 0, disabled: 0 }"
					/>
				</div>

				<div>
					<label class="block text-sm font-medium text-gray-700 dark:text-gray-300 mb-1">{{ t('to_warehouse') }}</label>
					<LinkSheet
						v-model="form.to_warehouse"
						:doctype="'Warehouse'"
						:placeholder="t('select_warehouse')"
						:title="t('to_warehouse')"
						:filters="{ is_group: 0, disabled: 0 }"
					/>
				</div>
			</div>

			<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4">
				<div class="flex items-center justify-between mb-3">
					<h3 class="font-semibold dark:text-white">{{ t('scan') }} / المسح</h3>
					<button @click="showScanner = !showScanner" class="text-blue-600 dark:text-blue-400 text-sm">
						{{ showScanner ? t('close') : t('camera') }} 📷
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
						:placeholder="t('scan') + '...'"
						class="flex-1 px-3 py-2 border dark:border-gray-600 rounded-lg text-sm dark:bg-gray-700 dark:text-gray-200"
					/>
					<button @click="handleScan(manualBarcode)" class="px-4 py-2 bg-gray-100 dark:bg-gray-700 dark:text-gray-200 rounded-lg text-sm">
						{{ t('add') }}
					</button>
				</div>
			</div>

			<div v-if="form.items.length > 0" class="space-y-3">
				<h3 class="font-semibold px-1 dark:text-white">{{ t('items') }} ({{ form.items.length }})</h3>
				<ItemCard
					v-for="(item, index) in form.items"
					:key="index"
					:item="item"
					@update:qty="updateItem(index, $event)"
					@remove="removeItem(index)"
				/>
			</div>

			<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4">
				<div class="flex justify-between items-center">
					<span class="text-sm text-gray-500 dark:text-gray-400">{{ t('total_qty') }}</span>
					<span class="font-bold text-lg dark:text-white">{{ totalQty }}</span>
				</div>
			</div>

			<div v-if="error" class="bg-red-50 dark:bg-red-900 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-200 px-4 py-3 rounded-lg text-sm">
				{{ error }}
			</div>

			<div
				v-if="showBatchPicker && pendingScan"
				class="fixed inset-0 z-50 flex items-end bg-black bg-opacity-50"
				@click.self="showBatchPicker = false"
			>
				<div class="w-full bg-white dark:bg-gray-800 rounded-t-2xl max-h-[80vh] overflow-y-auto">
					<div class="sticky top-0 bg-white dark:bg-gray-800 px-4 pt-4 pb-2 border-b dark:border-gray-700 flex items-center justify-between">
						<h3 class="text-lg font-semibold dark:text-white">{{ t('batch_no') }} / رقم الباتش</h3>
						<button @click="showBatchPicker = false" class="text-gray-500 dark:text-gray-400">
							<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
							</svg>
						</button>
					</div>
					<div class="px-4 py-2 text-sm text-gray-500 dark:text-gray-400">
						{{ pendingScan.item_code }} - {{ pendingScan.item_name }}
					</div>
					<div v-if="pendingScan.batches.length === 0" class="p-4 text-center text-gray-400 dark:text-gray-500">
						{{ t('no_data') }}
					</div>
					<div v-else class="divide-y dark:divide-gray-700">
						<button
							v-for="b in pendingScan.batches"
							:key="b.batch_no"
							@click="selectBatch(b)"
							class="w-full text-left px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-700 transition"
						>
							<div class="flex items-center justify-between">
								<span class="font-mono font-medium dark:text-white">{{ b.batch_no }}</span>
								<span class="text-sm text-green-600 dark:text-green-400">
									{{ t('qty') }}: {{ b.available_qty }}
								</span>
							</div>
							<div class="text-sm text-gray-500 dark:text-gray-400 mt-0.5">
								{{ b.warehouse }}
							</div>
						</button>
					</div>
				</div>
			</div>

			<div class="flex gap-3">
				<button
					@click="saveDraft"
					:disabled="submitting"
					class="flex-1 py-3 bg-gray-800 dark:bg-gray-600 text-white rounded-lg font-medium disabled:opacity-50"
				>
					{{ submitting ? t('saving') + '...' : t('save') + ' / حفظ' }}
				</button>
				<button
					@click="submitDoc"
					:disabled="submitting"
					class="flex-1 py-3 bg-blue-600 text-white rounded-lg font-medium disabled:opacity-50"
				>
					{{ submitting ? t('submitting') + '...' : t('submit') + ' / اعتماد' }}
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
import { useWtroStore } from '../../stores/wtro.js'
import { apiCall } from '../../utils/api.js'
import LinkSheet from '../../components/LinkSheet.vue'
import CameraScanner from '../../components/CameraScanner.vue'
import ItemCard from '../../components/ItemCard.vue'

const route = useRoute()
const router = useRouter()
const bootStore = useBootStore()
const themeStore = useThemeStore()
const store = useWtroStore()

const isEdit = computed(() => route.params.id && route.name === 'WTROEdit')
const submitting = ref(false)
const showScanner = ref(false)
const manualBarcode = ref('')
const error = ref('')
const showBatchPicker = ref(false)
const pendingScan = ref(null)

const form = ref({
	company: bootStore.defaults?.company || '',
	from_warehouse: bootStore.defaults?.from_warehouse || '',
	to_warehouse: '',
	items: [],
	remarks: '',
})

const totalQty = computed(() => form.value.items.reduce((sum, i) => sum + (Number(i.qty) || 0), 0))

function addItemFromScan(result) {
	const qty = Number(bootStore.settings?.default_scan_qty) || 1
	const newItem = {
		item_code: result.item_code,
		item_name: result.item_name,
		batch_no: result.batch_no,
		qty,
		uom: result.uom,
		s_warehouse: result.warehouse || form.value.from_warehouse,
		t_warehouse: form.value.to_warehouse,
		available_qty: result.available_qty,
	}

	if (bootStore.settings?.merge_duplicate_scan_rows) {
		const existing = form.value.items.find(
			i => i.batch_no === result.batch_no && i.item_code === result.item_code
		)
		if (existing) {
			existing.qty += qty
			return
		}
	}

	form.value.items.push(newItem)
}

async function handleScan(barcode) {
	if (!barcode) return
	manualBarcode.value = ''
	showScanner.value = false
	showBatchPicker.value = false
	error.value = ''

	try {
		const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.scan_batch', {
			barcode,
			context: {
				doctype: 'Warehouse Transfer Request Operations',
				from_warehouse: form.value.from_warehouse,
			},
		})

		if (result.error_code) {
			error.value = result.message_ar || result.message_en || 'Scan failed'
			return
		}

		if (result.batch_no) {
			addItemFromScan(result)
		} else if (result.batches && result.batches.length > 0) {
			pendingScan.value = result
			showBatchPicker.value = true
		} else {
			error.value = !result.item_name
				? 'Item/Batch not found'
				: result.has_batch_no
					? 'No batch with stock found for this item'
					: 'Item is not batch-tracked / هذا الصنف غير مرتبط بالباتش'
		}
	} catch (e) {
		error.value = errorText(e)
	}
}

function selectBatch(b) {
	const result = { ...pendingScan.value, batch_no: b.batch_no, available_qty: b.available_qty, warehouse: b.warehouse }
	showBatchPicker.value = false
	pendingScan.value = null
	addItemFromScan(result)
}

function updateItem(index, updated) {
	form.value.items[index] = updated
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
			from_warehouse: form.value.from_warehouse,
			to_warehouse: form.value.to_warehouse,
			items: form.value.items.map(i => ({
				item_code: i.item_code,
				batch_no: i.batch_no,
				qty: i.qty,
				uom: i.uom,
				s_warehouse: i.s_warehouse,
				t_warehouse: i.t_warehouse,
			})),
		}
		await store.create(payload)
		router.push('/wtro')
	} catch (e) {
		error.value = errorText(e)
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
			from_warehouse: form.value.from_warehouse,
			to_warehouse: form.value.to_warehouse,
			items: form.value.items.map(i => ({
				item_code: i.item_code,
				batch_no: i.batch_no,
				qty: i.qty,
				uom: i.uom,
				s_warehouse: i.s_warehouse,
				t_warehouse: i.t_warehouse,
			})),
		}
		const doc = await store.create(payload)
		if (doc && doc.name) {
			await store.submit(doc.name)
		}
		router.push('/wtro')
	} catch (e) {
		error.value = errorText(e)
	} finally {
		submitting.value = false
	}
}

function goBack() {
	router.push('/wtro')
}

function t(key) { return key }

function errorText(e) {
	if (bootStore.language === 'ar' && e.message_ar) {
		return e.message_ar
	}
	return (e && e.message) || String(e)
}

onMounted(async () => {
	if (!bootStore.loaded) {
		await bootStore.load()
	}
	if (!form.value.company) {
		form.value.company = bootStore.defaults?.company || ''
	}
	if (!form.value.from_warehouse) {
		form.value.from_warehouse = bootStore.defaults?.from_warehouse || ''
	}
	if (isEdit.value) {
		try {
			const doc = await store.fetchOne(route.params.id)
			if (doc) {
				form.value = {
					company: doc.company || '',
					from_warehouse: doc.from_warehouse || '',
					to_warehouse: doc.to_warehouse || '',
					items: (doc.items || []).map(i => ({ ...i })),
					remarks: doc.remarks || '',
				}
			}
		} catch (e) {
			error.value = errorText(e)
		}
	}
})
</script>
