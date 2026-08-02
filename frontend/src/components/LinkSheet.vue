<template>
	<div>
		<button
			@click="open = true"
			class="w-full text-left px-4 py-3 bg-white dark:bg-gray-700 border dark:border-gray-600 rounded-lg shadow-sm flex items-center justify-between"
		>
			<span :class="modelValue ? 'text-gray-900 dark:text-gray-100' : 'text-gray-400 dark:text-gray-500'">
				{{ modelValue || placeholder }}
			</span>
			<svg class="w-5 h-5 text-gray-400 dark:text-gray-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
				<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M19 9l-7 7-7-7" />
			</svg>
		</button>

		<div
			v-if="open"
			class="fixed inset-0 z-50 flex items-end bg-black bg-opacity-50"
			@click.self="close"
		>
			<div class="w-full bg-white dark:bg-gray-800 rounded-t-2xl max-h-[80vh] overflow-y-auto">
				<div class="sticky top-0 bg-white dark:bg-gray-800 px-4 pt-4 pb-2 border-b dark:border-gray-700">
					<div class="flex items-center justify-between mb-2">
						<h3 class="text-lg font-semibold dark:text-white">{{ title }}</h3>
						<button @click="close" class="text-gray-500 dark:text-gray-400">
							<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
								<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
							</svg>
						</button>
					</div>
					<input
						v-model="searchText"
						@input="onInput"
						type="text"
						:placeholder="searchPlaceholder"
						class="w-full px-3 py-2 border dark:border-gray-600 rounded-lg text-sm dark:bg-gray-700 dark:text-gray-200"
					/>
				</div>

				<div v-if="loading" class="p-4 text-center text-gray-500 dark:text-gray-400">{{ loadingText }}</div>
				<div v-else-if="items.length === 0" class="p-4 text-center text-gray-400 dark:text-gray-500">{{ noResultsText }}</div>
				<div v-else class="divide-y dark:divide-gray-700">
					<button
						v-for="item in items"
						:key="item.name"
						@click="select(item)"
						class="w-full text-left px-4 py-3 hover:bg-gray-50 dark:hover:bg-gray-700 transition"
					>
						<div class="font-medium dark:text-white">{{ item.label || item.name }}</div>
						<div v-if="item.description" class="text-sm text-gray-500 dark:text-gray-400">{{ item.description }}</div>
					</button>
				</div>
			</div>
		</div>
	</div>
</template>

<script setup>
import { ref, watch } from 'vue'
import { apiCall } from '../utils/api.js'

const props = defineProps({
	modelValue: { type: String, default: '' },
	doctype: { type: String, required: true },
	placeholder: { type: String, default: 'Select...' },
	title: { type: String, default: 'Search' },
	searchPlaceholder: { type: String, default: 'Search...' },
	loadingText: { type: String, default: 'Loading...' },
	noResultsText: { type: String, default: 'No results' },
	filters: { type: Object, default: () => ({}) },
})

const emit = defineEmits(['update:modelValue', 'select'])

const open = ref(false)
const searchText = ref('')
const items = ref([])
const loading = ref(false)
let debounceTimer = null

watch(open, (val) => {
	if (val) {
		searchText.value = ''
		search()
	}
})

function onInput() {
	clearTimeout(debounceTimer)
	debounceTimer = setTimeout(search, 250)
}

async function search() {
	loading.value = true
	try {
		const result = await apiCall('warehouse_mobile_operations.wmo.api.mobile.search_link', {
			target_doctype: props.doctype,
			txt: searchText.value || '',
			filters: props.filters,
		})
		items.value = result.data || []
	} catch {
		items.value = []
	} finally {
		loading.value = false
	}
}

function select(item) {
	emit('update:modelValue', item.name)
	emit('select', item)
	close()
}

function close() {
	open.value = false
	searchText.value = ''
	items.value = []
}
</script>
