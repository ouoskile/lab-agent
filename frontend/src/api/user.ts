import request from "@/utils/request.ts";

/*获取当前登录用户*/
export function getUserInfo(){
    return request({
        url:'/api/user/me',
        method:'get',
    })
}
/*修改当前登录用户的个人信息*/

export function updateUserInfo(data:any){
    return request({
        url:'/api/user/me',
        method:'put',
        data

    })
}
/*修改当前登录用户的密码*/
export function updatePassword(data:any) {
  return request({
    url: '/api/user/password',
    method: 'put',
    data
  })
}
/*分页查询当前用户的列表*/
export function getUserPageList(params:any) {
  return request({
    url: '/api/user/list',
    method: 'get',
    params
  })
}
/*新增用户*/
export function createUserApi(data:any) {
  return request({
    url: '/api/user',
    method: 'post',
    data
  })
}
/*更新用户*/
export function updateUserApi(userId:any, data:any) {
  return request({
    url: `/api/user/${userId}`,  //f"{}"
    method: 'put',
    data
  })
}
/*删除用户*/
export function deleteUserApi(userId:any) {
  return request({
    url: `/api/user/${userId}`,
    method: 'delete',

  })
}


