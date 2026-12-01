import request from "@/utils/request.ts";


/*分页查询*/
export function getEquipmentPageList(params:any) {
  return request({
    url: '/api/equipment/list',
    method: 'get',
    params
  })
}
/*新增*/
export function createEquipmentApi(data:any) {
  return request({
    url: '/api/equipment',
    method: 'post',
    data
  })
}
/*更新*/
export function updateEquipmentApi(equipmentId:any, data:any) {
  return request({
    url: `/api/equipment/${equipmentId}`,  //f"{}"
    method: 'put',
    data
  })
}
/*删除*/
export function deleteEquipmentApi(equipmentId:any) {
  return request({
    url: `/api/equipment/${equipmentId}`,
    method: 'delete',

  })
}


