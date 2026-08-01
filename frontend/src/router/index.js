import { createRouter, createWebHistory } from 'vue-router'

const routes = [
	{
		path: '/',
		name: 'Home',
		component: () => import('../pages/wmo/Home.vue'),
	},
	{
		path: '/wtro',
		name: 'WTROList',
		component: () => import('../pages/wtro/List.vue'),
	},
	{
		path: '/wtro/new',
		name: 'WTROCreate',
		component: () => import('../pages/wtro/Form.vue'),
	},
	{
		path: '/wtro/:id',
		name: 'WTRODetail',
		component: () => import('../pages/wtro/Detail.vue'),
	},
	{
		path: '/wtro/:id/edit',
		name: 'WTROEdit',
		component: () => import('../pages/wtro/Form.vue'),
	},
	{
		path: '/wdro',
		name: 'WDROList',
		component: () => import('../pages/wdro/List.vue'),
	},
	{
		path: '/wdro/new',
		name: 'WDROCreate',
		component: () => import('../pages/wdro/Form.vue'),
	},
	{
		path: '/wdro/:id',
		name: 'WDRODetail',
		component: () => import('../pages/wdro/Detail.vue'),
	},
	{
		path: '/wdro/:id/edit',
		name: 'WDROEdit',
		component: () => import('../pages/wdro/Form.vue'),
	},
	{
		path: '/settings',
		name: 'Settings',
		component: () => import('../pages/wmo/Settings.vue'),
	},
]

const router = createRouter({
	history: createWebHistory('/wmo/'),
	routes,
})

export default router
