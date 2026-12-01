import json
import keyword
from email import message

from openai import AsyncOpenAI
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exception import BusinessException
from app.config import settings
from app.schemas.ai import ChatRequest, ChatMessage
from app.services import kb_service, lab_service, equipment_service

SYSTEM_PROMPT = """你是智能实验室预约系统的助手，回答要简洁。
如果下面提供了实验室资料，请依据资料回答，不要编造资料里没有的时间、规则、设备。
你目前查不到真实的实验室空闲、设备库存、预约记录。
如果用户问现在哪些实验室能约、某台设备此刻有没有空，请说明去「实验室列表」查看。
除了实验室相关的问题之外，不要回答无关的问题
仅对当前问题回答
"""
TOOLS = [{"type": "function",
          "function": {
              "name": "list_open_labs",
              "description": "查询当前开放中的实验室列表，可以按名称关键字来查询",
              "parameters": {"type": "object",
                             "properties": {
                                 "keywords": {
                                     "type": "string",
                                     "description": "实验室名字关键字，可以为空"
                                 },
                             },
                             },
          },
          },
         {"type": "function",
          "function": {
              "name": "list_lab_equipments",
              "description": "查询某个实验室下的实验室列表",
              "parameters": {"type": "object",
                             "properties": {
                                 "lab_id": {
                                     "type": "integer",
                                     "description": "实验室id"
                                 },
                                 "keywords": {
                                     "type": "string",
                                     "description": "实验室设备名字关键字，可以为空"
                                 },
                             },
                             },
          },
          },
         ]


async def run_tool(db: AsyncSession, name: str, arguments: str) -> str:
    try:
        args = json.loads(arguments or "{}")
    except json.JSONDecodeError:
        return json.dumps({"error": "参数不是合法json"}, ensure_ascii=False)
    try:
        if name == "list_open_labs":
            keywords = (args.get("keywords") or "").strip() or None
            page = await lab_service.get_lab_page_list(db, page=1, page_size=10, keywords=keywords, status=1)
            row = [{"id": item.id,
                    "name": item.name,
                    "location": item.location,
                    "capacity": item.capacity,
                    "open_time": item.open_time,
                    "close_time": item.close_time, }
                   for item in page.list]
            return json.dumps({"total": page.total, "labs": row}, ensure_ascii=False)
        if name == "list_lab_equipments":
            lab_id = (args.get("lab_id") or "")
            if not lab_id:
                return json.dumps({"error": "参数缺少实验室 lab_id"}, ensure_ascii=False)
            keywords = (args.get("keywords") or "").strip() or None
            page = await equipment_service.get_equipment_page_list(db, page=1, page_size=10, lab_id=int(lab_id),
                                                                   keywords=keywords)
            row = [{"id": item.id,
                    "name": item.name,
                    "lab_id": item.lab_id,
                    "lab_name": item.lab_name ,
                    "spec": item.spec,
                    "quantity": item.quantity,
                    "status": item.status,
                    }
                   for item in page.list]
            return json.dumps({"total": page.total, "labs": row}, ensure_ascii=False)

        return json.dumps({"error": f"未找到工具{name}"}, ensure_ascii=False)
    except Exception as exc:
        # 修复点：去掉 exc.message，改用 str(exc)，同时增加日志
        print(f"[run_tool异常] name={name}, err={repr(exc)}")
        return json.dumps({"error": str(exc)}, ensure_ascii=False)

def get_client() -> AsyncOpenAI:
    if not settings.DEEPSEEK_API_KEY:
        raise BusinessException(message="没有模型api")
    return AsyncOpenAI(
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=settings.DEEPSEEK_BASE_URL
    )


async def chat(data: ChatRequest,db:AsyncSession):
    if not data.messages:
        raise BusinessException(message="对话为空")
    history = []
    for message in data.messages:
        if message.role in ("user", "assistant") and message.content.strip():
            history.append(message.model_dump())
    if not history:
        raise BusinessException(message="请输入你要对话的内容")

    question = next((item["content"] for item in reversed(history) if item["role"] == "user"), "")

    knowledge = kb_service.search(query=question)
    system_prompt = SYSTEM_PROMPT
    if knowledge:
        system_prompt += "\n\n以下是检索到实验室的资料：\n" + knowledge
    client = get_client()
    messages = [
        ChatMessage(role="system", content=system_prompt),
        *history,
    ]
    try:
        for _ in range(3):
            res = await client.chat.completions.create(
                model=settings.DEEPSEEK_MODEL,
                messages=messages,
                tools=TOOLS,
                tool_choice="auto",
                timeout=30,
            )
            msg = res.choices[0].message
            tool_calls = msg.tool_calls
            if not tool_calls:  # 没有工具调用，直接返回大模型输出结果
                content = msg.content
                if not content or not content.strip():
                    raise BusinessException(message="大模型没有返回内容")
                return content
            messages.append({"role": "assistant", "content": msg.content, "tool_calls": [{"id": call.id, "type": "function",
                                                                                          "function": {
                                                                                              "name": call.function.name,
                                                                                              "arguments": call.function.arguments}}
                                                                                         for call in tool_calls]})
            for call in tool_calls:
                result=await run_tool(db, call.function.name, call.function.arguments)
                messages.append({"role":"tool","content":result,"tool_call_id":call.id})
    except Exception as e:
        print("LLM原始报错：", repr(e))
        raise BusinessException(message=f"大模型调用失败：{str(e)}")
