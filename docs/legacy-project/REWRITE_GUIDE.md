# 智能旅行助手重写指南

这份文档不是项目介绍，而是“你如何自己从零再写一遍当前项目”的施工手册。

目标有两个：

1. 先把当前项目的真实架构讲清楚
2. 再把“应该按什么顺序自己手写”讲清楚

你应该把这份文档当成重写路线图，而不是功能清单。

---

## 1. 先明确：这个项目到底在做什么

这个项目的主链路非常简单：

1. 用户在首页填写旅行条件
2. 前端把条件提交给后端
3. 后端收集景点、天气、酒店信息
4. 后端用 LangChain + LangGraph 组织生成流程
5. LLM 可用时生成结构化行程；不可用时走 fallback
6. 前端展示结果，并允许编辑、地图查看、导出

所以你重写时要抓住一个核心：

这个项目本质上是“结构化旅行计划生成器”，不是“地图项目”。

地图、图片、导出都只是结果页增强功能。

---

## 2. 当前项目真实技术栈

### 2.1 前端

- React 18
- TypeScript
- Vite
- Ant Design
- Axios
- 高德地图 JavaScript API
- html2canvas
- jsPDF

### 2.2 后端

- FastAPI
- Pydantic v2
- LangChain
- LangGraph
- MCPTool
- 高德 MCP 服务：`amap-mcp-server`
- 图片服务：Unsplash

### 2.3 当前 Agent 形态

后端不是“多 Agent 协同系统”，而是：

- 一个 LangGraph 工作流
- 若干节点串联：
  - 搜景点
  - 查天气
  - 搜酒店
  - 生成计划
  - 解析计划
  - fallback

所以如果你要重写，脑子里不要想成“复杂智能体框架”。

更准确的理解是：

这是一个“有状态的业务编排器”。

---

## 3. 当前项目目录和职责

---

## 3.1 前端目录

当前前端最关键的文件只有这些：

- `frontend/src/App.tsx`
- `frontend/src/pages/HomePage.tsx`
- `frontend/src/pages/ResultPage.tsx`
- `frontend/src/services/api.ts`
- `frontend/src/types/index.ts`

你可以把当前前端理解成两页应用：

### 首页 `HomePage`

职责：

- 采集旅行条件
- 做日期联动
- 调用 `POST /api/trip/plan`
- 把结果写入 `sessionStorage`
- 跳转到结果页

### 结果页 `ResultPage`

职责：

- 从 `sessionStorage` 读取 `TripPlan`
- 展示概览、预算、每日行程、天气
- 展示地图、景点、酒店、路线
- 请求图片和 POI 详情
- 编辑结果
- 导出图片和 PDF

---

## 3.2 后端目录

当前后端关键文件：

- `backend/app/config.py`
- `backend/app/api/main.py`
- `backend/app/api/routes/trip.py`
- `backend/app/api/routes/map.py`
- `backend/app/api/routes/poi.py`
- `backend/app/models/schemas.py`
- `backend/app/services/llm_service.py`
- `backend/app/services/amap_service.py`
- `backend/app/services/unsplash_service.py`
- `backend/app/agents/trip_planner_agent.py`

你可以按 4 层理解当前后端：

### 1. 配置层

文件：

- `config.py`

职责：

- 读取 `.env`
- 暴露 `Settings`
- 校验必需配置
- 输出当前运行配置

### 2. API 层

文件：

- `api/main.py`
- `api/routes/*.py`

职责：

- 提供 HTTP 入口
- 注册 CORS
- 接收请求
- 调用业务层
- 返回统一结构

### 3. 服务层

文件：

- `amap_service.py`
- `llm_service.py`
- `unsplash_service.py`

职责：

- 封装第三方服务
- 统一输入输出
- 不直接承担业务编排

### 4. 编排层

文件：

- `trip_planner_agent.py`

职责：

- 组织 LangGraph 节点
- 收集外部数据
- 调用 LLM
- 解析结果
- fallback

---

## 4. 当前项目的真实调用链

这是你重写时最该背下来的部分。

### 4.1 首页到结果页

1. 用户在 `HomePage` 填写表单
2. 形成 `TripFormData`
3. `services/api.ts` 的 `generateTripPlan(formData)` 调用后端
4. 返回 `TripPlanResponse`
5. 成功后把 `response.data` 写进 `sessionStorage`
6. 跳转 `/result`
7. `ResultPage` 从 `sessionStorage` 读取 `tripPlan`
8. 页面按 `TripPlan` 渲染

### 4.2 后端主接口

1. `POST /api/trip/plan`
2. 路由收到 `TripRequest`
3. 调用 `get_trip_planner_agent().plan_trip(request)`
4. `LangGraph` 依次执行：
   - 搜景点
   - 查天气
   - 搜酒店
   - 生成计划
   - 解析计划
   - fallback
5. 返回 `TripPlan`

### 4.3 结果页附属接口

结果页还会额外调这些接口：

- `GET /api/poi/photo`
- `GET /api/poi/detail/{poi_id}`
- `POST /api/map/route`
- `GET /api/map/weather`

这些都不是主链路核心。

主链路始终只有：

- `POST /api/trip/plan`

---

## 5. 先抽象领域模型，再写代码

如果你真要自己重写，第一步不是写页面，不是写 Agent，而是把领域模型定死。

当前项目最核心的数据契约如下。

---

## 5.1 输入模型：TripRequest

用户输入包括：

- `city`
- `start_date`
- `end_date`
- `travel_days`
- `transportation`
- `accommodation`
- `preferences`
- `free_text_input`

---

## 5.2 输出模型：TripPlan

系统输出包括：

- `city`
- `start_date`
- `end_date`
- `days`
- `weather_info`
- `overall_suggestions`
- `budget`

---

## 5.3 子模型

### DayPlan

- `date`
- `day_index`
- `description`
- `transportation`
- `accommodation`
- `hotel`
- `attractions`
- `meals`

### Attraction

- `name`
- `address`
- `location`
- `visit_duration`
- `description`
- `category`
- `rating`
- `photos`
- `poi_id`
- `image_url`
- `ticket_price`

### Hotel

- `name`
- `address`
- `location`
- `price_range`
- `rating`
- `distance`
- `type`
- `estimated_cost`

### Meal

- `type`
- `name`
- `address`
- `location`
- `description`
- `estimated_cost`

### WeatherInfo

- `date`
- `day_weather`
- `night_weather`
- `day_temp`
- `night_temp`
- `wind_direction`
- `wind_power`

### Budget

- `total_attractions`
- `total_hotels`
- `total_meals`
- `total_transportation`
- `total`

---

## 5.4 重写时必须坚持的规则

前后端必须共享同一份领域理解：

- 后端 Pydantic schema
- 前端 TypeScript 类型
- LLM 输出 JSON 结构

这三者必须同构。

否则你会在联调阶段来回改字段。

---

## 6. 当前后端架构，应该如何理解

你可以把当前后端拆成下面这些模块。

---

## 6.1 `config.py`

职责：

- 读取环境变量
- 提供 `Settings`
- 输出配置状态
- 检查高德 key、LLM key、CORS 等配置

你重写时，这个文件应该最先写。

原因：

配置层如果不稳定，后面每一层都会乱。

---

## 6.2 `schemas.py`

职责：

- 定义所有请求和响应模型
- 作为后端接口契约
- 同时也约束 LLM 输出结构

你重写时，这一层要尽早定稿。

因为：

前端页面能不能稳定渲染，取决于这里。

---

## 6.3 `llm_service.py`

职责：

- 创建 LLM 客户端
- 管理模型、Base URL、Key
- 提供“是否已正确配置”的判断

注意：

当前项目已经做了可降级逻辑：

- LLM key 不可用时，不阻塞主流程
- 直接走 fallback

这点你重写时必须保留。

---

## 6.4 `amap_service.py`

职责：

- 封装 MCP 高德能力
- 对外提供：
  - POI 搜索
  - 天气查询
  - 路线规划
  - 地理编码
  - POI 详情

这层不应该管“旅行计划怎么生成”。

它只负责：

1. 调高德
2. 解析高德
3. 转成内部统一结构

---

## 6.5 `unsplash_service.py`

职责：

- 按景点名称查图
- 返回 URL
- 失败时不影响主流程

这是附属能力，不应该让主规划接口依赖它。

---

## 6.6 `trip_planner_agent.py`

这是当前项目后端最核心的“业务大脑”。

它实际上做了这几件事：

1. 定义 LangGraph 状态
2. 定义每个节点
3. 调 MCP 搜景点、天气、酒店
4. 组织 prompt
5. 让 LLM 返回结构化 JSON
6. 解析 JSON
7. 校验失败时 fallback

你重写时，要学的是这里的“职责划分”，不是一定要照抄文件名。

如果你自己新建项目，我更建议命名成：

- `planner_service.py`
- 或 `trip_planner.py`

因为这个文件本质是“业务编排服务”，不必强制叫 agent。

---

## 7. 当前前端架构，应该如何理解

---

## 7.1 `types/index.ts`

这是前端的数据地基。

职责：

- 定义 `TripPlan`
- 定义 `TripFormData`
- 定义 `Attraction`、`Hotel`、`Meal`、`WeatherInfo`
- 定义接口响应结构

你重写前端时，第一步应该先写这里。

不是先写 JSX。

---

## 7.2 `services/api.ts`

职责：

- 封装 HTTP 调用
- 暴露：
  - `generateTripPlan`
  - `planRoute`
  - `healthCheck`

这一层的作用是：

让页面只关心“我要什么数据”，而不是“怎么发请求”。

你重写时应继续保留这一层。

---

## 7.3 `HomePage.tsx`

职责：

- 管理首页表单状态
- 自动计算旅行天数
- 展示生成进度
- 调主接口
- 存储结果
- 跳转页面

当前首页真正重要的不是样式，而是这套数据流：

1. 表单状态
2. 日期联动
3. 提交
4. 成功后保存结果

---

## 7.4 `ResultPage.tsx`

这是当前前端最复杂的文件。

它承担了很多职责：

- 行程渲染
- 编辑模式
- 预算重算
- 侧边导航
- 地图初始化
- marker 与 polyline
- 图片异步加载
- POI 详情请求
- 导出图片/PDF

所以如果你要自己重写，不应该一开始就把所有逻辑重新堆进一个文件。

建议你尽早拆。

---

## 8. 重写时应该遵守的总体原则

这部分最重要。

### 原则 1

先实现“静态正确”，再实现“动态正确”。

意思是：

先让页面能吃 mock 数据渲染完整，再去接真实接口。

### 原则 2

先打通主链路，再补增强能力。

主链路只有：

- 首页提交
- 后端生成
- 结果页显示

### 原则 3

先定数据结构，再写组件。

### 原则 4

所有第三方能力都要放在单独边界后面。

比如：

- LLM
- 高德
- 图片服务
- 地图 JS SDK

### 原则 5

每一阶段都应该有“可运行产物”。

不要写到一半才第一次启动。

---

## 9. 后端应该怎么一步步重写

这里给你一条低风险路线。

---

## 9.1 第一阶段：搭后端骨架

目标：

- FastAPI 能启动
- `/health` 可访问
- `/docs` 可访问

你先写：

- `config.py`
- `api/main.py`

验收标准：

- `GET /health` 返回 200

---

## 9.2 第二阶段：写全 schema

目标：

- 先把接口契约定死

你要写：

- `TripRequest`
- `TripPlan`
- `DayPlan`
- `Attraction`
- `Meal`
- `Hotel`
- `WeatherInfo`
- `Budget`
- `TripPlanResponse`
- `RouteRequest/RouteResponse`
- `POI*` 响应模型

验收标准：

- 所有模型能正确序列化
- mock 数据能成功过 Pydantic 校验

---

## 9.3 第三阶段：先做 mock 版主接口

目标：

- 完全不依赖 LLM、地图、图片
- 也能返回一个合法 `TripPlan`

你现在不要急着接 LangGraph。

先写：

- `build_mock_trip_plan(request) -> TripPlan`

再让路由：

- `POST /api/trip/plan`

直接返回 mock 结果。

验收标准：

- 前端结果页能完整渲染

---

## 9.4 第四阶段：把主业务编排抽出来

目标：

- 路由层彻底变薄

建议你定义：

```python
class PlannerService:
    def plan_trip(self, request: TripRequest) -> TripPlan:
        ...
```

这个 service 内部再拆成：

- `collect_attractions`
- `collect_weather`
- `collect_hotels`
- `build_prompt`
- `generate_plan`
- `parse_plan`
- `fallback_plan`

这样以后你要换实现也不会乱。

---

## 9.5 第五阶段：接 LangChain + LangGraph

目标：

- 让生成流程变成可组织、可降级、可扩展的工作流

你要做的不是追求“炫技 Agent”，而是明确：

- 哪些节点前置取数
- 哪些节点负责生成
- 哪些节点负责解析
- 哪些节点负责 fallback

建议你的状态图先保持简单：

1. `fetch_attractions`
2. `fetch_weather`
3. `fetch_hotels`
4. `generate_plan`
5. `parse_plan`
6. `fallback_plan`

验收标准：

- LLM 可用时走生成链路
- LLM 不可用时能稳定 fallback

---

## 9.6 第六阶段：接高德能力

你有两种重写方案：

### 方案 A：保留 MCP

优点：

- 与当前项目一致
- 能直接沿用现有能力边界

缺点：

- 第三方返回结构不完全受控
- 你需要做更多归一化和兜底

### 方案 B：直接调高德开放 API

优点：

- 逻辑更透明
- 更容易调试和排错

缺点：

- 你要自己处理更多 API 细节

如果你这次重写的目标是“完全理解项目”，我建议：

- 先用方案 B 理解
- 再决定要不要回到 MCP

如果你这次重写的目标是“复刻当前项目”，那就保留 MCP。

---

## 9.7 第七阶段：补图片服务

目标：

- 景点卡片有图

这层要后置。

原因：

- 图片不属于主业务
- 图片失败不能影响主流程

你要坚持：

- 图片查询失败 -> 返回 `None`
- 不要抛异常导致整条主链路失败

---

## 9.8 第八阶段：补辅助接口

等主接口稳定后再补：

- `/api/poi/photo`
- `/api/poi/detail/{poi_id}`
- `/api/map/weather`
- `/api/map/route`
- `/api/map/poi`

这些接口属于增强能力，不要抢在主接口前面写。

---

## 10. 后端重写时最容易踩的坑

### 1. 路由里直接写业务逻辑

不要把这些写进路由：

- prompt 拼装
- MCP 调用
- JSON 解析
- fallback 逻辑

### 2. 把阻塞 I/O 写进 `async def`

当前项目已经踩过这个坑。

例如：

- MCP 调用
- requests 请求
- 同步第三方 SDK

如果你放在 `async def` 里直接跑，会把事件循环卡死。

重写时你要么：

- 用同步 `def` 路由，让 FastAPI 放进线程池

要么：

- 全面改异步客户端

不要混着写。

### 3. 第三方返回结构不稳定

高德返回里某些字段可能是：

- `str`
- `[]`
- `{}`
- `None`

你必须做归一化。

比如：

- 地址字段先转字符串
- rating 先转字符串或数字
- location 缺失就 fallback

### 4. LLM 输出一定会脏

你必须预期这些问题：

- JSON 不完整
- 少字段
- 温度是字符串
- meals 不足
- 某天 attractions 为空

所以必须有：

- Pydantic 校验
- fallback plan

---

## 11. 前端应该怎么一步步重写

---

## 11.1 先定义类型，不要先写页面

你应该先写：

- `Location`
- `Attraction`
- `Meal`
- `Hotel`
- `Budget`
- `DayPlan`
- `WeatherInfo`
- `TripPlan`
- `TripFormData`
- `TripPlanResponse`
- `RouteInfo/RouteRequest/RouteResponse`

只有类型先稳定，组件拆分才有意义。

---

## 11.2 首页的正确重写顺序

### 第一步：先写静态表单

先只把这些字段画出来：

- 城市
- 开始日期
- 结束日期
- 旅行天数
- 交通方式
- 住宿偏好
- 偏好标签
- 额外要求

### 第二步：把表单变成受控状态

建议一个 `formData` 统一管理。

### 第三步：做日期联动

规则：

- `travel_days = end_date - start_date + 1`
- 超过 30 天提示
- 结束日期早于开始日期提示

### 第四步：接主接口

调用：

- `generateTripPlan(formData)`

### 第五步：加加载反馈

建议保留这几个状态：

- `loading`
- `loadingProgress`
- `loadingStatus`

### 第六步：成功后保存并跳转

逻辑：

- `sessionStorage.setItem('tripPlan', JSON.stringify(response.data))`
- `navigate('/result')`

---

## 11.3 结果页的正确重写顺序

不要一上来就写地图。

正确顺序应该是：

### 第一步：先做静态结果渲染

只假设你已经拿到了一个 `TripPlan`，先把这些区块渲染出来：

- 概览
- 预算
- 每日行程
- 天气

### 第二步：接 `sessionStorage`

结果页加载时：

- 读 `tripPlan`
- 为空就显示空状态

### 第三步：补编辑模式

编辑模式的核心状态：

- `tripPlan`
- `originalPlan`
- `editMode`

你要先实现：

- 进入编辑
- 保存
- 取消

### 第四步：补景点编辑

最先做这些：

- 改地址
- 改时长
- 改描述
- 改门票
- 上移
- 下移
- 删除

### 第五步：补每日信息编辑

包括：

- day description
- transportation
- accommodation
- hotel
- meals
- weather
- overall_suggestions

### 第六步：补预算重算

当前项目已经做了这一层：

- 门票
- 酒店
- 餐饮
- 交通

保存后重新计算预算。

这层你重写时建议单独抽成函数。

### 第七步：补地图

地图要按这个顺序上：

1. 先渲染地图容器
2. 再渲染景点 marker
3. 再渲染酒店 marker
4. 再渲染每日路线
5. 再做点击联动详情

### 第八步：补图片和 POI 详情

这一步再接：

- `/api/poi/photo`
- `/api/poi/detail/{poi_id}`

### 第九步：补导出

最后再接：

- 导出图片
- 导出 PDF

这类库要动态 import，不要拖慢主渲染。

---

## 11.4 前端推荐的拆分方式

你如果要重写得更干净，建议目标结构是：

```text
frontend/src/
  app/
    router.tsx
  pages/
    HomePage.tsx
    ResultPage.tsx
  components/
    home/
      TripForm.tsx
      PreferenceSelector.tsx
      SubmitProgress.tsx
    result/
      ResultHeaderActions.tsx
      OverviewCard.tsx
      BudgetCard.tsx
      SideNav.tsx
      MapPanel.tsx
      DayPlanList.tsx
      DayPlanPanel.tsx
      AttractionCard.tsx
      HotelCard.tsx
      MealList.tsx
      WeatherPanel.tsx
      ExportActions.tsx
  hooks/
    useTripForm.ts
    useTripResult.ts
    useAmap.ts
  services/
    api.ts
  types/
    index.ts
  utils/
    storage.ts
    tripPlan.ts
    format.ts
```

不要求你一步拆到位。

但你应该把它当成目标结构。

---

## 11.5 前端最容易写乱的地方

### 1. 把所有逻辑堆在 `ResultPage`

当前项目就是“功能都在一个大文件里”，虽然能跑，但重写时不建议照搬。

### 2. 直接修改嵌套对象

不要这样写：

```ts
tripPlan.days[0].attractions[0].name = 'xxx'
```

要复制后更新。

### 3. 地图实例重复销毁重建

当前项目已经做过优化。

经验结论是：

- 地图实例尽量初始化一次
- 后续只清覆盖物重绘

否则会放大第三方 SDK 的性能警告。

### 4. 页面直接乱发请求

图片、路线、POI 详情都应该收口到 service 层或 hook 层。

---

## 12. 当前项目里哪些能力必须保留

如果你的目标是“重写但功能不缩水”，这些能力要保留：

- 首页表单生成行程
- 结果页 sessionStorage 恢复
- 概览、预算、每日行程、天气展示
- 地图景点 marker
- 酒店 marker
- 每日路线展示
- POI 详情查看
- 景点图片加载
- 编辑模式
- 保存/取消
- 景点移动/删除
- 酒店、餐饮、天气、总体建议编辑
- 预算自动重算
- 导出图片
- 导出 PDF

---

## 13. 当前项目里哪些地方不要硬照抄

这部分也很重要。

### 1. 不要照抄“大文件式结果页”

因为随着功能增长会越来越难维护。

### 2. 不要把第三方返回直接塞进 schema

当前项目已经踩过：

- 高德返回列表地址导致 schema 校验失败

所以你重写时要先 normalize。

### 3. 不要把阻塞调用直接写进 `async def`

当前项目已经修过这个问题。

### 4. 不要把图片和地图当主流程依赖

它们都应该是增强能力，而不是核心链路。

---

## 14. 你真正应该怎么开工

如果你明天就开始自己重写，我建议按下面顺序动手。

### 第 1 步：新建前后端骨架

产物：

- 可启动前端
- 可启动后端
- `/health`

### 第 2 步：先写领域模型

产物：

- 前端 TS 类型
- 后端 Pydantic schema

### 第 3 步：写 mock 主接口

产物：

- `POST /api/trip/plan`
- 能返回一个合法 `TripPlan`

### 第 4 步：写首页

产物：

- 可填写
- 可提交
- 可跳转

### 第 5 步：写结果页静态版

产物：

- 可展示 mock 行程

### 第 6 步：打通主流程

产物：

- 首页 -> 后端 -> 结果页完整跑通

### 第 7 步：补编辑

产物：

- 保存/取消
- 景点编辑
- 预算联动

### 第 8 步：接 LangChain + LangGraph

产物：

- 真实生成链路
- fallback

### 第 9 步：接地图与图片

产物：

- marker
- 路线
- POI 详情
- 图片加载

### 第 10 步：补导出和异常

产物：

- 图片/PDF 导出
- 空状态
- 错误兜底

---

## 15. 每个阶段的最小验收标准

### 后端验收

- 服务能启动
- `/health` 正常
- `/api/trip/plan` 返回合法结构
- LLM 不可用时 fallback 正常
- 高德失败时仍能兜底
- 图片失败不影响主流程

### 前端验收

- 首页能提交
- 日期能自动计算天数
- 结果页能完整显示
- 结果页能编辑和保存
- 刷新后能恢复数据
- 地图能看 marker
- 能导出图片/PDF

### 联调验收

- 首页提交后进入结果页
- 结果页刷新不丢数据
- 编辑后保存，再刷新仍保留
- 后端不再出现事件循环卡死

---

## 16. 重写时的现实建议

如果你是为了真正掌握这个项目，不建议你上来就追求“和当前代码结构一模一样”。

你真正要吸收的是：

- 领域模型设计
- 接口契约设计
- 主流程拆分方式
- fallback 思路
- 结果页信息组织方式

而不是照抄：

- 大文件堆逻辑
- 第三方返回直接透传
- 地图和页面强耦合

---

## 17. 这份文档怎么配合我继续使用

你接下来可以直接按这份文档的顺序，让我带你继续施工。

推荐的继续方式有两种：

### 方式 A：按后端顺序重写

我下一步直接带你写：

1. `config.py`
2. `schemas.py`
3. mock `trip.py`
4. `PlannerService`

### 方式 B：按前端顺序重写

我下一步直接带你写：

1. `types/index.ts`
2. `HomePage`
3. mock `ResultPage`
4. `services/api.ts`

如果你想效率最高，我建议：

- 先后端 schema + mock 接口
- 再前端首页 + 结果页

这条路线返工最少。
