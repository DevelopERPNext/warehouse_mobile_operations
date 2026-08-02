<template>
	<div class="min-h-screen bg-gray-50 dark:bg-gray-900">
		<header class="bg-white dark:bg-gray-800 border-b dark:border-gray-700 px-4 py-3 flex items-center justify-between">
			<div class="flex items-center">
				<router-link to="/" class="text-blue-600 dark:text-blue-400 ml-3">
					<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
					</svg>
				</router-link>
				<h1 class="text-lg font-semibold dark:text-white">Transfer Requests / طلبات النقل</h1>
			</div>
			<div class="flex items-center gap-2">
				<button @click="themeStore.toggle" class="p-2 rounded-full hover:bg-gray-100 dark:hover:bg-gray-700 transition">
					<svg v-if="!themeStore.darkMode" class="w-6 h-6 text-gray-600 dark:text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
					</svg>
					<svg v-else class="w-6 h-6 text-gray-600 dark:text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
					</svg>
				</button>
				<router-link to="/wtro/new" class="bg-blue-600 text-white px-4 py-2 rounded-lg text-sm">
					+ New
				</router-link>
			</div>
		</header>

		<div class="px-4 py-2 flex gap-2 overflow-x-auto">
			<button
				v-for="tab in statusTabs"
				:key="tab.value"
				@click="activeTab = tab.value; load()"
				:class="[
					'px-4 py-1.5 rounded-full text-sm whitespace-nowrap',
					activeTab === tab.value
						? 'bg-blue-600 text-white'
						: 'bg-white dark:bg-gray-800 text-gray-600 dark:text-gray-300 border dark:border-gray-600'
				]"
			>
				{{ tab.label }}
			</button>
		</div>

		<main class="p-4 max-w-lg mx-auto">
			<div v-if="store.loading" class="text-center py-8 text-gray-500 dark:text-gray-400">Loading...</div>

			<div v-else-if="store.documents.length === 0" class="text-center py-8 text-gray-400 dark:text-gray-500">
				No documents found
			</div>

			<div v-else class="space-y-3">
				<router-link
					v-for="doc in store.documents"
					:key="doc.name"
					:to="`/wtro/${doc.name}`"
					class="block bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4 hover:shadow-md transition"
				>
					<div class="flex items-start justify-between">
						<div>
							<div class="font-mono text-sm text-gray-500 dark:text-gray-400">{{ doc.name }}</div>
							<div class="text-sm text-gray-700 dark:text-gray-300 mt-1">
								{{ doc.posting_date }}
							</div>
							<div class="text-sm font-medium mt-1 dark:text-gray-200">
								{{ t('qty') }}: {{ doc.total_qty || 0 }}
							</div>
						</div>
						<div class="text-right">
							<span :class="statusClass(doc.status)" class="px-2 py-0.5 rounded text-xs font-medium">
								{{ doc.status }}
							</span>
							<div v-if="doc.linked_doc" class="text-xs text-blue-600 dark:text-blue-400 mt-1">
								SE: {{ doc.linked_doc }}
							</div>
						</div>
					</div>
				</router-link>

				<button
					v-if="hasMore"
					@click="loadMore"
					class="w-full py-3 text-blue-600 dark:text-blue-400 text-sm font-medium text-center hover:bg-blue-50 dark:hover:bg-blue-900 rounded-lg"
				>
					Load more / تحميل المزيد
				</button>
			</div>
		</main>
	</div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useWtroStore } from '../../stores/wtro.js'
import { useThemeStore } from '../../stores/theme.js'

const store = useWtroStore()
const themeStore = useThemeStore()
const activeTab = ref('')
const page = ref(1)
const PAGE_LENGTH = 20

const statusTabs = [
	{ value: '', label: 'All / الكل' },
	{ value: 'Draft', label: 'Draft / مسودة' },
	{ value: 'Submitted', label: 'Submitted / معتمد' },
	{ value: 'Cancelled', label: 'Cancelled / ملغي' },
]

function t(key) { return key }

const hasMore = computed(() => store.documents.length < store.total)

function statusClass(status) {
	return {
		Draft: 'bg-yellow-100 text-yellow-800',
		Submitted: 'bg-green-100 text-green-800',
		Cancelled: 'bg-red-100 text-red-800',
	}[status] || 'bg-gray-100 text-gray-800'
}

async function load() {
	page.value = 1
	await store.fetchList({ status: activeTab.value || undefined, page: page.value, page_length: PAGE_LENGTH })
}

async function loadMore() {
	page.value++
	await store.fetchList({ status: activeTab.value || undefined, page: page.value, page_length: PAGE_LENGTH, append: true })
}

onMounted(load)
</script>
