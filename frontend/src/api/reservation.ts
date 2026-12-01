import request from '@/utils/request'

/*创建预约*/
export function createReservationApi(data:any){
    return  request({
        url:'/api/reservation',
        method:'post',
        data
    })
}

/*查询预约*/
export function getReservationPageList(params:any){
    return  request({
        url:'/api/reservation/list',
        method:'get',
        params
    })
}
/*取消预约*/
export function cancelReservationApi(id:any){
    return  request({
        url:`/api/reservation/${id}/cancel`,
        method:'put',
    })
}
export function auditReservationApi(id:any,status:number){
    return  request({
        url:`/api/reservation/${id}/audit`,
        method:'put',
        data:{status}
    })
}
