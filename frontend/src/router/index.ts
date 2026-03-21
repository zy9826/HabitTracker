import { createRouter, createWebHistory } from 'vue-router';
import { useAuthStore } from '../stores/auth';

const AppShell = () => import('../components/layout/AppShell.vue');
const LoginView = () => import('../views/LoginView.vue');
const CalendarView = () => import('../views/CalendarView.vue');
const CategoriesView = () => import('../views/CategoriesView.vue');
const DashboardView = () => import('../views/DashboardView.vue');
const ItemsView = () => import('../views/ItemsView.vue');
const SettingsView = () => import('../views/SettingsView.vue');
const TagsView = () => import('../views/TagsView.vue');

export const router = createRouter({
  history: createWebHistory(),
  routes: [
    {
      path: '/login',
      name: 'login',
      component: LoginView,
      meta: { requiresAuth: false },
    },
    {
      path: '/',
      component: AppShell,
      meta: { requiresAuth: true },
      children: [
        {
          path: '',
          name: 'dashboard',
          component: DashboardView,
        },
        {
          path: 'calendar',
          name: 'calendar',
          component: CalendarView,
        },
        {
          path: 'items',
          name: 'items',
          component: ItemsView,
        },
        {
          path: 'categories',
          name: 'categories',
          component: CategoriesView,
        },
        {
          path: 'tags',
          name: 'tags',
          component: TagsView,
        },
        {
          path: 'settings',
          name: 'settings',
          component: SettingsView,
        },
      ],
    },
  ],
});

router.beforeEach((to) => {
  const authStore = useAuthStore();

  if (to.meta.requiresAuth && !authStore.isAuthenticated) {
    return { name: 'login' };
  }

  if (to.name === 'login' && authStore.isAuthenticated) {
    return { name: 'dashboard' };
  }

  return true;
});
