# 前端所需数据获取步骤说明

这份文档只回答一件事：

如何在 `backend_ts` 里，按步骤拿到前端结果页真正需要的数据。

不展开整个后端架构，不讨论登录、部署、数据库，只聚焦：

1. 前端到底要什么数据
2. 这些数据分别从哪里来
3. 如果用 `LangGraph`，每一步节点该产出什么
4. 你该按什么顺序一步步写出来

---

## 1. 先明确前端最终要的不是“用户输入”，而是“展示数据”

前端表单当前提交的是这类数据：

```ts
{
  destination: string
  startDate: string
  endDate: string
  tripDays: number
  transportation: string
  accommodation: string
  preferences: string[]
  extraInfo?: string
}
```

这只是“输入”。

但前端结果页真正需要的是另一套“输出”结构，核心字段应该是：

```ts
{
  city: string
  start_date: string
  end_date: string
  days: DayPlan[]
  weather_info: WeatherInfo[]
  overall_suggestions: string
  budget?: Budget
}
```

其中最关键的是：

- `days`
- `weather_info`
- `overall_suggestions`
- `budget`

也就是说，你下一步不是继续处理表单字段，而是要把输入一步步“变成”前端结果页能直接渲染的结构。

---

## 2. 前端真正需要的数据拆分

你可以把结果页数据拆成 4 组。

### 2.1 顶部概览数据

前端顶部卡片需要：

- `city`
- `start_date`
- `end_date`
- `overall_suggestions`

来源：

- `city`、`start_date`、`end_date`：来自用户输入
- `overall_suggestions`：来自大模型总结

### 2.2 每日行程数据

每一天至少要有：

- `date`
- `day_index`
- `description`
- `transportation`
- `accommodation`
- `hotel`
- `attractions`
- `meals`

来源：

- `date`：根据开始日期和旅行天数推导
- `transportation` / `accommodation`：来自用户输入
- `hotel`：酒店搜索结果 + 模型选择
- `attractions`：景点搜索结果 + 模型安排
- `meals`：模型补全或默认模板
- `description`：模型生成

### 2.3 天气数据

前端天气卡片需要：

- `date`
- `day_weather`
- `night_weather`
- `day_temp`
- `night_temp`
- `wind_direction`
- `wind_power`

来源：

- 地图 / 天气工具查询结果
- 不是大模型“编”出来的

### 2.4 预算数据

前端预算卡片需要：

- `total_attractions`
- `total_hotels`
- `total_meals`
- `total_transportation`
- `total`

来源：

- 票价、酒店、餐饮、交通的估算累加
- 预算最好由代码计算，不要完全交给模型自由发挥

---

## 3. 如果用 LangGraph，状态里应该先放什么

你现在最先要做的是定义“图里的状态”。

先不要想着 prompt，先想状态。

第一版建议你只保留这些字段：

```python
class PlannerState(TypedDict, total=False):
    request: TripPlan
    weather_raw: dict
    attractions_raw: list
    hotels_raw: list
    itinerary_draft: str
    parsed_plan: dict
    final_plan: TripPlanRes
    errors: list[str]
```

这些字段的意义：

- `request`
  前端传来的原始输入

- `weather_raw`
  天气工具查回来的原始数据

- `attractions_raw`
  景点工具查回来的原始数据

- `hotels_raw`
  酒店工具查回来的原始数据

- `itinerary_draft`
  大模型生成的原始文本 / JSON 字符串

- `parsed_plan`
  从模型文本中解析出的结构化数据

- `final_plan`
  最终返回前端的标准结果

- `errors`
  每一步收集到的错误

---

## 4. 你应该按什么顺序拿数据

不要一上来就让大模型直接“凭空生成完整结果”。

正确顺序是：

1. 先收用户输入
2. 再查外部数据
3. 再让模型综合这些外部数据生成行程
4. 再由代码做最后整理
5. 最后返回前端

这个顺序很重要。

因为：

- 天气、景点、酒店属于“客观数据”
- 行程描述、排序、建议属于“模型生成”
- 预算、默认值、纠错属于“后处理”

---

## 5. LangGraph 节点应该怎么一步步写

下面只讲“为了拿到前端需要的数据”，每个节点应该负责什么。

### 节点 1：`validate_input`

目标：

- 检查用户输入是否合法
- 确保开始日期、结束日期、旅行天数没问题

输入：

- `request`

输出：

- 原样保留 `request`
- 如果不合法，把错误塞进 `errors`

这一层只做：

- 开始日期不能晚于结束日期
- `tripDays >= 1`
- `destination` 不能为空

这一步的价值是：

避免后面工具查询和模型生成全都建立在坏数据上。

---

### 节点 2：`fetch_weather`

目标：

- 拿到前端天气卡片要用的基础原始数据

输入：

- `request.destination`
- 日期范围

输出：

- `weather_raw`

你现在可以先不追求完美结构，只要原始结果里包含：

- 日期
- 白天天气
- 夜间天气
- 温度
- 风向风力

就够。

这一步不要生成前端最终结构，先存原始结果。

---

### 节点 3：`fetch_attractions`

目标：

- 拿到景点候选列表，供模型安排每天行程

输入：

- `destination`
- `preferences`

输出：

- `attractions_raw`

这里不要急着安排 Day 1 / Day 2，只做：

- 查景点
- 保留名称、地址、经纬度、类别、图片、门票等候选信息

至少建议每个景点原始数据里保留：

- `name`
- `address`
- `location`
- `description` 或 `type`
- `ticket_price`
- `poi_id`
- `image_url` / `photos`

---

### 节点 4：`fetch_hotels`

目标：

- 拿到酒店候选列表

输入：

- `destination`
- `accommodation`

输出：

- `hotels_raw`

至少建议保留：

- `name`
- `address`
- `location`
- `price_range`
- `rating`
- `type`
- `estimated_cost`

这一步还是“候选数据”，不是最终酒店。

---

### 节点 5：`generate_itinerary`

目标：

- 让大模型把用户输入 + 景点候选 + 酒店候选 + 天气数据，组合成前端能展示的完整行程草稿

输入：

- `request`
- `weather_raw`
- `attractions_raw`
- `hotels_raw`

输出：

- `itinerary_draft`

这一层建议你让模型输出“结构化 JSON”，不要只输出普通文本。

因为你的目标不是聊天，而是生成结果页数据。

这一层模型至少要产出：

- `city`
- `start_date`
- `end_date`
- `days`
- `weather_info`
- `overall_suggestions`
- `budget`

也就是说，模型输出要尽量贴近 `TripPlanRes`。

---

### 节点 6：`parse_itinerary`

目标：

- 把模型输出解析成结构化 Python 数据

输入：

- `itinerary_draft`

输出：

- `parsed_plan`

这一层负责：

- 从代码块里提取 JSON
- 去掉多余解释文字
- `json.loads(...)`

这一步经常会失败，所以一定要把异常塞进 `errors`。

---

### 节点 7：`normalize_plan`

目标：

- 把 `parsed_plan` 整理成前端真正稳定可用的结构

输入：

- `parsed_plan`

输出：

- `final_plan`

这里是“后处理”核心层。

这一层建议做这些事：

1. 补齐缺字段
2. 温度转成数字
3. 如果模型漏掉 `budget.total`，就重新计算
4. 如果某天没写 `hotel`，给默认值
5. 如果 `meals` 少于 3 个，补默认模板
6. 如果 `days` 数量和 `tripDays` 不一致，做修正

也就是说：

模型负责“生成草稿”
代码负责“变成稳定结果”

---

### 节点 8：`fallback_plan`

目标：

- 万一模型输出解析失败，仍然返回一份前端能展示的最小计划

输入：

- `request`
- `weather_raw`
- `attractions_raw`
- `hotels_raw`

输出：

- `final_plan`

这一步非常重要。

因为前端结果页要的是“结构化结果”，不是“模型报错”。

所以就算模型失败，也最好能返回：

- 基本日期
- 每天默认两个景点
- 一个默认酒店
- 三餐模板
- 一条总体建议
- 一个估算预算

这样前端至少能展示，不会彻底空掉。

---

## 6. 你写代码的顺序，不要反

你下一步最推荐的写法顺序是：

### 第一步：先把最终返回结构定死

先把你自己的 `TripPlanRes`、`DayPlan`、`WeatherInfo`、`Budget` 这些模型整理好。

因为：

没有目标结构，后面所有节点都不知道自己最终要产出什么。

### 第二步：先写 `fallback_plan`

先手写一份不用大模型也能返回前端的数据。

这样可以保证：

- 结构一定正确
- 前端可以先联调
- 你后面只是在“替换数据来源”，不是在“重新设计结果”

### 第三步：再写天气 / 景点 / 酒店节点

先让图能逐步拿到客观数据。

### 第四步：最后再写模型节点

因为模型节点最不稳定，应该最后接。

---

## 7. 你现在的最小实现目标

你不要一下追求完整原版。

先把第一版目标定成：

1. 前端提交表单
2. LangGraph 收到 `request`
3. `fetch_weather`
4. `fetch_attractions`
5. `fetch_hotels`
6. `generate_itinerary`
7. `parse_itinerary`
8. `normalize_plan`
9. 返回前端结果页需要的 `TripPlanRes`

只要这 9 步通了，你的数据链路就建立起来了。

---

## 8. 你现在每一步产出的数据应该长什么样

为了避免你写着写着混掉，下面给你一个最简表。

### 输入阶段

```python
request = {
    "destination": "北京",
    "startDate": "2026-04-20",
    "endDate": "2026-04-22",
    "tripDays": 3,
    "transportation": "public",
    "accommodation": "budget",
    "preferences": ["历史文化", "美食"],
    "extraInfo": "希望行程轻松一点"
}
```

### 查询后

```python
weather_raw = {...}
attractions_raw = [{...}, {...}, {...}]
hotels_raw = [{...}, {...}]
```

### 模型输出后

```python
itinerary_draft = "{ ...json string... }"
```

### 解析后

```python
parsed_plan = {
    "city": "北京",
    "start_date": "2026-04-20",
    "end_date": "2026-04-22",
    "days": [...],
    "weather_info": [...],
    "overall_suggestions": "...",
    "budget": {...}
}
```

### 返回前端前

```python
final_plan = TripPlanRes(...)
```

---

## 9. 你现在最应该先写什么

如果你现在马上开写，我建议你严格按这个顺序：

1. 整理 `datatype.py`
   先把前端最终需要的返回模型定好

2. 手写一个 `fallback_plan`
   不用 LangGraph，不用大模型，先能返回结构化假数据

3. 定义 `PlannerState`
   只放 `request / weather_raw / attractions_raw / hotels_raw / itinerary_draft / parsed_plan / final_plan / errors`

4. 写 `fetch_weather`

5. 写 `fetch_attractions`

6. 写 `fetch_hotels`

7. 写 `generate_itinerary`
   让大模型输出 JSON

8. 写 `parse_itinerary`

9. 写 `normalize_plan`

10. 路由返回 `TripPlanResponse`

---

## 10. 一句话总结

你下一步不是“继续堆后端代码”，而是：

**围绕前端结果页需要的数据结构，倒推每一个 LangGraph 节点该产出什么。**

记住这个顺序：

**输入 -> 客观数据 -> 模型草稿 -> 解析 -> 纠错 -> 最终结构化结果**

只要你一直按这个顺序写，就不会乱。
