<script setup lang="ts" >
import {
  Menu as IconMenu,
  Setting,
  User,
  House as home,
  OfficeBuilding, Tickets, ChatDotRound
} from "@element-plus/icons-vue";
import router from "@/router";
import {logout} from "@/utils/auth.ts";
import {useUser} from "@/utils/user.ts";
const handleCommand=(command:any)=>{
  if (command==='profile'){
    router.push('/manager/profile')
  }else if(command==='password'){
    router.push('/manager/password')
  } else if(command==='logout'){
    logout()
    router.push('/login')
  }
}

const {userInfo}=useUser()
</script>


<template>
  <div class="common-layout">
    <el-container style="min-height: 100vh">
      <el-header style="display: flex;border-bottom: 1px solid #ddd ">
        <div style="flex: 1; display: flex;align-items: center;font-size: 40px;font-weight:bold">
          <img style="width: 40px  " src="@/assets/imgs/logo.png" alt="">
          <div style="margin-left:20px ">智能实验室预约系统</div>
        </div>
        <div style="display: flex;align-items: center;cursor: pointer">
         <el-dropdown @command="handleCommand">
           <div style="display: flex;align-items: center;cursor: pointer">
             <img :src="userInfo?.avatar" alt="" style="width: 30px;border-radius: 50%">
             <div style="margin-left: 3px">{{ userInfo?.name }}</div>
           </div>
           <template #dropdown>
            <el-dropdown-menu>
              <el-dropdown-item command="profile">个人信息</el-dropdown-item>
              <el-dropdown-item command="password">修改密码</el-dropdown-item>
              <el-dropdown-item divided command="logout">退出登录</el-dropdown-item>
            </el-dropdown-menu>
          </template>
           </el-dropdown>
        </div>
      </el-header>
      <el-container>
        <el-aside width="200px" style="background-color: white ">
          <el-menu router :default-active="router.currentRoute.value.path" style="height: 100% " defult-active="/home">
             <el-menu-item  index="/manager/home">
              <el-icon><icon-menu /></el-icon>
                <span>系统首页</span>
            </el-menu-item>
            <el-menu-item  index="/manager/ai-chat">
              <el-icon><ChatDotRound /></el-icon>
                <span>AI智能助手</span>
            </el-menu-item>
             <el-menu-item index="/manager/lab-list" v-if="userInfo?.role==='student'">
              <el-icon><office-building /></el-icon>
                <span>实验室列表</span>
            </el-menu-item>
            <el-menu-item index="/manager/my-reservation" v-if="userInfo?.role==='student'">
              <el-icon><Tickets  /></el-icon>
                <span>我的预约</span>
            </el-menu-item>
            <el-menu-item index="/manager/lab" v-if="userInfo?.role==='admin'">
              <el-icon><home /></el-icon>
                <span>实验室管理</span>
            </el-menu-item>
             <el-menu-item index="/manager/equipment"  v-if="userInfo?.role==='admin'">
              <el-icon><Setting/></el-icon>
                <span>设备管理</span>
            </el-menu-item>
            <el-menu-item index="/manager/audit-reservation"  v-if="userInfo?.role==='admin'">
              <el-icon><Setting/></el-icon>
                <span>预约审核</span>
            </el-menu-item>
             <el-menu-item index="/manager/user" v-if="userInfo?.role==='admin'">
              <el-icon><user/></el-icon>
                <span>用户管理</span>
            </el-menu-item>
          </el-menu>

        </el-aside>
        <el-main style=" background-color: azure ">
          <router-view/>
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>


