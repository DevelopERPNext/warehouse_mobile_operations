<template>
	<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 p-4">
		<div class="flex items-start justify-between">
			<div class="flex-1 min-w-0">
				<div class="font-mono text-xs text-gray-500 dark:text-gray-400">{{ item.item_code }}</div>
				<div class="font-semibold text-gray-900 dark:text-gray-100 truncate">{{ item.item_name || item.item_code }}</div>
				<div class="text-sm text-gray-500 dark:text-gray-400 mt-1">
					<span class="font-mono">{{ item.batch_no }}</span>
				</div>
				<div class="flex flex-wrap gap-1.5 mt-2">
					<span class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-blue-100 dark:bg-blue-900 text-blue-800 dark:text-blue-200">
						{{ item.uom }}
					</span>
					<span v-if="item.available_qty" class="inline-flex items-center px-2 py-0.5 rounded text-xs font-medium bg-purple-100 dark:bg-purple-900 text-purple-800 dark:text-purple-200">
						{{ t('available_qty') }}: {{ formatNumber(item.available_qty) }}
					</span>
				</div>
				<div class="flex flex-col gap-1 mt-2">
					<span v-if="item.s_warehouse || item.warehouse" class="inline-flex items-center gap-1 text-xs">
						<span class="text-gray-500 dark:text-gray-400">{{ t('source_warehouse') }}:</span>
						<span class="inline-flex items-center px-2 py-0.5 rounded bg-green-100 dark:bg-green-900 text-green-800 dark:text-green-200">
							{{ item.s_warehouse || item.warehouse }}
						</span>
					</span>
					<span v-if="item.t_warehouse" class="inline-flex items-center gap-1 text-xs">
						<span class="text-gray-500 dark:text-gray-400">{{ t('target_warehouse') }}:</span>
						<span class="inline-flex items-center px-2 py-0.5 rounded bg-yellow-100 dark:bg-yellow-900 text-yellow-800 dark:text-yellow-200">
							{{ item.t_warehouse }}
						</span>
					</span>
				</div>
				<div v-if="showRate && item.rate" class="mt-2 text-sm font-medium text-gray-700 dark:text-gray-300">
					{{ currency }} {{ formatNumber(item.rate) }}
				</div>
			</div>

			<div class="flex flex-col items-end gap-1 ml-2">
				<div v-if="editable" class="flex items-center gap-1">
					<button
						@click="decrementQty"
						class="w-8 h-8 rounded-full bg-gray-100 dark:bg-gray-700 flex items-center justify-center text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600"
					>
						<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 12H4" />
						</svg>
					</button>
					<input
						type="number"
						min="0"
						:value="item.qty"
						@input="onQtyInput"
						class="w-16 text-center font-bold text-lg dark:text-white border dark:border-gray-600 rounded-lg dark:bg-gray-700"
					/>
					<button
						@click="incrementQty"
						class="w-8 h-8 rounded-full bg-gray-100 dark:bg-gray-700 flex items-center justify-center text-gray-600 dark:text-gray-300 hover:bg-gray-200 dark:hover:bg-gray-600"
					>
						<svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 4v16m8-8H4" />
						</svg>
					</button>
				</div>
				<div v-else class="text-center">
					<span class="font-bold text-lg dark:text-white">{{ formatNumber(item.qty) }}</span>
				</div>
				<span class="text-xs text-gray-400 dark:text-gray-500">{{ t('qty') }}</span>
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
	editable: { type: Boolean, default: true },
	currency: { type: String, default: 'SAR' },
})

const emit = defineEmits(['update:qty', 'remove'])

const store = useBootStore()

function formatNumber(n) {
	return Number(n || 0).toLocaleString(undefined, { minimumFractionDigits: 0, maximumFractionDigits: 2 })
}

function emitQty(qty) {
	emit('update:qty', { ...props.item, qty: Number(qty) || 0 })
}

function incrementQty() {
	emitQty((Number(props.item.qty) || 0) + 1)
}

function decrementQty() {
	emitQty(Math.max(0, (Number(props.item.qty) || 1) - 1))
}

function onQtyInput(e) {
	emitQty(e.target.value)
}

function t(key) {
	return key
}
</script>
