<template>
	<div class="camera-scanner">
		<div v-if="error" class="text-red-600 dark:text-red-400 text-sm mt-2 text-center px-2">{{ error }}</div>

		<div v-if="cameraSupported" ref="scannerContainer" class="scanner-container"></div>

		<div v-if="starting && cameraSupported" class="text-center text-sm text-gray-500 dark:text-gray-400 mt-2">
			{{ t('loading') }}...
		</div>

		<div v-if="torchSupported" class="flex justify-center mt-3">
			<button
				@click="toggleTorch"
				class="px-4 py-2 bg-gray-100 dark:bg-gray-700 dark:text-gray-200 rounded-lg text-sm"
			>
				{{ torchOn ? '🔦 ' + t('on') : '🔦 ' + t('off') }}
			</button>
		</div>

		<div class="mt-4 flex flex-col items-center gap-2">
			<label
				class="px-4 py-2 bg-blue-600 text-white rounded-lg text-sm cursor-pointer text-center w-full max-w-[260px]"
			>
				📷 {{ cameraSupported ? t('scan_photo') : t('take_photo_to_scan') }}
				<input
					ref="fileInput"
					type="file"
					accept="image/*"
					capture="environment"
					class="hidden"
					@change="onFileScan"
				/>
			</label>

			<button
				v-if="cameraSupported && (!scanning || error)"
				@click="startLive"
				class="px-4 py-2 bg-gray-100 dark:bg-gray-700 dark:text-gray-200 rounded-lg text-sm"
			>
				{{ t('retry_camera') }}
			</button>

			<p v-if="!cameraSupported" class="text-xs text-gray-500 dark:text-gray-400 text-center px-2 leading-relaxed">
				{{ t('camera_not_supported_hint') }}
			</p>
		</div>
	</div>
</template>

<script setup>
import { ref, onMounted, onUnmounted } from 'vue'

const emit = defineEmits(['scanned', 'close'])
const scannerContainer = ref(null)
const fileInput = ref(null)
const error = ref('')
const starting = ref(true)
const torchSupported = ref(false)
const torchOn = ref(false)
const cameraSupported = ref(false)
const scanning = ref(false)
const decodingFile = ref(false)

let html5QrCode = null
let scanDiv = null

// 5 = CODE_128, 9 = EAN_13, 10 = EAN_8, 14 = UPC_A, 15 = UPC_E,
// 8 = ITF, 3 = CODE_39, 0 = QR_CODE
const SCAN_FORMATS = [5, 9, 10, 14, 15, 8, 3, 0]

function hasWebRtc() {
	return (
		typeof navigator !== 'undefined'
		&& !!navigator.mediaDevices
		&& typeof navigator.mediaDevices.getUserMedia === 'function'
	)
}

function isInsecureContext() {
	return typeof window !== 'undefined' && window.isSecureContext === false
}

async function loadEngine() {
	const { Html5Qrcode } = await import('html5-qrcode')
	return Html5Qrcode
}

function createScanElement(container) {
	destroyScanElement()
	const div = document.createElement('div')
	div.id = `wmo-scan-${Math.random().toString(36).slice(2, 10)}`
	container.appendChild(div)
	scanDiv = div
	return div
}

function destroyScanElement() {
	if (scanDiv && scanDiv.parentNode) {
		scanDiv.parentNode.removeChild(scanDiv)
	}
	scanDiv = null
}

onMounted(() => {
	cameraSupported.value = hasWebRtc()
	if (!cameraSupported.value) {
		error.value = t('camera_not_available')
		starting.value = false
		return
	}
	startLive()
})

async function startLive() {
	const container = scannerContainer.value
	if (!container) {
		starting.value = false
		return
	}

	await stopScanner()
	error.value = ''
	starting.value = true

	try {
		const Html5Qrcode = await loadEngine()
		const element = createScanElement(container)

		html5QrCode = new Html5Qrcode(element.id, {
			verbose: false,
			formatsToSupport: SCAN_FORMATS,
		})

		await html5QrCode.start(
			{ facingMode: 'environment' },
			{
				fps: 10,
				qrbox: { width: '82%', height: '32%' },
				disableFlip: false,
				rememberLastUsedCamera: true,
			},
			(text) => {
				emit('scanned', text)
				stopScanner()
			},
			() => {}
		)

		starting.value = false
		scanning.value = true

		try {
			const capabilities = html5QrCode.getRunningTrackCapabilities()
			if (capabilities && capabilities.torch) {
				torchSupported.value = true
			}
		} catch {
			torchSupported.value = false
		}
	} catch (e) {
		starting.value = false
		scanning.value = false
		const msg = (e && e.message) || String(e || '')
		if (/device\s+not\s+found|Requested device not found/i.test(msg)) {
			error.value = t('no_camera_device')
		} else if (/permission|NotAllowed|denied|insecure|secure\s+context/i.test(msg)) {
			error.value = isInsecureContext()
				? t('camera_not_available')
				: t('camera_permission_denied')
		} else if (/NotFound|no camera|NotFoundError/i.test(msg)) {
			error.value = t('no_camera_device')
		} else {
			error.value = msg || t('camera_failed')
		}
	}
}

async function onFileScan(event) {
	const file = event.target.files && event.target.files[0]
	if (!file) return
	if (decodingFile.value) return
	decodingFile.value = true
	error.value = ''
	starting.value = true

	try {
		const Html5Qrcode = await loadEngine()

		await stopScanner()

		const holder = document.createElement('div')
		holder.style.display = 'none'
		document.body.appendChild(holder)

		try {
			const element = createScanElement(holder)
			const scanner = new Html5Qrcode(element.id, {
				verbose: false,
				formatsToSupport: SCAN_FORMATS,
			})
			const result = await scanner.scanFileV2(file, false)
			emit('scanned', result.decodedText)
		} finally {
			holder.remove()
		}
	} catch (e) {
		const msg = (e && e.message) || String(e || '')
		error.value = /not\s+found|unable\s+to\s+parse|parse\s+error|no\s+barcode/i.test(msg)
			? t('no_barcode_in_photo')
			: (msg || t('scan_photo_failed'))
	} finally {
		starting.value = false
		decodingFile.value = false
		if (fileInput.value) {
			fileInput.value.value = ''
		}
	}
}

async function toggleTorch() {
	if (!html5QrCode || !html5QrCode.applyVideoConstraints) return
	try {
		torchOn.value = !torchOn.value
		await html5QrCode.applyVideoConstraints({ advanced: [{ torch: torchOn.value }] })
	} catch {
		torchOn.value = false
	}
}

async function stopScanner() {
	destroyScanElement()
	torchSupported.value = false
	torchOn.value = false

	if (!html5QrCode) {
		scanning.value = false
		return
	}
	try {
		if (html5QrCode.isScanning) {
			await html5QrCode.stop()
		}
		html5QrCode.clear()
	} catch {
		// ignore stop errors
	}
	html5QrCode = null
	scanning.value = false
}

onUnmounted(() => {
	stopScanner()
})

const TEXTS = {
	loading: 'Loading',
	on: 'On',
	off: 'Off',
	scan_photo: 'Scan a photo',
	take_photo_to_scan: 'Take photo to scan',
	retry_camera: 'Retry camera',
	camera_not_available:
		'Camera is not available on this page/connection. Use HTTPS or localhost, or use "Take photo to scan" below.',
	camera_not_supported_hint:
		'The site is not on HTTPS/localhost, so the live camera is blocked by the browser. Use "Take photo to scan" below.',
	camera_permission_denied: 'Camera permission denied. Allow camera access and try again.',
	no_camera_device: 'No camera found on this device.',
	camera_failed: 'Camera access failed.',
	no_barcode_in_photo: 'No barcode was found in the photo. Try again with better lighting.',
	scan_photo_failed: 'Could not read this photo.',
}

function t(key) {
	return TEXTS[key] || key
}
</script>

<style scoped>
.scanner-container {
	width: 100%;
	max-width: 400px;
	margin: 0 auto;
	overflow: hidden;
	border-radius: 0.75rem;
	min-height: 200px;
}
.hidden {
	display: none;
}
</style>