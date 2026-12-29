import { createRouter, createWebHistory } from 'vue-router'
import LoginView from '../views/LoginView.vue'
import RegisterView from '../views/RegisterView.vue'
import AdminDashboard from '@/views/AdminDashboard.vue'
import StaffDashboard from '@/views/StaffDashboard.vue'
import UserDashboard from '@/views/UserDashboard.vue'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/',
      redirect: '/login',
    },
    {
      path: '/login',
      name: 'login',
      // route level code-splitting
      // this generates a separate chunk (About.[hash].js) for this route
      // which is lazy-loaded when the route is visited.
      component: LoginView,
    },
    {
      path: '/register',
      name: 'register',
      component: RegisterView,
    },
    {
      path: '/admin_dashboard',
      name : 'admin_dashboard',
      component: AdminDashboard
    },
    {
      path: '/staff_dashboard',
      name: 'staff_dashboard',
      component: StaffDashboard
    },
    {
      path: '/user_dashboard',
      name: 'user_dashboard',
      component: UserDashboard
    }
  ],
})

export default router
