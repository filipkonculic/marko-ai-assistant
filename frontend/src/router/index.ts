import { createRouter, createWebHistory } from 'vue-router'
import { adminHomeRouteName } from '../features/admin/navigation'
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
      path: '/forgot-password',
      name: 'forgot-password',
      component: () => import('../features/auth/views/ForgotPasswordView.vue'),
      meta: { title: 'Zaboravljena lozinka' },
    },
    {
      path: '/reset-password/:uid/:token',
      name: 'reset-password',
      component: () => import('../features/auth/views/ResetPasswordView.vue'),
      meta: { title: 'Nova lozinka' },
    },
    {
      path: '/',
      name: 'chat',
      component: () => import('../features/chat/views/ChatView.vue'),
      meta: { requiresAuth: true, application: true, title: 'Novi razgovor' },
    },
    {
      path: '/conversations/:conversationId',
      name: 'conversation',
      component: () => import('../features/chat/views/ChatView.vue'),
      meta: { requiresAuth: true, application: true, title: 'AI asistent' },
    },
    {
      path: '/admin',
      component: () => import('../features/admin/layouts/AdminLayout.vue'),
      meta: { requiresAuth: true, requiresStaff: true, application: true },
      children: [
        { path: '', redirect: { name: adminHomeRouteName } },
        {
          path: 'users',
          name: 'admin-users',
          component: () => import('../features/admin/modules/users/views/UserListView.vue'),
          meta: { title: 'Korisnici' },
        },
        {
          path: 'users/:userId',
          name: 'admin-user-detail',
          component: () => import('../features/admin/modules/users/views/UserDetailView.vue'),
          meta: { title: 'Korisnik' },
        },
        {
          path: 'groups',
          name: 'admin-groups',
          component: () => import('../features/admin/modules/groups/views/GroupListView.vue'),
          meta: { title: 'Grupe' },
        },
        {
          path: 'groups/:groupId',
          name: 'admin-group-detail',
          component: () => import('../features/admin/modules/groups/views/GroupDetailView.vue'),
          meta: { title: 'Grupa' },
        },
        {
          path: 'documents',
          name: 'admin-documents',
          component: () => import('../features/admin/modules/knowledge/views/DocumentListView.vue'),
          meta: { title: 'Dokumenti' },
        },
        {
          path: 'documents/:documentId',
          name: 'admin-document-detail',
          component: () =>
            import('../features/admin/modules/knowledge/views/DocumentDetailView.vue'),
          meta: { title: 'Dokument' },
        },
        {
          path: 'functionalities',
          name: 'admin-functionalities',
          component: () =>
            import('../features/admin/modules/runtime-config/views/FunctionalityListView.vue'),
          meta: { title: 'Funkcionalnosti' },
        },
        {
          path: 'functionalities/:functionalityCode/configuration/profiles/:profileId',
          name: 'admin-functionality-configuration-profile',
          component: () =>
            import('../features/admin/modules/runtime-config/views/ConfigurationProfileDetailView.vue'),
          meta: { title: 'Konfiguracijski profil' },
        },
        {
          path: 'functionalities/:functionalityCode',
          component: () =>
            import('../features/admin/modules/runtime-config/views/FunctionalityLayout.vue'),
          children: [
            {
              path: '',
              redirect: { name: 'admin-functionality-configurations' },
            },
            {
              path: 'configuration',
              name: 'admin-functionality-configurations',
              component: () =>
                import('../features/admin/modules/runtime-config/views/ConfigurationView.vue'),
              meta: { title: 'Konfiguracija funkcionalnosti' },
            },
            {
              path: 'knowledge',
              name: 'admin-functionality-knowledge',
              component: () =>
                import('../features/admin/modules/runtime-config/views/FunctionalityKnowledgeView.vue'),
              meta: { title: 'Baza znanja funkcionalnosti' },
            },
          ],
        },
        {
          path: 'feedback',
          name: 'admin-feedback',
          component: () => import('../features/admin/modules/feedback/views/FeedbackListView.vue'),
          meta: { title: 'Ocjene odgovora' },
        },
        {
          path: 'feedback/:feedbackId',
          name: 'admin-feedback-detail',
          component: () =>
            import('../features/admin/modules/feedback/views/FeedbackDetailView.vue'),
          meta: { title: 'Ocjena odgovora' },
        },
        {
          path: 'llm-endpoints',
          name: 'admin-llm-endpoints',
          component: () =>
            import('../features/admin/modules/runtime-config/views/LlmEndpointListView.vue'),
          meta: { title: 'LLM endpointi' },
        },
        {
          path: 'llm-endpoints/:endpointId',
          name: 'admin-llm-endpoint-detail',
          component: () =>
            import('../features/admin/modules/runtime-config/views/LlmEndpointDetailView.vue'),
          meta: { title: 'LLM endpoint' },
        },
      ],
    },
    { path: '/:pathMatch(.*)*', redirect: '/' },
  ],
})

router.beforeEach(async (to) => {
  const auth = useAuthStore()
  if (!auth.busy) await auth.refreshSession()
  if (auth.status === 'unavailable') return true // App shows a retry screen.
  if (to.meta.requiresAuth && !auth.isAuthenticated) return { name: 'login' }
  if (to.meta.requiresStaff && !auth.user?.is_staff) return { name: 'chat' }
  if (to.name === 'login' && auth.isAuthenticated) return { name: 'chat' }
})

router.afterEach((to) => {
  document.title = String(to.meta.title ?? 'AI asistent')
})
