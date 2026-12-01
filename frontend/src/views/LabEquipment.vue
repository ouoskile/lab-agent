<script setup lang="ts">

import {Search} from "@element-plus/icons-vue";
import {ref, reactive, onMounted} from "vue";
import {useRoute,useRouter} from "vue-router";
import {getLab} from "@/api/lab.ts";
import {ElMessage} from "element-plus";
import {getEquipmentPageList} from "@/api/equipment.ts";
import ReserveDialog from "@/components/ReserveDialog.vue";
const reserveVisible=ref(false)
const route =useRoute()
const router=useRouter()
const lab=ref<any>(null)
const currentEquipment=ref<any>(null)
const loading =ref(false)
const tableData=ref<any[]>([])
const total=ref(0)
const params={
  page:1,
  page_size:10,
  keywords:'',
  lab_id:Number(route.query.lab_id)
}
const handleReserveLab=(

)=>{currentEquipment.value=null
  reserveVisible.value=true}
const handleReserveEquipment=(equipment:any)=>{
  currentEquipment.value=equipment
  reserveVisible.value=true
}
const  handleSearch= ()=>{
  params.page=1
   loadEquipment()
}
const loadLab= async ()=>{
  if (!params.lab_id ) {
    ElMessage.error('缺少实验室查询id')
    return
  }
  const res=await getLab(params.lab_id)
  if (res.code===200){
    lab.value=res.data
  }
}
const loadEquipment=async ()=> {
  loading.value = true
  try {
    const res = await getEquipmentPageList({
      page: params.page,
      page_size: params.page_size,
      keywords: params.keywords,
      lab_id: params.lab_id
    })
    if (res.code === 200) {
      tableData.value = res.data?.list
      total.value = res.data?.total
    }
  }
  finally{
    loading.value=false
  }

}
onMounted(()=>{
  loadLab()
  loadEquipment()
})

</script>

<template>
  <div>
      <el-card style="max-width: 100%;">
      <template #header>
        <div style="display: flex;justify-content: space-between;align-items: center">
          <el-button @click="$router.back()" icon="ArrowLeft">返回</el-button>
          <div style="font-size: 20px;font-weight: bold">
          <span style="position:absolute;left: 50%;transform: translateX(-50%);">{{lab?.name ||'实验室' }}设备列表</span>
            <div style= "margin-left: auto">
              <el-button type="primary" @click="handleReserveLab">预约实验室</el-button>
            </div>
          </div>
        </div>
      </template>
        <div v-if="lab" style="color: #666;margin-bottom: 16px ;background-color: #f5f7fa;padding: 10px">
          <div style="margin-bottom: 10px;">简介:{{lab.description}}</div>
          <div v-if="lab" style="color: #303133">位置： {{lab.location}}  <span style="margin: 0 10px"></span> 容纳：{{lab.capacity}}人 <span style="margin: 0 10px"></span> 开放时间：{{ lab.open_time && lab.close_time ? `${lab.open_time}-${lab.close_time}`:'-' }}<span style="margin: 0 10px"></span></div>
        </div>
       <el-table :header-cell-style="{backgroundColor:'rgb(215 215 253 / 0.55)'}" :data="tableData" style="width: 100%; " v-loading="loading">
  <el-table-column prop="img" label="图片" width="90">
    <template #default="{ row }">
      <div style="min-height: 80px ;display: flex;align-items: center">
      <el-image
      v-if="row.img"
      style="display: block; width: 60px; height:60px; border-radius: 6px"
      :src="row.img"
      :preview-src-list="[row.img]"
      :preview-teleported="true"
      alt=""
      />
    </div>
    </template>
  </el-table-column>
<el-table-column prop="name" label="设备名称" />
  <el-table-column prop="spec" label="型号规格" />
    <el-table-column prop="quantity" label="数量" width="80" />
      <el-table-column prop="status" label="状态" width="90">
        <template #default="{ row }">
          <el-tag :type="row.status === 1 ? 'success' : 'danger'">
          {{ row.status === 1 ? '正常' : '维修' }}
        </el-tag>
        </template>
      </el-table-column>
        <el-table-column label="操作" width="100" >
          <template #default="{row}">
            <el-button :disabled="!row.status" type="primary" text bg @click="handleReserveEquipment(row)">预约</el-button>
          </template>
        </el-table-column>
      </el-table>
         <div  style="margin-top:10px ;display: flex;justify-content: flex-end">
        <el-pagination v-model:current-page="params.page"  v-model:page-size="params.page_size" background layout="prev,pager,next" :total="total" @current-change="loadEquipment" />
      </div>
  </el-card>
        <reserve-dialog v-model:visible="reserveVisible" :lab-id="lab?.id" :lab-name="lab?.name" :equipment-id="currentEquipment?.id" :equipment-name="currentEquipment?.name">

    </reserve-dialog>
  </div>




</template>

<style scoped>

</style>