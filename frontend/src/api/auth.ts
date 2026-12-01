//登录请求

import request from "@/utils/request"
export function loginApi(data:any){
    return request({
        url:'api/auth/login',
        method:'post',
        data

    })
}
export function registerApi(data:any){
    return request({
        url:'api/auth/register',
        method:'post',
        data

    })
}