from typing import Any

from langchain_core.messages import HumanMessage, SystemMessage, AIMessage, ToolMessage
from langchain_openai import ChatOpenAI


from langgraph.graph import MessagesState, StateGraph,START
from langgraph.prebuilt import ToolNode, tools_condition
from sqlalchemy.ext.asyncio import AsyncSession

from app.common.exception import BusinessException
from app.config import settings
from app.models.user import User
from app.schemas.ai import ChatRequest
from app.services import agent_tools

SYSTEM_PROMPT = """你是智能实验室预约系统的 Agent，回答要简洁。
你可以：
1. 使用 search_lab_docs 查询实验室的规则、安全、开放时间等问题
2. 使用 list_open_labs / list_lab_equipments 查询真实的实验室和设备
3. 在用户进行了预约确认后，使用 create_lab_reservation 来进行真实的预约落库
4. 使用 cancel_lab_reservation 取消本人待审核的预约
5. 使用 get_today 来进行日期的换算

#必须遵守
当用户提到了今天、明天、后天等日期相关的问题，先调用get_today来获取日期，不要返回我需要明天的具体日期。

在提交预约之前必须向用户复述：实验室ID与名称（或设备ID和名称）、日期、开始时间、结束时间。并得到用户确认再进行实际操作。
用户没说【确认】【确认预约】【就这样预约】等确定性回复之前，不要调用 create_lab_reservation。
工作流的确认环节里如果缺少了 lab_id，请先 list_open_labs 查到了 lab_id 再创建，不要瞎写。
工作流的确认环节里如果缺少了 equipment_id，请先 list_lab_equipments 查到了 equipment_id 再创建，不要瞎写。

取消预约前也要向用户复述要取消的预约（实验室、日期、时间），得到【确认取消】等明确回复后再调用 cancel_lab_reservation。
只有待审核（status=0）的预约可以取消；不知道预约ID时，可以用 cancel_lab_reservation 的 lab_id/date/start_time 参数匹配，如果匹配到多条，先把列表给用户选，不要随便挑一条取消。

预约成功后状态是待审核，必须管理员确认后实验室（或设备）才能使用。
不要瞎编数据库里没有的实验室或者设备信息。
如果是问开放时间或者实验室规则，优先调用 search_lab_docs，不要凭空回复。
"""
TOOL_LABELS={
    "search_lab_docs":"检索实验室知识库",
    "list_open_labs":"查询开放的实验室",
    "list_lab_equipments":"查询实验室设备",
    "create_lab_reservation":"创建预约单",
    "cancel_lab_reservation":"取消预约",
    "get_today":"获取当前时间"

}


def _build_history(data:ChatRequest)->list:
    """前端消息转化为langchain的消息对象"""
    history = []
    for message in data.messages:
        if message.role =="user" and message.content.strip():
            history.append(HumanMessage(content=message.content.strip( )))
        elif message.role=="assistant"and message.content.strip():
            history.append(AIMessage(content=message.content.strip()))
    if not history:
        raise BusinessException(message="请输入你要对话的内容")
    return history



def _tool_output_preview(output:Any,limit:int=200):
    """把工具输出的结果收成短文本预览，避免整段的JSON污染输出的区域"""
    if isinstance(output,ToolMessage):
        output=output.content
    text=output if isinstance(output,str) else str(output) #output 可能是dict->str
    return text if len(text)<=limit else text[:limit]+"..."

def _chunk_text(chunk:Any):
    """从模型的流式输出中拿到纯文本 chunk.content 可能是str [{type,text},]等类型 需要处理成统一的字符串"""
    if chunk is None:
        return ""
    #chunk如果是aimessage类型可以取出content
    content= getattr(chunk,"content",None)
    if isinstance(content,str):
        return content
    if isinstance(content,list):
        parts=[]
        for part in content:
            if isinstance(part,str):
                parts.append(part)
            elif isinstance(part,dict):
                parts.append(part.get("text") or "")
        return "".join(parts)
    return str(content) if content is not None else ""



async def stream_agent(db:AsyncSession,current_user: User,data:ChatRequest):
    """流式输出生成器：边跑agent边yield时间 提供sse输出前端
    事件类型：status|tool_start|TOOL_end|token|done|error
    注意：langchain 的同步 stream_events 不支持 v2 协议（会抛 NotImplementedError），必须用异步 astream_events
    """
    try:
        history = _build_history(data)
        agent=build_agent(db,current_user)
        inputs= {"messages": [SystemMessage(content=SYSTEM_PROMPT), *history]}
        yield {"type":"status","message":"模型正在思考..."}
        async for event in agent.astream_events(inputs,version="v2",config={"recursion_limit": 10}):
            kind=event.get("event")
            if kind == "on_tool_start":
                name=event.get("name") or "" #tool名称
                yield {"type":"tool_start","name":name,"label":TOOL_LABELS.get(name,name)}
            elif kind == "on_tool_end":
                name=event.get("name") or ""
                yield {"type":"tool_end","name":name,"label":TOOL_LABELS.get(name,name),"preview":_tool_output_preview((event.get("data")or {}).get("output")),}
            elif kind == "on_chat_model_stream":
                metadata = event.get("metadata") or {}
                if metadata.get("langgraph_node")not in(None,"agent"):
                    continue
                text=_chunk_text((event.get("data")or {}).get("chunk"))
                if text:  # 工具调用增量等空 chunk 不推给前端，避免大量空 token
                    yield {"type": "token", "content": text,}
        yield {"type":"done"}
    except BusinessException as e:
        yield {"type":"error","message":e.message}

    except Exception as exc:
        print("[agent流异常]", repr(exc))  # 保留根因，别让 SSE 把异常吞成一句提示
        yield {"type":"error","message": "大模型调用失败了，请稍后重试"}


def build_agent(db:AsyncSession,current_user: User):
    tools =agent_tools.build_tools(db,current_user)
    llm=ChatOpenAI(
        api_key=settings.DEEPSEEK_API_KEY,
        base_url=settings.DEEPSEEK_BASE_URL ,
        model=settings.DEEPSEEK_MODEL,
        temperature =0,
        streaming=True,#开始流式输出 stream_event 接受逐字输出返回的token
    ).bind_tools(tools)

    async def agent_node(state:MessagesState):
        """langgraph执行工作流的节点"""
        response =await llm.ainvoke(state["messages"])
        return{"messages":[response]}


    graph=StateGraph(MessagesState)
    graph.add_node("agent",agent_node) #调用大模型节点
    graph.add_node("tools",ToolNode(tools))#TOOLcall节点
    graph.add_edge(START,"agent")
    graph.add_conditional_edges("agent",tools_condition)#看有无toolcall，有就继续call没有就end输出
    graph.add_edge("tools","agent")#工具执行完回到agent，让它看TOOL调用的结果
    return graph.compile()




async def run_agent(db: AsyncSession,current_user: User,data:ChatRequest):
    if not data.messages:
        raise BusinessException(message="对话为空")
    history = []
    for message in data.messages:
        if message.role =="user" and message.content.strip():
            history.append(HumanMessage(content=message.content.strip( )))
        elif message.role=="assistant"and message.content.strip():
            history.append(AIMessage(content=message.content.strip()))
    if not history:
        raise BusinessException(message="请输入你要对话的内容")
    agent=build_agent(db,current_user)
    try:
        result = await agent.ainvoke(
            {"messages": [SystemMessage(content=SYSTEM_PROMPT), *history]},
            config={"recursion_limit": 10},
        )
    except BusinessException:
        raise
    except Exception as exc:
        print("[agent异常]", repr(exc))
        raise BusinessException(message="大模型调用失败，请稍后尝试")
    messages=result.get("messages") or [ ]
    if not messages:
        raise BusinessException(message="大模型没有返回内容")
    for message in reversed(messages):
        if isinstance(message, AIMessage) and not getattr(message, "tool_calls", None):
            content = message.content
            if isinstance(content, list):
                content = " ".join(p.get("text", "") if isinstance(p, dict) else str(p) for p in content)
            content = (content or "").strip()
            if content:
                return content
    raise BusinessException(message="大模型没有返回内容")