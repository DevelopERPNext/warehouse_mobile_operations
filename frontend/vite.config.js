import { defineConfig } from 'vite'
import vue from '@vitejs/plugin-vue'
import { VitePWA } from 'vite-plugin-pwa'

export default defineConfig({
	plugins: [
		vue(),
		VitePWA({
			registerType: 'autoUpdate',
			workbox: {
				globPatterns: ['**/*.{js,css,html,ico,png,svg,woff2}']
			},
			manifest: {
				name: 'Warehouse Mobile Operations',
				short_name: 'WMO',
				description: 'Warehouse Mobile Operations PWA',
				theme_color: '#1e40af',
				background_color: '#ffffff',
				display: 'standalone',
				orientation: 'portrait',
				icons: [
					{ src: '/assets/warehouse_mobile_operations/icons/icon-192.png', sizes: '192x192', type: 'image/png' },
					{ src: '/assets/warehouse_mobile_operations/icons/icon-512.png', sizes: '512x512', type: 'image/png' },
					{ src: '/assets/warehouse_mobile_operations/icons/icon-512.png', sizes: '512x512', type: 'image/png', purpose: 'maskable' }
				]
			}
		})
	],
	base: '/assets/warehouse_mobile_operations/wmo/',
	build: {
		outDir: '../warehouse_mobile_operations/public/wmo',
		emptyOutDir: true,
		rollupOptions: {
			output: {
				entryFileNames: 'assets/[name].js',
				chunkFileNames: 'assets/[name].js',
				assetFileNames: 'assets/[name].[ext]'
			}
		}
	},
	server: {
		port: 8080,
		proxy: {
			'/api': {
				target: 'http://khattab.info:8000',
				changeOrigin: true
			},
			'/assets/warehouse_mobile_operations/wmo': {
				target: 'http://khattab.info:8000',
				changeOrigin: true
			},
			'/wmo': {
				target: 'http://khattab.info:8000',
				changeOrigin: true
			}
		}
	}
})
