
import { createRouter, createWebHistory } from 'vue-router'
import {getToken,getUserInfo} from "@/utils/auth.ts";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {path:'/', redirect:'/manager/home'},
    {path:'/login', name:'Login',component:()=>import('@/views/Login.vue')},
    {path:'/manager', name:'Layout',component:()=>import('@/layouts/Layout.vue'),
      children: [
      {path:'home', name:'Home',component:()=>import('@/views/Home.vue')},
      {path:'lab', name:'Lab',component:()=>import('@/views/Lab.vue')},
      {path:'profile', name:'profile',component:()=>import('@/views/Profile.vue')},
      {path:'password', name:'Password',component:()=>import('@/views/Password.vue')},
      {path:'user', name:'User',component:()=>import('@/views/User.vue')},
      {path:'equipment', name:'Equipment',component:()=>import('@/views/Equipment.vue')},
      {path:'lab-list', name:'LabList',component:()=>import('@/views/LabList.vue')},
      {path:'lab-equipment', name:'LabEquipment',component:()=>import('@/views/LabEquipment.vue')},
      {path:'my-reservation', name:'MyReservation',component:()=>import('@/views/MyReservation.vue')},
      {path:'audit-reservation', name:'AuditReservation',component:()=>import('@/views/AuditReservation.vue')},
      {path:'ai-chat', name:'AiChat',component:()=>import('@/views/AiChat.vue')},
      ]},
    {path:'/register', name:'Register',component:()=>import('@/views/Register.vue')},

  ],
})
//路由守卫,验证token + 管理员页面权限
router.beforeEach((to)=>{
  const token=getToken()
  if(to.path=='/login'||to.path=='/register'){
    return true
  }
  if(!token) return '/login'
  const adminOnly=['/manager/user','/manager/lab','/manager/equipment','/manager/audit-reservation']
  if(adminOnly.includes(to.path) && getUserInfo()?.role!=='admin'){
    return '/manager/home'
  }
  return true
})

export default router
