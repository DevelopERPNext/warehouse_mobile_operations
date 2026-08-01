<template>
	<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4">
		<div class="flex items-start justify-between">
			<div class="flex-1">
				<div class="font-semibold text-gray-900 dark:text-gray-100">{{ item.item_name || item.item_code }}</div>
				<div class="text-sm text-gray-500 dark:text-gray-400 mt-1">
					<span class="font-mono">{{ item.batch_no }}</span>
				</div>
				<div class="flex flex-wrap gap-2 mt-2">
					<span class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200">
						{{ item.uom }}
					</span>
					<span v-if="item.s_warehouse || item.warehouse" class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200">
						{{ item.s_warehouse || item.warehouse }}
					</span>
					<span v-if="item.t_warehouse" class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-yellow-100 dark:bg-yellow-900 text-yellow-800 dark:text-yellow-200">
						{{ item.t_warehouse }}
					</span>
				</div>
				<div v-if="showRate && item.rate" class="mt-2 text-sm font-medium text-gray-700 dark:text-gray-300">
					{{ currency }} {{ formatNumber(item.rate) }}
				</div>
			</div>

			<div class="flex items-center gap-2">
				<button
					@click="decrementQty"
					class="w-8 h-8 rounded-full bg-gray-100 dark:bg-gray-700 flex items-center justify-center text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600"
				>
					<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 12H4" />
					</svg>
				</button>
				<span class="w-10 text-center font-bold text-lg dark:text-white">{{ item.qty }}</span>
				<button
					@click="incrementQty"
					class="w-8 h-8 rounded-full bg-gray-100 dark:bg-gray-700 flex items-center justify-center text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600"
				>
					<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
					</svg>
				</button>
			</div>
		</div>

		<div v-if="showAmount && item.amount" class="mt-2 text-right text-sm text-gray-600 dark:text-gray-400">
			{{ t('amount') }}: {{ currency }} {{ formatNumber(item.amount) }}
		</div>

		<button
			v-if="removable"
			@click="$emit('remove', item)"
			class="mt-2 text-xs text-red-500 dark:text-red-400 hover:text-red-700 dark:hover:text-red-300"
		>
			{{ t('remove') }}
		</button>
	</div>
</template>

<script setup>
import { useBootStore } from '../stores/index.js'

const props = defineProps({
	item: { type: Object, required: true },
	showRate: { type: Boolean, default: false },
	showAmount: { type: Boolean, default: false },
	removable: { type: Boolean, default: true },
	currency: { type: String, default: 'SAR' },
})

const emit = defineEmits(['update:qty', 'remove'])

const store = useBootStore()

function formatNumber(n) {
	return Number(n || 0).toLocaleString(undefined, { minimumFractionDigits: 2, maximumFractionDigits: 2 })
}

function incrementQty() {
	const newQty = (props.item.qty || 0) + 1
	emit('update:qty', { ...props.item, qty: newQty })
}

function decrementQty() {
	const newQty = Math.max(1, (props.item.qty || 1) - 1)
	emit('update:qty', { ...props.item, qty: newQty })
}

function t(key) {
	return key
}
</script>
