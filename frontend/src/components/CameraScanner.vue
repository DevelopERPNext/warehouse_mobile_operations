<template>
	<div class="camera-scanner">
		<div ref="scannerContainer" class="scanner-container"></div>
		<div v-if="error" class="text-red-500 text-sm mt-2 text-center">{{ error }}</div>
	</div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const emit = defineEmits(['scanned', 'close'])
const scannerContainer = ref(null)
const error = ref('')
let html5QrCode = null

onMounted(async () => {
	try {
		const { Html5Qrcode } = await import('html5-qrcode')
		html5QrCode = new Html5Qrcode('scanner-element')
		const elementId = 'scanner-element'
		const container = scannerContainer.value
		if (container) {
			const div = document.createElement('div')
			div.id = elementId
			container.appendChild(div)
		}

		await html5QrCode.start(
			{ facingMode: 'environment' },
			{ fps: 10, qrbox: { width: 250, height: 150 } },
			(decodedText) => {
				emit('scanned', decodedText)
				stopScanner()
			},
			() => {}
		)
	} catch (e) {
		error.value = e.message || 'Camera access denied'
	}
})

function stopScanner() {
	if (html5QrCode) {
		html5QrCode.stop().catch(() => {})
	}
}

onUnmounted(() => {
	stopScanner()
})
</script>

<style scoped>
.scanner-container {
	width: 100%;
	max-width: 400px;
	margin: 0 auto;
}
</style>
