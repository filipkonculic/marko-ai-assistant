import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../features/auth/stores/auth'

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: () => import('../features/auth/views/LoginView.vue'),
      meta: { title: 'Prijava' },
    },
    {
      path: '/',
      name: 'chat',
      component: () => import('../features/chat/views/ChatView.vue'),
      meta: { requiresAuth: true, title: 'Novi razgovor' },
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.busy) await auth.refreshSession()
  if (auth.status === 'unavailable') return true // App shows a retry screen.
  if (to.meta.requiresAuth && !auth.isAuthenticated) return { name: 'login' }
  if (to.name === 'login' && auth.isAuthenticated) return { name: 'chat' }
})

router.afterEach((to) => {
  document.title = String(to.meta.title ?? 'AI asistent')
})
