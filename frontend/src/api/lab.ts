import request from "@/utils/request.ts";


/*分页查询*/
export function getLabPageList(params:any) {
  return request({
    url: '/api/lab/list',
    method: 'get',
    params
  })
}
/*
* @param{Number}lab_id
* @returns
* */

export function getLab(lab_id:any) {
  return request({
    url: `/api/lab/${lab_id}`,
    method: 'get',

  })
}
/*新增*/
export function createLabApi(data:any) {
  return request({
    url: '/api/lab',
    method: 'post',
    data
  })
}
/*更新*/
export function updateLabApi(labId:any, data:any) {
  return request({
    url: `/api/lab/${labId}`,  //f"{}"
    method: 'put',
    data
  })
}
/*删除*/
export function deleteLabApi(labId:any) {
  return request({
    url: `/api/lab/${labId}`,
    method: 'delete',

  })
}


