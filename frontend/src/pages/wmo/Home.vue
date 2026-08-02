<template>
	<div class="min-h-screen bg-gray-50 dark:bg-gray-900">
		<header class="bg-blue-900 dark:bg-blue-950 text-white px-4 py-6">
			<div class="flex items-center justify-between">
				<div>
					<h1 class="text-xl font-bold">WMO</h1>
					<p class="text-sm text-blue-200 mt-1">{{ bootStore.fullName }}</p>
				</div>
				<button @click="themeStore.toggle" class="p-2 rounded-full hover:bg-blue-800 dark:hover:bg-blue-900 transition">
					<svg v-if="!themeStore.darkMode" class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20.354 15.354A9 9 0 018.646 3.646 9.003 9.003 0 0012 21a9.003 9.003 0 008.354-5.646z" />
					</svg>
					<svg v-else class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M12 3v1m0 16v1m9-9h-1M4 12H3m15.364 6.364l-.707-.707M6.343 6.343l-.707-.707m12.728 0l-.707.707M6.343 17.657l-.707.707M16 12a4 4 0 11-8 0 4 4 0 018 0z" />
					</svg>
				</button>
			</div>
		</header>

		<main class="p-4 max-w-lg mx-auto">
			<div class="grid grid-cols-2 gap-4 mt-4">
				<router-link
					to="/wtro"
					class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border dark:border-gray-700 p-6 flex flex-col items-center justify-center hover:shadow-md transition"
				>
					<div class="w-16 h-16 bg-blue-100 dark:bg-blue-900 rounded-full flex items-center justify-center mb-3">
						<svg class="w-8 h-8 text-blue-600 dark:text-blue-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M8 7h12m0 0l-4-4m4 4l-4 4m0 6H4m0 0l4 4m-4-4l4-4" />
						</svg>
					</div>
					<span class="font-semibold text-gray-900 dark:text-gray-100">Transfer</span>
					<span class="text-sm text-gray-500 dark:text-gray-400">نقل مخزون</span>
				</router-link>

				<router-link
					to="/wdro"
					class="bg-white dark:bg-gray-800 rounded-xl shadow-sm border dark:border-gray-700 p-6 flex flex-col items-center justify-center hover:shadow-md transition"
				>
					<div class="w-16 h-16 bg-green-100 dark:bg-green-900 rounded-full flex items-center justify-center mb-3">
						<svg class="w-8 h-8 text-green-600 dark:text-green-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
							<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M20 12H4m0 0l4-4m-4 4l4 4" />
						</svg>
					</div>
					<span class="font-semibold text-gray-900 dark:text-gray-100">Delivery</span>
					<span class="text-sm text-gray-500 dark:text-gray-400">صرف مواد</span>
				</router-link>
			</div>

			<div class="mt-8">
				<router-link
					to="/settings"
					class="block w-full text-center py-3 text-sm text-gray-500 dark:text-gray-400 hover:text-gray-700 dark:hover:text-gray-300"
				>
					Settings / الإعدادات
				</router-link>
			</div>
		</main>
	</div>
</template>

<script setup>
import { useBootStore } from '../../stores/index.js'
import { useThemeStore } from '../../stores/theme.js'

const bootStore = useBootStore()
const themeStore = useThemeStore()
</script>
