import { createRouter, createWebHistory } from 'vue-router'
import HomeView from '../components/HomeView.vue'
import LoginView from '../components/LoginView.vue'
import RegisterView from '../components/RegisterView.vue'
import AdminView from '../components/AdminView.vue'
import StaffView from '../components/StaffView.vue'
import UserView from '../components/UserView.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      name: 'home',
      component: HomeView
    },
    {
      path: '/login',
      name: 'login',
      component: LoginView
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView
    },
    {
      path: '/admin',
      name: 'admin',
      component: AdminView,
      meta: { requiresAuth: true, role: 'admin' }
    },
    {
      path: '/staff',
      name: 'staff',
      component: StaffView,
      meta: { requiresAuth: true, role: 'staff' }
    },
    {
      path: '/user',
      name: 'user',
      component: UserView,
      meta: { requiresAuth: true, role: 'user' }
    }
  ]
})

// Simple Navigation Guard
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('token')
  const role = localStorage.getItem('role')

  if (to.matched.some(record => record.meta.requiresAuth)) {
    if (!token) {
      next('/login')
    } else {
      const requiredRole = to.meta.role
      if (requiredRole && role !== requiredRole) {
        // Role mismatch: redirect to home or correct role dashboard
        if (role === 'admin') next('/admin')
        else if (role === 'staff') next('/staff')
        else if (role === 'user') next('/user')
        else next('/')
      } else {
        next()
      }
    }
  } else {
    // If logged in and tries to access login/register/home, optionally redirect to dashboard
    if (token && (to.path === '/login' || to.path === '/register')) {
      if (role === 'admin') next('/admin')
      else if (role === 'staff') next('/staff')
      else if (role === 'user') next('/user')
      else next()
    } else {
      next()
    }
  }
})

export default router