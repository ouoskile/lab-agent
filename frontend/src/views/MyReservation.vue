<script setup lang="ts">


import {onMounted, reactive, ref} from "vue";
import {cancelReservationApi, getReservationPageList} from "@/api/reservation.ts";
import {ElMessage, ElMessageBox} from "element-plus";

const tableData=ref<any[]>([])
const total=ref(0)
const loading=ref(false)
const params=reactive({
  page:1,
  page_size:10,
  status:null})
const load=async ()=>{
  loading.value=true
  try {
    const res=await getReservationPageList(params)
    if(res.code===200){
      tableData.value=res.data?.list
      total.value=res.data?.total
    }

  }finally {
    loading.value=false

  }
}
const statusType = (status: number | string | undefined | null): any => {
  const map: Record<string, string> = { "0": "warning", "1": "success", "2": "danger", "3": "info" }
  const key = String(status ?? '').trim()
  return map[key] ?? "-"
}

const statusText = (status: number | string | undefined | null): string => {
  const map: Record<string, string> = { "0": "待审核", "1": "已通过", "2": "已拒绝", "3": "已取消" }
  const key = String(status ?? '').trim()
  return map[key] ?? "-"
}
const handleCancel=async (row:any)=>{
  try {
    await ElMessageBox.confirm(`确认取消预约[${row.lab_name }]`,'确认删除',{type:"warning"})
    const res= await cancelReservationApi(row.id)
    if (res.code===200){
      ElMessage.success('取消预约成功')
      load()
    }
  }catch(err){

  }
}

const handleSearch=()=>{
  params.page=1
  load()
}

onMounted(()=>{
  load()
})
</script>

<template>
  <div>
    <el-card>
      <template #header>
          <div style="margin-bottom: 10px">
            <span>我的预约记录</span>
          </div>
      </template>
      <div>
      <el-select placeholder="请选择状态 " v-model="params.status" style="width: 200px;margin-right: 8px" @change="handleSearch" clearable @clear="handleSearch">
      <el-option  :value="0" label="待审核"/>
      <el-option  :value="1" label="已通过"/>
      <el-option  :value="2" label="已拒绝"/>
      <el-option  :value="3" label="已取消"/>

      </el-select>
        <el-button type="primary" @click="handleSearch">查询</el-button>
      </div>
      <el-table
      :header-cell-style="{backgroundColor:'#ffffff',color:'#333'}"
      :data="tableData"
      style="width: 100%"
      v-loading="loading">
        <el-table-column prop="lab_name" label="实验室"/>
        <el-table-column label="预约类型">
          <template #default="{row}">
            <el-tag :type="row.type==='实验室'?'success':'primary'">{{row.type}}</el-tag>

          </template>
        </el-table-column>
        <el-table-column prop="equipment_name" label="设备">
          <template #default="{row}">
            {{row.equipment_name||'-'}}
          </template>
        </el-table-column>
        <el-table-column prop="date" label="日期"/>
        <el-table-column label="预约时段">
          <template #default="{row}">
            {{row.start_time}}-{{row.end_time}}
          </template>
        </el-table-column>
        <el-table-column prop="remark" label="备注">
        </el-table-column>
        <el-table-column label="预约状态" width="100">
          <template #default="{row}">
          <el-tag :type="statusType(row.status)">{{statusText(row.status)}}</el-tag>
          </template>
        </el-table-column>
                <el-table-column label="操作" width="100" >
          <template #default="{row}">
            <el-button v-if="row.status===0" type="danger" text bg @click="handleCancel(row)">删除 </el-button>
          </template>
        </el-table-column>
      </el-table>
      <div  style="margin-top:10px ;display: flex;justify-content: flex-end">
        <el-pagination v-model:current-page="params.page"  v-model:page-size="params.page_size" background layout="prev,pager,next" :total="total" @current-change="load" />
      </div>
    </el-card>
  </div>
</template>

