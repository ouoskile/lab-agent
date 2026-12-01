<script setup lang="ts">
import {ref, reactive, onMounted} from "vue";
import {createEquipmentApi,deleteEquipmentApi,getEquipmentPageList,updateEquipmentApi} from "@/api/equipment.ts";
import {Search,Plus} from "@element-plus/icons-vue";
import {ElMessage, ElMessageBox} from "element-plus";
import {uploadFileApi} from "@/api/file.ts";
import {getLabPageList} from "@/api/lab.ts";
const params=reactive({
  page: 1,
  pageSize:10,
  keywords:'',
  lab_id:null

})
const loading =ref(false)
const tableData=ref<any[]>([])
const total=ref(0)
const dialogVisible=ref(false)
const labOptions=ref<any[]>([])
const formRef=ref()
const formLoading=ref(false)
const form = reactive({
  id: null,
  lab_id: null,
  name: '',
  description: '',
  img: '',
  spec: '',
  quantity: 1,
  status: 1
})

const rules = {
  lab_id: [{ required: true, message: '请选择实验室', trigger: 'change' }],
  name: [{ required: true, message: '请输入设备名称', trigger: 'blur' }],
  quantity: [{ required: true, message: '请输入数量', trigger: 'blur' }]
}
const resetForm =()=>{
  Object.assign(form,{
    id: null,
    lab_id: null,
    name: '',
    description: '',
    img: '',
    spec: '',
    quantity: 1,
    status: 1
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
    const res= form.id ? await updateEquipmentApi(form.id,form): await createEquipmentApi(form)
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
    id: row.id,
    lab_id: row.lab_id,
    name: row.name,
    description: row.description,
    img: row.img,
    spec: row.spec,
    quantity: row.quantity,
    status: row.status
  })
  dialogVisible.value=true
}
const handleDelete=async (row:any)=>{
  try {
    await ElMessageBox.confirm(`确认删除设备[${row.name}]?`,'确认删除',{type:"warning"})
    const res= await deleteEquipmentApi(row.id)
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
   const res =await  getEquipmentPageList({page: params.page, page_size: params.pageSize, keywords: params.keywords,lab_id: params.lab_id})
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
const loadLabs=async ()=>{
  const res= await getLabPageList({page:1,page_size:100})
  if(res.code===200){
    labOptions.value=res.data?.list
  }
}
onMounted(()=> {
  loadLabs()
  load()

})
</script>

<template>
  <div>
    <el-card style="max-width: 100%;">
      <template #header>
        <div style="font-size: 24px;font-weight: bold">
          <span>实验室设备管理</span>
        </div>
      </template>
      <div style="margin-bottom: 10px">
        <el-input placeholder="请输入名称或者查询 " v-model="params.keywords" style="width: 300px;margin-left: 20px;margin-right: 10px" clearable @keyup.enter="handleSearch"  @clear="handleSearch">

        </el-input>
        <el-select placeholder="请选择实验室 " v-model="params.lab_id" style="width: 200px;margin-right: 8px" @change="handleSearch" clearable @clear="handleSearch">
          <el-option v-for="item in labOptions" :key="item.id" :value="item.id" :label="item.name">
          </el-option>
        </el-select>
        <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
        <el-button type="success" :icon="Plus"  @click="handleCreate ">新增</el-button>

      </div>
      <el-table :header-cell-style="{backgroundColor:'rgb(215 215 253 / 0.55)'}" :data="tableData" style="width: 100%; " v-loading="loading">
<el-table-column prop="lab_name" label="所属实验室" />
<el-table-column prop="name" label="设备名称" />
  <el-table-column prop="img" label="图片" width="90">
    <template #default="{ row }">
      <div style="min-height: 50px">
      <img
      v-if="row.img"
      style="display: block; width: 50px; height: 50px; border-radius: 6px"
      :src="row.img"
      alt=""
      />
    </div>
    </template>
  </el-table-column>
  <el-table-column prop="spec" label="型号规格" />
    <el-table-column prop="quantity" label="数量" width="80" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'">
          {{ row.status === 1 ? '正常' : '维修' }}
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
        <el-form-item label="所属实验室" prop="lab_id">
        <el-select v-model="form.lab_id" placeholder="请选择实验室" style="width: 100%">
          <el-option
            v-for="item in labOptions"
            :key="item.id"
            :label="item.name"
            :value="item.id"
            />
        </el-select>
      </el-form-item>
      <el-form-item label="设备名称" prop="name">
        <el-input v-model="form.name" placeholder="请输入设备名称" />
      </el-form-item>
      <el-form-item label="说明">
        <el-input
          v-model="form.description"
          type="textarea"
          :rows="3"
          placeholder="请输入说明"
          />
      </el-form-item>
      <el-form-item label="图片">
        <el-upload
          :http-request="handleFileUpload"
          :show-file-list="false"
          accept="image/jpeg,image/png,image/gif,image/webp"
          :before-upload="beforeAvatarUpload"
          >
          <img
            v-if="form.img"
            :src="form.img"
            style="width: 80px; height: 80px; border-radius: 6px; display: block"
            />
          <el-button v-else type="primary" plain>上传图片</el-button>
        </el-upload>
      </el-form-item>
      <el-form-item label="型号规格">
        <el-input v-model="form.spec" placeholder="例如 RTX4090 24G" />
      </el-form-item>
      <el-form-item label="数量" prop="quantity">
        <el-input-number v-model="form.quantity" :min="1" :max="999" />
      </el-form-item>
      <el-form-item label="状态">
        <el-radio-group v-model="form.status">
          <el-radio :value="1">正常</el-radio>
          <el-radio :value="0">维修</el-radio>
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
