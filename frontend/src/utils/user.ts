// 仅供页面setup函数使用
import {ref} from "vue"
import {getUserInfo,setToken,setUserInfo} from "@/utils/auth.ts"


const userInfo=ref(getUserInfo())//响应对象可以实时更新最新值

export function useUser(){
    function saveLoginData(data:any){
        setToken(data.token)
        setUserInfo(data.user)
        userInfo.value=data.user
    }

    function updateUser(user:string){
        setUserInfo(user)
        userInfo.value=user
    }

    function reloadUser(){
        userInfo.value=getUserInfo()
    }

    return{
        userInfo,
        saveLoginData,
        updateUser,
        reloadUser
    }
}



