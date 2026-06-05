# Result Page 从零搭建说明书

这份说明书是给你现在的 `frontend_ts` 项目用的。

目标不是一次把页面写完，而是按正确顺序把结果页慢慢搭起来，尤其把响应式布局做扎实。

你现在的相关文件主要是：

- `frontend_ts/src/pages/resultpage/ResultPage.tsx`
- `frontend_ts/src/pages/resultpage/ResultPage.module.css`
- `frontend_ts/src/types/index.ts`
- `frontend_ts/src/service/api.ts`
- `temp/前端参照.html`

这份说明书默认你要实现的是“科技风五步规划器”：

1. 天气页
2. 景点页
3. 酒店页
4. 地图页
5. 总结页

而且这些步骤不是五个完全独立路由，而是一个 `ResultPage` 里通过步骤切换实现。

---

## 1. 先明确最终结构

不要一上来就写一堆卡片。

你应该先把整个结果页拆成 3 层：

1. 外层页面容器
2. 中间主舞台区域
3. 右侧草稿摘要区域

最终大致结构应该是：

```tsx
<div className={styles.page}>
  <header className={styles.topbar}>...</header>

  <div className={styles.workspace}>
    <main className={styles.stage}>
      <section className={styles.view}>...</section>
    </main>

    <aside className={styles.memory}>
      ...
    </aside>
  </div>
</div>
```

这里有一个非常重要的原则：

- `topbar` 负责全局导航和步骤切换
- `stage` 负责展示当前步骤
- `memory` 负责持续展示“已选草稿”

不要把所有内容都塞进一个大容器里。

---

## 2. 推荐的开发顺序

顺序很重要。

你应该按这个顺序做：

1. 先把 `ResultPage.tsx` 改成页面骨架
2. 再把 `ResultPage.module.css` 先写整体布局
3. 再补步骤切换状态
4. 再给每个步骤写占位内容
5. 再给每个步骤逐步替换成真实模块
6. 最后才做细节动画、发光边框、地图装饰

如果你反过来，一开始就写很多细节样式，会很容易把结构写乱。

---

## 3. React 层应该先写什么

你现在最先要做的是把 `ResultPage.tsx` 从“一个标题 + 两个盒子”改成“有状态的页面壳”。

### 第一步：定义步骤

你应该先在组件里定义步骤数组：

```tsx
const steps = [
  { id: 'weather', title: 'Weather' },
  { id: 'spots', title: 'Attractions' },
  { id: 'hotel', title: 'Hotel' },
  { id: 'map', title: 'Map' },
  { id: 'summary', title: 'Summary' }
]
```

### 第二步：定义当前步骤状态

```tsx
const [stepIndex, setStepIndex] = useState(0)
```

### 第三步：定义草稿状态

一开始不要追求特别完整，但至少要有这个结构：

```tsx
const [draft, setDraft] = useState({
  weatherInfo: [],
  selectedAttractions: {
    0: [],
    1: [],
    2: []
  },
  selectedHotel: null,
  routeByDay: {
    0: [],
    1: [],
    2: []
  }
})
```

后面拿到后端数据之后，再把它扩展成更正式的类型。

这里的核心思想是：

- 当前步骤是 `stepIndex`
- 用户的选择结果都进 `draft`

这两个状态一定要分开。

---

## 4. 组件拆分建议

你不需要一开始就拆很多文件。

建议先拆成这 6 个部分：

1. `ResultPage.tsx`
2. `StepNav`
3. `MemoryPanel`
4. `WeatherView`
5. `AttractionView`
6. `HotelView`
7. `MapView`
8. `SummaryView`

你可以先都写在 `ResultPage.tsx` 里，等结构稳定后再拆出去。

如果你想一步到位，建议目录可以这样：

```txt
frontend_ts/src/pages/resultpage/
  ResultPage.tsx
  ResultPage.module.css
  components/
    StepNav.tsx
    MemoryPanel.tsx
    WeatherView.tsx
    AttractionView.tsx
    HotelView.tsx
    MapView.tsx
    SummaryView.tsx
```

如果你现在还不熟，先别急着拆文件，先把页面搭起来。

---

## 5. 响应式布局最重要的思路

你说你不太会响应式布局，这里我单独讲清楚。

你现在不要想着：

- “手机就缩小一点”
- “所有东西宽度写死”
- “只写一个 `@media` 就结束”

正确思路是：

### 5.1 先决定三个布局区间

你这类页面建议至少分 3 档：

1. 大屏桌面：`>= 1280px`
2. 平板 / 小笔记本：`768px - 1279px`
3. 手机：`< 768px`

也就是说，不要只写一个移动端断点。

### 5.2 每一档布局都要有明确目标

#### 大屏桌面

目标：

- 左边主舞台
- 右边摘要区
- 顶部步骤导航完整展开
- 地图、卡片、对比模块尽量横向展示

#### 平板 / 小笔记本

目标：

- 摘要区从右侧挪到下面
- 顶部步骤导航可以换行
- 主内容仍然保持清晰层级

#### 手机

目标：

- 所有两列变一列
- 右侧摘要区彻底下移
- 顶部导航不要挤爆
- 按钮尺寸要能点
- 文本不要过长挤在一行

---

## 6. 外层布局应该怎么写

你整个页面的第一步是把“页面宽度”和“主内容栅格”写对。

### 6.1 外层页面宽度

推荐写法：

```css
.page {
  width: min(1440px, calc(100% - 28px));
  margin: 0 auto;
  padding: 16px 0 28px;
}
```

为什么这样写：

- `1440px` 是大屏上限，避免无限拉宽
- `calc(100% - 28px)` 是小屏两边留边距
- `margin: 0 auto` 让内容始终居中

这个写法比 `width: 1200px` 好很多，因为它天然响应式。

### 6.2 主工作区布局

推荐写法：

```css
.workspace {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 320px;
  gap: 16px;
  align-items: start;
}
```

这里重点解释一下：

#### 为什么左边要写 `minmax(0, 1fr)`

很多新手直接写：

```css
grid-template-columns: 1fr 320px;
```

这在很多情况下也能用，但一旦左侧内容很长，比如：

- 很长的标题
- 很宽的地图
- 很长的卡片内容

左边会把整体撑爆。

`minmax(0, 1fr)` 的作用是：

- 允许左侧真正收缩
- 避免子元素把父容器撑炸

这个在响应式布局里非常关键。

---

## 7. 右侧摘要区为什么适合 sticky

大屏时右侧摘要区建议写成：

```css
.memory {
  position: sticky;
  top: 98px;
}
```

这样用户滚动时，右侧草稿会一直跟着。

但要注意：

- `sticky` 只适合大屏
- 到中屏和手机时应该取消

所以你要在断点里改掉：

```css
@media (max-width: 1279px) {
  .workspace {
    grid-template-columns: 1fr;
  }

  .memory {
    position: static;
  }
}
```

这是一个非常典型的响应式处理：

- 大屏增强体验
- 小屏优先保证可读性

---

## 8. 顶部步骤栏怎么做响应式

顶部步骤栏很容易翻车，因为按钮一多就会挤压。

### 桌面端

```css
.topbar {
  display: grid;
  grid-template-columns: 240px 1fr 220px;
  gap: 14px;
  align-items: center;
}
```

意思是：

- 左边品牌
- 中间步骤导航
- 右边操作按钮

### 中屏时

如果还是三列，步骤栏会被挤得非常难看。

所以中屏建议变成一列：

```css
@media (max-width: 1080px) {
  .topbar {
    grid-template-columns: 1fr;
  }
}
```

这时候顶部就会变成：

1. 品牌
2. 步骤导航
3. 操作按钮

虽然更高，但不会难看。

### 步骤按钮本身

建议：

```css
.steps {
  display: grid;
  grid-template-columns: repeat(5, minmax(0, 1fr));
  gap: 10px;
}
```

中屏时改成：

```css
@media (max-width: 1080px) {
  .steps {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
```

手机时如果还太挤，可以直接：

```css
@media (max-width: 760px) {
  .steps {
    grid-template-columns: 1fr;
  }
}
```

也就是说：

- 大屏 5 列
- 中屏 2 列
- 手机 1 列

不要死守一行排满。

---

## 9. 主舞台 `stage` 为什么要预留底部空间

你参考页里底部有 `pager`。

如果 `pager` 是绝对定位放在底部：

```css
.pager {
  position: absolute;
  left: 18px;
  right: 18px;
  bottom: 18px;
}
```

那么 `stage` 必须预留足够底部空间，否则内容会被压住。

所以：

```css
.stage {
  position: relative;
  min-height: 860px;
  padding: 18px;
}
```

到手机时，因为纵向内容更多，建议再加：

```css
@media (max-width: 760px) {
  .stage {
    min-height: 980px;
    padding-bottom: 96px;
  }
}
```

这个 `padding-bottom` 很关键。

很多人做绝对定位底栏时忘了这一点，结果内容被遮住。

---

## 10. 每个步骤页面不要共用同一套布局

这是美观的关键。

你现在这套页面要做得高级，不能所有页面都是：

- 标题
- 三张卡片
- 右边一列

应该是：

### 天气页

适合：

- 左边大标题 + 天气判断
- 右边雷达 / 信号面板
- 下方三张天气卡片

### 景点页

适合：

- 顶部筛选栏
- 左边景点卡池
- 右边当天已选队列

### 酒店页

适合：

- 酒店纵向对比卡
- 右边决策面板

### 地图页

适合：

- 左边大地图
- 右边路线列表

### 总结页

适合：

- 左边汇总卡片栅格
- 右边总控总结大卡

也就是说，不同页面的栅格结构应该不同。

这恰恰是“看起来高级”的来源。

---

## 11. 响应式里最容易踩坑的 8 个点

这部分你要重点记住。

### 11.1 不要随便写固定宽度

错误示例：

```css
width: 1200px;
```

正确思路：

```css
width: min(1440px, calc(100% - 28px));
```

---

### 11.2 不要让图片高度写死又不处理移动端

例如景点卡图：

```css
.choiceVisual {
  height: 190px;
}
```

桌面可以这样。

但如果手机上内容太长，图片显得太高，可以在手机端改成：

```css
@media (max-width: 760px) {
  .choiceVisual {
    height: 160px;
  }
}
```

---

### 11.3 两列布局到中屏要主动改单列

比如：

```css
.mapLayout {
  display: grid;
  grid-template-columns: 1.2fr 0.8fr;
}
```

到中屏一定要改：

```css
@media (max-width: 1080px) {
  .mapLayout {
    grid-template-columns: 1fr;
  }
}
```

不要等它自己挤。

---

### 11.4 文字块要限制最大宽度

比如大标题区：

```css
.heroCopy h1 {
  max-width: 620px;
}

.heroCopy p {
  max-width: 620px;
}
```

这样在大屏上不会一行拉太长，阅读舒服很多。

---

### 11.5 卡片里的内容要允许换行

一些长地址、长景点名很容易撑爆布局。

所以文字容器最好加：

```css
overflow-wrap: anywhere;
word-break: break-word;
```

特别是：

- 地址
- 酒店名
- 路线节点名

---

### 11.6 网格子项要记得 `min-width: 0`

如果你的某个 grid 子项内部内容很多，建议加：

```css
min-width: 0;
```

尤其是：

- 主舞台里的大卡片
- 地图页右侧路线区
- 酒店对比卡中间说明区

否则很容易横向溢出。

---

### 11.7 按钮点击区域不能太小

手机端按钮最小建议：

```css
min-height: 40px;
padding: 10px 14px;
```

不要做太细太扁。

---

### 11.8 不要只测 375px

你至少要测这些宽度：

- `1440px`
- `1280px`
- `1024px`
- `768px`
- `430px`
- `390px`

响应式不是“手机看起来差不多就行”，而是每一档都要主动检查。

---

## 12. CSS Module 推荐命名方式

你的项目在用 `ResultPage.module.css`，建议命名统一一点。

例如：

```css
.page {}
.topbar {}
.steps {}
.step {}
.stepActive {}
.workspace {}
.stage {}
.memory {}

.weatherView {}
.spotView {}
.hotelView {}
.mapView {}
.summaryView {}
```

如果你不想写 `stepActive`，也可以用：

```tsx
className={`${styles.step} ${active ? styles.active : ''}`}
```

但我建议少写太多全局通用名字，比如只叫 `.active`，因为可读性差。

---

## 13. 你应该如何把 HTML 参考稿迁移到 React

不要整页复制。

正确迁移方式是：

### 第一步

先抄结构，不抄全部样式。

也就是先在 React 里搭：

- `topbar`
- `workspace`
- `stage`
- `memory`
- `pager`

### 第二步

再迁移每个步骤的结构：

- 天气页
- 景点页
- 酒店页
- 地图页
- 总结页

### 第三步

最后再迁移科技感样式：

- 发光边框
- 背景网格
- 雷达装饰
- 地图线路

这样你不会因为样式太多而失去结构控制。

---

## 14. 具体到你现在项目，建议你先完成的里程碑

### 里程碑 1：页面骨架跑通

标准：

- `ResultPage.tsx` 能显示顶部栏
- 能切换 5 个步骤
- 有右侧摘要区
- 没有接真实后端也可以正常显示

### 里程碑 2：响应式骨架跑通

标准：

- `1440px` 下左右布局正常
- `1024px` 下右侧摘要下移
- `390px` 下所有两列变一列

### 里程碑 3：天气和景点页接真实数据

标准：

- 天气页显示后端返回的 `weather_info`
- 景点页显示后端返回的景点候选
- 用户的选择能存到页面状态

### 里程碑 4：酒店页和地图页联动

标准：

- 选择景点后，酒店页知道当前选择
- 选择酒店后，地图页能看到酒店和路线草稿

### 里程碑 5：总结页收口

标准：

- 汇总天气、景点、酒店、预算
- 支持回到前面步骤修改

---

## 15. 你下一步最该做什么

不要继续想样式细节。

你现在最该做的是这 3 件事：

1. 把 `ResultPage.tsx` 改成“顶部 + 主舞台 + 右侧摘要 + 底部切换”
2. 把 `ResultPage.module.css` 先写出大布局和断点
3. 先做 5 个步骤的占位视图，不接真实数据

也就是说，先把这个页面的“骨架”和“响应式壳”搭出来。

只要壳搭对了，后面加内容会越来越轻松。

---

## 16. 断点模板

如果你不知道怎么开始，可以先直接用这一套断点：

```css
/* 默认：桌面大屏 */

@media (max-width: 1279px) {
  /* 小笔记本 / 平板横屏 */
}

@media (max-width: 1080px) {
  /* 平板 / 中屏 */
}

@media (max-width: 760px) {
  /* 手机 */
}
```

你不用一开始就写很多断点。

先把这 3 档写对，已经足够。

---

## 17. 如果你要我继续带你做，最合理的下一步

下一步最适合做的是：

1. 我先帮你把 `ResultPage.tsx` 改成第一版骨架
2. 再帮你把 `ResultPage.module.css` 写出第一版响应式布局
3. 暂时只放占位内容，不接接口

这是最稳的顺序。

你如果继续，就直接让我做这一步：

“先帮我把 ResultPage 的第一版骨架和响应式布局搭出来”

