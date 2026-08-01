<template>
	<div class="min-h-screen bg-gray-50 dark:bg-gray-900">
		<header class="bg-white dark:bg-gray-800 border-b dark:border-gray-700 px-4 py-3 flex items-center justify-between">
			<div class="flex items-center">
				<router-link to="/wdro" class="text-blue-600 dark:text-blue-400 ml-3">
					<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
					</svg>
				</router-link>
				<h1 class="text-lg font-semibold dark:text-white">Detail / تفاصيل</h1>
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

		<main class="p-4 max-w-lg mx-auto">
			<div v-if="store.loading" class="text-center py-8 text-gray-500 dark:text-gray-400">Loading...</div>

			<div v-else-if="store.error" class="bg-red-50 dark:bg-red-900 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-200 px-4 py-3 rounded-lg text-sm">
				{{ store.error }}
			</div>

			<template v-else-if="doc">
				<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4 space-y-3">
					<div class="flex items-start justify-between">
						<div>
							<div class="font-mono text-sm text-gray-500 dark:text-gray-400">{{ doc.name }}</div>
							<div class="mt-1">
								<span :class="statusClass" class="px-2 py-0.5 rounded text-xs font-medium">
									{{ statusLabel }}
								</span>
							</div>
						</div>
						<div class="text-sm text-gray-500 dark:text-gray-400">{{ doc.posting_date }}</div>
					</div>

					<div class="border-t dark:border-gray-700 pt-3 space-y-2 text-sm">
						<div class="flex justify-between">
							<span class="text-gray-500 dark:text-gray-400">Company</span>
							<span class="dark:text-gray-200">{{ doc.company }}</span>
						</div>
						<div class="flex justify-between">
							<span class="text-gray-500 dark:text-gray-400">Customer</span>
							<span class="dark:text-gray-200">{{ doc.customer }}</span>
						</div>
						<div class="flex justify-between">
							<span class="text-gray-500 dark:text-gray-400">Warehouse</span>
							<span class="dark:text-gray-200">{{ doc.warehouse }}</span>
						</div>
						<div v-if="doc.against_sales_order" class="flex justify-between">
							<span class="text-gray-500 dark:text-gray-400">Sales Order</span>
							<span class="dark:text-gray-200">{{ doc.against_sales_order }}</span>
						</div>
					</div>

					<div v-if="doc.linked_delivery_note" class="border-t dark:border-gray-700 pt-3">
						<router-link
							:to="`/wdro/${doc.name}`"
							class="inline-flex items-center px-3 py-1.5 bg-blue-50 dark:bg-blue-900 text-blue-700 dark:text-blue-300 rounded-lg text-sm"
						>
							Linked DN: {{ doc.linked_delivery_note }}
						</router-link>
					</div>
				</div>

				<div v-if="doc.items && doc.items.length > 0" class="mt-4 space-y-2">
					<h3 class="font-semibold px-1 dark:text-white">Items ({{ doc.items.length }})</h3>
					<ItemCard
						v-for="(item, index) in doc.items"
						:key="index"
						:item="item"
						:removable="false"
						:show-rate="true"
						:show-amount="true"
					/>
				</div>

				<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4 mt-4 space-y-2">
					<div class="flex justify-between items-center">
						<span class="text-sm text-gray-500 dark:text-gray-400">Total Qty</span>
						<span class="font-bold text-lg dark:text-white">{{ doc.total_qty || 0 }}</span>
					</div>
					<div class="flex justify-between items-center">
						<span class="text-sm text-gray-500 dark:text-gray-400">Grand Total</span>
						<span class="font-bold text-lg dark:text-white">{{ currency }} {{ doc.grand_total || 0 }}</span>
					</div>
				</div>

				<div class="flex gap-3 mt-6">
					<router-link
						v-if="doc.can_edit"
						:to="`/wdro/${doc.name}/edit`"
						class="flex-1 py-3 bg-gray-800 dark:bg-gray-600 text-white rounded-lg font-medium text-center"
					>
						Edit / تعديل
					</router-link>
					<button
						v-if="doc.can_submit"
						@click="handleSubmit"
						class="flex-1 py-3 bg-blue-600 text-white rounded-lg font-medium"
					>
						Submit / اعتماد
					</button>
					<button
						v-if="doc.can_cancel"
						@click="handleCancel"
						class="flex-1 py-3 bg-red-600 text-white rounded-lg font-medium"
					>
						Cancel / إلغاء
					</button>
				</div>

				<div v-if="cancelMessage" class="mt-4 bg-green-50 dark:bg-green-900 border border-green-200 dark:border-green-800 text-green-700 dark:text-green-200 px-4 py-3 rounded-lg text-sm">
					{{ cancelMessage }}
				</div>
				<div v-if="cancelError" class="mt-4 bg-red-50 dark:bg-red-900 border border-red-200 dark:border-red-800 text-red-700 dark:text-red-200 px-4 py-3 rounded-lg text-sm">
					{{ cancelError }}
				</div>
			</template>
		</main>
	</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import { useWdroStore } from '../../stores/wdro.js'
import { useThemeStore } from '../../stores/theme.js'
import { apiCall } from '../../utils/api.js'
import ItemCard from '../../components/ItemCard.vue'

const route = useRoute()
const router = useRouter()
const store = useWdroStore()
const themeStore = useThemeStore()
const doc = ref(null)
const cancelMessage = ref('')
const cancelError = ref('')
const currency = ref('SAR')

const statusLabel = computed(() => {
	const map = { 0: 'Draft / مسودة', 1: 'Submitted / معتمد', 2: 'Cancelled / ملغي' }
	return map[doc.value?.docstatus] || 'Unknown'
})

const statusClass = computed(() => {
	const map = { 0: 'bg-yellow-100 text-yellow-800', 1: 'bg-green-100 text-green-800', 2: 'bg-red-100 text-red-800' }
	return map[doc.value?.docstatus] || 'bg-gray-100 text-gray-800'
})

async function handleCancel() {
	if (!confirm('Are you sure you want to cancel this document?')) return
	cancelError.value = ''
	cancelMessage.value = ''
	try {
		const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.cancel_document', {
			doctype: 'Warehouse Delivery Request Operations',
			name: route.params.id,
		})
		if (result.linked) {
			cancelMessage.value = `Document cancelled. ${result.linked.message || ''}`
		}
		await loadDoc()
	} catch (e) {
		cancelError.value = e.message
	}
}

async function handleSubmit() {
	try {
		await store.submit(route.params.id)
		await loadDoc()
	} catch (e) {
		cancelError.value = e.message
	}
}

async function loadDoc() {
	try {
		doc.value = await store.fetchOne(route.params.id)
	} catch {
	}
}

onMounted(loadDoc)
</script>
