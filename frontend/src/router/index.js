/**
 * Vue Router Configuration
 * Handles routing and navigation with authentication guards
 */

import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '@/stores/authStore'
import ChatInterface from '@/App.vue'

// Lazy load auth pages for better performance
const Login = () => import('@/pages/Login.vue')
const Register = () => import('@/pages/Register.vue')

const routes = [
  {
    path: '/',
    name: 'Home',
    component: ChatInterface,
    meta: { requiresAuth: true },
  },
  {
    path: '/login',
    name: 'Login',
    component: Login,
    meta: { requiresGuest: true },
  },
  {
    path: '/register',
    name: 'Register',
    component: Register,
    meta: { requiresGuest: true },
  },
  // Catch-all 404
  {
    path: '/:pathMatch(.*)*',
    redirect: '/',
  },
]

const router = createRouter({
  history: createWebHistory(),
  routes,
})

// Navigation guards
router.beforeEach((to, from, next) => {
  const authStore = useAuthStore()
  
  // Check if route requires authentication
  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    // Redirect to login if not authenticated
    next({ name: 'Login', query: { redirect: to.fullPath } })
  }
  // Check if route is for guests only (login/register)
  else if (to.meta.requiresGuest && authStore.isAuthenticated) {
    // Redirect to home if already authenticated
    next({ name: 'Home' })
  }
  else {
    // Proceed to route
    next()
  }
})

export default router

