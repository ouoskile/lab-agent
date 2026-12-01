import axios, { type AxiosRequestConfig } from "axios"
import {getToken, logout} from "@/utils/auth"
import {ElMessage} from "element-plus";
import router from "@/router";

const service= axios.create({
    baseURL:import.meta.env.VITE_API_BASE_URL,
    timeout:30000,
})
//请求拦截
service.interceptors.request.use((config)=>{
    const token=getToken()
    if(token){
        config.headers.Authorization=`Bearer ${token}`
    }
    return config
},(err)=>Promise.reject(err))

//返回拦截
service.interceptors.response.use((res)=>{
    const data= res.data
    if (data.code!==200){
        ElMessage.error(data.message||'请求失败')
        if (data.code===401){
            logout()
            router.push("/login")
        }
        // 业务失败必须 reject，否则调用方会继续走成功分支
        return Promise.reject(new Error(data.message||'请求失败'))
    }
    return data

},err=>{
    if(err.response){
       const httpStatusCode= err.response.status
         if (httpStatusCode==401){
             ElMessage.error('登录状态已失效，请重新登录 ')
            logout()
            router.push("/login")

        }else {
             ElMessage.error(err.response.data?.message||'请求失败')
        }

    }else {//后端没启动，网络异常
             ElMessage.error('网络异常，请检查网络')
        }
         return Promise.reject(err)
})
const request = service as unknown as <T = any>(config: AxiosRequestConfig) => Promise<any>
export default request

