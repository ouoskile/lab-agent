<template>
  <div>
    <el-card shadow="hover" style="border-radius:12px">
      <template #header>
        <div style="display:flex;align-items:center;gap:8px;font-size:16px;font-weight:500;color:#303133">
          <el-icon size="18"><ChatDotRound /></el-icon>
          <span>AI智能助手</span>
        </div>
      </template>
      <div
        ref="listRef"
        style="height: 480px;overflow-y: auto;padding: 16px 12px;background-color: #f7f8fa;border-radius:10px;scrollbar-width:thin"
      >
        <div
          v-for="(item,index) in messages"
          :key="index"
          :style="{
            display:'flex',
            justifyContent:item.role==='user'?'flex-end':'flex-start',
            marginBottom: '16px'
          }"
        >
          <div
            :style="{
              maxWidth: item.role === 'user' ? '48%' : '65%',
              width: 'fit-content',
              padding:'8px 12px',
              borderRadius:'12px',
              backgroundColor:item.role==='user'?'#409eff':'#ffffff',
              color:item.role==='user'?'white':'#303133',
              whiteSpace:'pre-wrap',
              boxShadow:'0 2px 8px rgba(0,0,0,0.08)'
            }"
          >
            <div
              v-if="item.role === 'assistant' && item.status"
              style="margin-bottom: 6px; font-size: 12px; color: #909399"
            >
              {{ item.status }}
            </div>

            <div
              v-if="item.role === 'assistant' && item.steps?.length"
              style="margin-bottom: 8px; font-size: 12px; color: #909399; line-height: 1.5"
            >
              <div v-for="(step, i) in item.steps" :key="i">· {{ step }}</div>
            </div>
            <div v-html="parseMarkdown(item.content)"></div>
          </div>
        </div>
      </div>
      <div style="margin-top: 16px;display: flex;gap:10px;align-items: flex-end">
        <el-input
          v-model="input"
          type="textarea"
          :rows="2"
          @keydown="handleKeydown"
          placeholder="问问实验室怎么预约、开放时间、取消预约..."
          resize="none"
        />
        <el-button type="primary" @click="handleSend" :loading="loading" style="height:40px;border-radius:8px">发送</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup lang="ts">
import { nextTick, ref, watch } from "vue";
import { chatStreamApi } from "@/api/ai.ts";
import { marked } from "marked";
import DOMPurify from "dompurify";
import { ElMessage, ElIcon } from "element-plus";
import { ChatDotRound } from "@element-plus/icons-vue";

type MessageItem = {
  role: "user" | "assistant";
  content: string;
  status?: string;
  steps?: string[];
};

const messages = ref<MessageItem[]>([
  {
    role: "assistant",
    content: "您好，我是实验室助手。你可以向我提问怎么预约，取消。也可以让我预约明天下午的科学实验室，确认后我会帮你提交"
  }
]);
const listRef = ref<HTMLDivElement>();
const input = ref("");
const loading = ref(false);

// 滚动到底部
const scrollToBottom = async () => {
  await nextTick();
  if (listRef.value) {
    listRef.value.scrollTop = listRef.value.scrollHeight;
  }
};

// 监听消息自动滚动
watch(messages, scrollToBottom, { deep: true });

// 回车发送，Shift+Enter换行
const handleKeydown = (e: any) => {
  if (e.key === "Enter" && !e.shiftKey) {
    e.preventDefault();
    handleSend();
  }
};

const handleSend = async () => {
  const text = input.value.trim();
  if (!text || loading.value) return;

  messages.value.push({ role: "user", content: text });
  input.value = "";
  loading.value = true;
  await scrollToBottom();

  // 先入列占位，再从数组里取回响应式代理：直接改 push 前的原始对象不会触发视图更新
  messages.value.push({
    role: "assistant",
    content: "",
    status: "正在思考…",
    steps: []
  });
  const assistantItem = messages.value[messages.value.length - 1]!;

  // 组装历史上下文，剔除status/steps
  const history = messages.value
    .slice(0, -1)
    .map(({ role, content }) => ({ role, content }));

  try {
    await chatStreamApi({ messages: history }, (evt: any) => {
      switch (evt.type) {
        case "status":
          assistantItem.status = evt.message || "正在思考…";
          break;
        case "tool_start": {
          const label = evt.label || evt.name || "工具";
          assistantItem.status = `正在${label}…`;
          assistantItem.steps!.push(`开始：${label}`);
          break;
        }
        case "tool_end": {
          const label = evt.label || evt.name || "工具";
          assistantItem.status = `${label}完成`;
          assistantItem.steps!.push(`完成：${label}`);
          break;
        }
        case "token":
          assistantItem.content += evt.content || "";
          assistantItem.status = "";
          break;
        case "done":
          assistantItem.status = "";
          break;
        case "error":
          assistantItem.status = "";
          if (!assistantItem.content) {
            assistantItem.content = evt.message || "请求失败";
          }
          ElMessage.error(evt.message || "请求失败");
          break;
      }
      scrollToBottom();
    });
  } catch (err: any) {
    assistantItem.status = "";
    if (!assistantItem.content) {
      assistantItem.content = err.message || "网络异常";
    }
    ElMessage.error(err.message || "网络异常");
  } finally {
    loading.value = false;
    assistantItem.status = "";
    await scrollToBottom();
  }
};

// markdown 解析 + XSS过滤
const parseMarkdown = (text: string) => {
  if (!text) return "";
  const rawHtml = marked.parse(text, {
    gfm: true,
    breaks: true
  }) as string;
  return DOMPurify.sanitize(rawHtml);
};
</script>

<style scoped>
div::-webkit-scrollbar {
  width: 6px;
}
div::-webkit-scrollbar-thumb {
  background: #dcdfe6;
  border-radius: 3px;
}
div::-webkit-scrollbar-track {
  background: transparent;
}
</style>
