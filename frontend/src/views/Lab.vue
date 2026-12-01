<script setup lang="ts">
import {ref, reactive, onMounted} from "vue";
import {createLabApi,deleteLabApi,getLabPageList,updateLabApi} from "@/api/lab.ts";
import {Search,Plus} from "@element-plus/icons-vue";
import {ElMessage, ElMessageBox} from "element-plus";
import {uploadFileApi} from "@/api/file.ts";
const params=reactive({
  page: 1,
  pageSize:10,
  keywords:''
})
const loading =ref(false)
const tableData=ref<any[]>([])
const total=ref(0)
const dialogVisible=ref(false)
const formRef=ref()
const formLoading=ref(false)
const form = reactive({
    id:null as any,
    name:'',
    description:'',
    img:'',
    location:'',
    capacity:0,
    open_time:'',
    close_time:'',
    status:1
})
const rules = {
  name: [{ required: true, message: '请输入实验室名称', trigger: 'blur' }],
  capacity: [{ required: true, message: '请输入容量  ', trigger: 'blur' }],

}
const resetForm =()=>{
  Object.assign(form,{
      id:null,
      name:'',
      description:'',
      img:'',
      location:'',
      capacity:20,
      open_time:'08:00',
      close_time:'18:00',
      status:1
})}
const handleCreate=()=>{
  resetForm()
  dialogVisible.value=true
}
const  handleSearch= ()=>{
  params.page=1
   load()
}
const handleSave=async() =>{
  if (!formRef.value) return
  const valid = await formRef.value.validate().catch(() => false)
  if (!valid) return
    formLoading.value=true
  try {
    const res= form.id ? await updateLabApi(form.id,form): await createLabApi(form)
      if(res.code===200){
        dialogVisible.value=false
        ElMessage.success('操作成功')
        load()
    }
  }finally {
    formLoading.value=false
  }
}
const handleEdit=(row:any)=>{
  resetForm()
  Object.assign(form,{
    id:row.id,
    name:row.name,
    description:row.description,
    img:row.img,
    location:row.location,
    capacity:row.capacity,
    open_time:row.open_time,
    close_time:row.close_time,
    status:row.status

  })
  dialogVisible.value=true
}
const handleDelete=async (row:any)=>{
  try {
    await ElMessageBox.confirm(`确认删除实验室[${row.name}]?`,'确认删除',{type:"warning"})
    const res= await deleteLabApi(row.id)
    if (res.code===200){
      ElMessage.success('删除 成功')
      load()
    }
  }catch(err){

  }
}
 //加载分页数据
const load=async ()=>{
  loading.value=true
  try {
   const res =await  getLabPageList({page: params.page, page_size: params.pageSize, keywords: params.keywords})
    if(res.code===200){
      tableData.value=res.data?.list
      total.value=res.data?.total
    }

  }
  finally {
    loading.value=false
  }
}
const beforeAvatarUpload = (file: File) => {
  const imageTypes = ['image/jpeg', 'image/png', 'image/gif', 'image/webp']
  if (!imageTypes.includes(file.type)) {
    ElMessage.error("只能上传图片")
    return false
  }
  if (file.size / 1024 / 1024 > 5) {
    ElMessage.error("上传大小不能超过5MB")
    return false
  }
  return true
}

const handleFileUpload = async ({ file }: { file: File }) => {
  try {
    const res = await uploadFileApi(file)
    if (res.code === 200) {
      form.img = res.data?.url
    }
  } catch (err) {
    ElMessage.error("上传失败")
  }
}
onMounted(()=> {
  load()

})
</script>

<template>
  <div>
    <el-card style="max-width: 100%;">
      <template #header>
        <div style="font-size: 24px;font-weight: bold">
          <span>实验室管理</span>
        </div>
      </template>
      <div style="margin-bottom: 10px">
        <el-input placeholder="请输入名称查询 " v-model="params.keywords" style="width: 300px;margin-left: 20px;margin-right: 10px" clearable @keyup.enter="handleSearch"  @clear="handleSearch">

        </el-input>
        <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
        <el-button type="success" :icon="Plus"  @click="handleCreate ">新增</el-button>

      </div>
      <el-table :header-cell-style="{backgroundColor:'rgb(215 215 253 / 0.55)'}" :data="tableData" style="width: 100%; " v-loading="loading">
        <el-table-column prop="name" label="名称"/>
        <el-table-column prop="description" label="简介"/>
        <el-table-column prop="img" label="封面" width="90">
          <template #default="{row}">
            <div style="margin-right: 50px"> </div>
            <img style="display: block;width: 70px;height: 70px;"
                 v-if="row.img"
                 :src="row.img"
                 alt="">
          </template>
        </el-table-column>
        <el-table-column prop="location" label="位置" />
        <el-table-column prop="capacity" label="容量人数" width="90" />
        <el-table-column  label="开放时间">
          <template #default="{row}">
            <el-tag :type="row.status === 1 ?'success':'danger'">
             {{row.open_time}}-{{row.close_time}}
            </el-tag>
            </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100" >
          <template #default="{row}">
            <el-tag :type="row.status === 1 ?'success':'danger'">
             {{row.status ===1 ? '开启':'关闭'}}
            </el-tag>
            </template>
        </el-table-column>
        <el-table-column label="操作" width="160" >
          <template #default="{row}">
            <el-button type="primary" text bg @click="handleEdit(row)">编辑 </el-button>
            <el-button type="danger" text bg @click="handleDelete(row)">删除 </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div  style="margin-top:10px ;display: flex;justify-content: flex-end">
        <el-pagination v-model:current-page="params.page"  v-model:page-size="params.pageSize" background layout="prev,pager,next" :total="total" @current-change="load" />
      </div>
    </el-card>
    <el-dialog v-model="dialogVisible" :title="form.id?'编辑':'新增'" width="450">
      <el-form ref="formRef" :rules="rules" :model="form" label-width="100px" style="width: 100%;padding-right: 30px;padding-top: 10px " v-loading="formLoading">
        <el-form-item label="名称" prop="name">
          <el-input v-model="form.name" placeholder="请输入名称"></el-input>
        </el-form-item>
        <el-form-item label="简介">
          <el-input type="textarea" v-model="form.description" placeholder="请输入简介"></el-input>
        </el-form-item>
            <el-form-item label="封面">
          <el-upload
            :http-request="handleFileUpload"
            :show-file-list="false"
            accept="image/jpeg,image/png,image/gif,image/webp"
            :before-upload="beforeAvatarUpload"
          >
            <img v-if="form.img" :src="form.img" style="width: 100%; padding-right: 30px; padding-top: 16px"/>
            <el-icon v-else class="avatar-uploader-icon"><Plus /></el-icon>
          </el-upload>
            </el-form-item>
        <el-form-item label="位置" >
          <el-input type="textarea" v-model="form.location" placeholder="请输入位置"></el-input>
        </el-form-item>
        <el-form-item label="容量" prop="capacity">
          <el-input :min="1" v-model="form.capacity" placeholder="请输入实验室的容量"></el-input>
        </el-form-item>
          <el-form-item label="开放时间">
            <el-time-picker
            v-model="form.open_time"
            value-format="HH:mm"
            placeholder="开始时间"
            style="width: 140px;margin-right: 8px"
          />
            <el-time-picker
            v-model="form.close_time"
            value-format="HH:mm"
            placeholder="结束时间"
            style="width: 140px"
          />
          </el-form-item>
        <el-form-item label="状态" prop="status">
          <el-radio-group v-model="form.status">
            <el-radio :value="1">开放</el-radio>
            <el-radio :value="0">关闭</el-radio>
          </el-radio-group>
        </el-form-item>

      </el-form>
      <template #footer>
        <el-button @click="dialogVisible=false">取消</el-button>
        <el-button type="primary" :loading="formLoading" @click="handleSave">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<style scoped>

</style>
