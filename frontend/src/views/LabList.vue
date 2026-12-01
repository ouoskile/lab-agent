<script setup lang="ts">

import { Search } from "@element-plus/icons-vue";
import {onMounted, reactive, ref} from "vue";
import {getLabPageList} from "@/api/lab.ts";
import {ElMessage, ElMessageBox} from "element-plus";
import router from "@/router";
import ReserveDialog from "@/components/ReserveDialog.vue";

const reserveVisible=ref(false)
const params=reactive({
  page: 1,
  page_size:10,
  keywords:''
})
const loading =ref(false)
const currentLab=ref<any>(null)
const tableData=ref<any[]>([])
const total=ref(0)
const handleViewEquipment=(lab:any)=>{
    router.push({path:'/manager/lab-equipment',query:{lab_id:lab.id}})
}

const handleReserve=(lab:any)=>{
  currentLab.value=lab
  reserveVisible.value=true
}
const load=async ()=>{
  loading.value=true
  try {
   const res =await  getLabPageList(params)
    if(res.code===200){
      tableData.value=res.data?.list
      total.value=res.data?.total
    }
  }
  finally {
    loading.value=false
  }
}
const  handleSearch= ()=>{
  params.page=1
   load()
}

onMounted(()=>{
  load()
})

</script>

<template>
    <el-card style="max-width: 100%;">
      <template #header>
        <div style="font-size: 24px;font-weight: bold">
          <span>实验室列表</span>
        </div>
      </template>
      <div style="margin-bottom: 10px">
        <el-input placeholder="请输入名称查询 " v-model="params.keywords" style="width: 300px;margin-left: 20px;margin-right: 10px" clearable @keyup.enter="handleSearch"  @clear="handleSearch">

        </el-input>
        <el-button type="primary" :icon="Search" @click="handleSearch">查询</el-button>
      </div>
      <div>
        <el-row :gutter="16" v-loading="loading">
          <el-col v-for="item in tableData" :key="item.id" :span="6" style="margin-bottom: 16px">
            <el-card shadow="hover">
              <img  v-if="item.img" :src="item.img" alt="" style="display: block;width: 100% ;height: 150px;object-fit: cover ;border-radius: 8px">
                <div v-else style="width: 100%;height: 150px;background-color:#ffffff; border-radius: 6px"></div>
                <div style="font-weight:bold;font-size: 16px;margin-top:10px ">{{item.name}}</div>
                <div style="font-size: 13px;margin-top: 6px;color: #8c939d">位置：{{item.location ||'-'}}</div>
                <div style="font-size: 13px;margin-top: 4px;color: #8c939d">容量：{{item.capacity}}</div>
                <div style="font-size: 13px;margin-top: 4px;color: #8c939d">开放时间：{{ item.open_time && item.close_time ? `${item.open_time}-${item.close_time}`:'-' }}</div>
                <div style="margin-top: 12px;display: flex;gap:8px">
                  <el-button style="flex: 1" @click="handleViewEquipment(item)" type="primary" >查看设备</el-button>
                  <el-button style="flex: 1" @click="handleReserve(item)" :disabled="item.status !== 1" :type="item.status === 0 ? 'danger' : item.status === 1 ? 'success':'info'">{{ item.status === 0 ? '不可预约' : item.status === 1 ? '预约' :'维修中'}}</el-button>
                </div>
            </el-card>

          </el-col>
        </el-row>
        <div  style="margin-top:10px ;display: flex;justify-content: flex-end">
        <el-pagination v-model:current-page="params.page"  v-model:page-size="params.page_size" background layout="prev,pager,next" :total="total" @current-change="load" />
        </div>
      </div>
    </el-card>
    <reserve-dialog v-model:visible="reserveVisible" :lab-id="currentLab?.id" :lab-name="currentLab?.name">

    </reserve-dialog>

</template>

<style scoped>

</style>