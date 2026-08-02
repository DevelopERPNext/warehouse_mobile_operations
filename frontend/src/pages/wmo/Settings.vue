<template>
	<div class="min-h-screen bg-gray-50 dark:bg-gray-900">
		<header class="bg-white dark:bg-gray-800 border-b dark:border-gray-700 px-4 py-3 flex items-center justify-between">
			<div class="flex items-center">
				<router-link to="/" class="text-blue-600 dark:text-blue-400 ml-3">
					<svg class="w-6 h-6" fill="none" stroke="currentColor" viewBox="0 0 24 24">
						<path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 19l-7-7 7-7" />
					</svg>
				</router-link>
				<h1 class="text-lg font-semibold dark:text-white">Settings / الإعدادات</h1>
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
			<div class="bg-white dark:bg-gray-800 rounded-lg shadow-sm border dark:border-gray-700 divide-y dark:divide-gray-700">
				<div class="p-4 flex items-center justify-between">
					<div>
						<div class="font-medium dark:text-white">User</div>
						<div class="text-sm text-gray-500 dark:text-gray-400">{{ bootStore.user }}</div>
					</div>
				</div>
				<div class="p-4 flex items-center justify-between">
					<div>
						<div class="font-medium dark:text-white">Language / اللغة</div>
						<div class="text-sm text-gray-500 dark:text-gray-400">{{ bootStore.language === 'ar' ? 'Arabic (العربية)' : 'English' }}</div>
					</div>
					<button
						@click="toggleLanguage"
						class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm"
					>
						{{ bootStore.language === 'ar' ? 'English' : 'العربية' }}
					</button>
				</div>
				<div class="p-4 flex items-center justify-between">
					<div>
						<div class="font-medium dark:text-white">Dark Mode / الوضع الليلي</div>
						<div class="text-sm text-gray-500 dark:text-gray-400">{{ themeStore.darkMode ? 'On / مفعل' : 'Off / معطل' }}</div>
					</div>
					<button
						@click="themeStore.toggle"
						class="px-4 py-2 rounded-lg text-sm font-medium"
						:class="themeStore.darkMode ? 'bg-gray-600 text-white' : 'bg-gray-200 text-gray-800'"
					>
						{{ themeStore.darkMode ? 'Light / فاتح' : 'Dark / ليلي' }}
					</button>
				</div>
				<div class="p-4">
					<div class="font-medium dark:text-white mb-2">Roles</div>
					<div class="flex flex-wrap gap-2">
						<span
							v-for="role in bootStore.roles"
							:key="role"
							class="px-2 py-1 bg-gray-100 dark:bg-gray-700 text-gray-700 dark:text-gray-300 rounded text-xs"
						>
							{{ role }}
						</span>
					</div>
				</div>
			</div>
		</main>
	</div>
</template>

<script setup>
import { useBootStore } from '../../stores/index.js'
import { useLanguageStore } from '../../stores/language.js'
import { useThemeStore } from '../../stores/theme.js'

const bootStore = useBootStore()
const langStore = useLanguageStore()
const themeStore = useThemeStore()

function toggleLanguage() {
	langStore.toggle()
	bootStore.setLanguage(langStore.lang)
}
</script>
