<template>
	<div class="min-h-screen bg-gray-50 dark:bg-gray-900" :dir="$root.dir || 'rtl'">
		<router-view />
	</div>
</template>

<script setup>
import { onMounted, provide } from 'vue'
import { useBootStore } from './stores/index.js'
import { useThemeStore } from './stores/theme.js'

const bootStore = useBootStore()
const themeStore = useThemeStore()

onMounted(async () => {
	themeStore.init()
	try {
		await bootStore.load()
	} catch (e) {
		console.error('Failed to load boot data', e)
	}
})

provide('dir', bootStore.dir)
</script>
