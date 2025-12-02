import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../views/HomeView.vue'
import WorkspaceView from '../views/WorkspaceView.vue'
import StyleProfileView from '../views/StyleProfileView.vue'
import StyleTrainingView from '../views/StyleTrainingView.vue'
import WorksView from '../views/WorksView.vue'
import SettingsView from '../views/SettingsView.vue'
import TemplateLibraryView from '../views/TemplateLibraryView.vue'
import LoginView from '../views/LoginView.vue'
import MainLayout from '../layout/MainLayout.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: { layout: 'blank' }
    },
    {
      path: '/',
      component: MainLayout,
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'home',
          component: HomeView
        },
        {
          path: 'workspace',
          name: 'workspace',
          component: WorkspaceView
        },
        {
          path: 'style-profile',
          name: 'style-profile',
          component: StyleProfileView
        },
        {
          path: 'style-training',
          name: 'style-training',
          component: StyleTrainingView
        },
        {
          path: 'works',
          name: 'works',
          component: WorksView
        },
        {
          path: 'templates',
          name: 'templates',
          component: TemplateLibraryView
        },
        {
          path: 'settings',
          name: 'settings',
          component: SettingsView
        }
      ]
    }
  ]
})

router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  if (to.meta.requiresAuth && !token) {
    next('/login')
  } else {
    next()
  }
})

export default router
