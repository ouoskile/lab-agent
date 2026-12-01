import request from '@/utils/request.ts'

export function uploadFileApi(file:any){
    const formData=new FormData( )
    formData.append('file',file)
    return request({
        url:'/api/files/upload',
        method:'post',
        data:formData,
        headers:{'Content-Type':'multipart/form-data'}
    })
}