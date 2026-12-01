<script setup lang="ts">
import {reactive, ref} from "vue";
import {User,Lock} from '@element-plus/icons-vue';
import {loginApi, registerApi} from "@/api/auth.ts";
import {ElMessage} from "element-plus";
import router from "@/router";


const form =reactive({
  username:'',
  password:'',
  confirmPassword:''
})

const  formRef=ref()

const loadingValue= ref(false)

const validatePass = (rule: any, value: string, callback: (err?: Error) => void) => {
  if (value === '') {
    callback(new Error('请确认密码'))
  } else {
    if (value !== form.password) {
      callback(new Error('两次密码输入不一致'))
    } else {
      callback()
    }
  }
}

const register=async()=> {
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
  loadingValue.value = true
  try {
    const res = await registerApi(form)

    if (res.code === 200) {
      ElMessage.success('注册成功')
      await router.push('/login')
    }
  }catch(e){
    // 错误提示由 request 拦截器统一处理
  } finally {
    loadingValue.value = false
  }
}
const rules={
  username:[
    {required:true,message:'请输入账号',trigger:'blur'}
  ],
  password:[
    {required:true,message:'请输入密码',trigger:'blur'},
    {min:6,max:20,message:'密码长度为6-20位',trigger:'blur'}
  ],
  confirmPassword:[
    {validator:validatePass,trigger:'blur'}
  ]
}
</script>
<template>
  <div class="register-container">
    <div class="register-box">
      <h1 style="text-align: center; font-size:24px;margin-bottom: 30px">欢迎注册实验室预约系统</h1>
      <el-form ref="formRef" :rules="rules" :model="form" label-width="0px" style="max-width: 100%">
        <el-form-item prop="username">
          <el-input size="large" v-model="form.username" placeholder="请输入账号  " :prefix-icon="User" />
      </el-form-item>
        <el-form-item prop="password">
          <el-input type="password" size="large" v-model="form.password" placeholder="请输入密码  " :prefix-icon="Lock" show-password/>
        </el-form-item>
        <el-form-item prop="confirmPassword">
          <el-input type="password" size="large" v-model="form.confirmPassword" placeholder="请确认密码  " :prefix-icon="Lock" show-password/>
        </el-form-item>
        <div>
          <el-button size="large" type="primary" :loading="loadingValue" style="width: 100%" @click="register"> 注册 </el-button>
          <div style="text-align: right;margin-top:  20px;justify-content: center" >已有账号？请<router-link style="color: var(--el-color-primary)" to="/login">去登录</router-link>
          </div>
        </div>
      </el-form>
    </div>

  </div>


</template>

<style scoped>
.register-container{
  height: 100vh;
  display: flex;
  justify-content: center;
  align-items: center;
}
.register-box{
  width: 380px;
  border-radius: 8px;
  box-shadow: 0 8px 12px rgba(0,0,0,0.1);
  padding: 30px;
  text-align: center ;
  background-color: aliceblue;
}
</style>